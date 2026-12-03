#!/usr/bin/env python3
"""
Generate code-activity.svg from code-activity.json.

Reads  : generated/code-activity.json
Writes : generated/code-activity.svg

SVG dimensions: 880 × 420 px
Theme: retro workstation CRT (dark teal background, cyan/green/blue/crimson accents)
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_PATH = BASE_DIR / "generated" / "code-activity.json"
OUTPUT_PATH = BASE_DIR / "generated" / "code-activity.svg"

# ---------------------------------------------------------------------------
# Theme constants
# ---------------------------------------------------------------------------

BG = "#101C1D"
GOLD = "#73D6D0"
GOLD_DIM = "#244444"
CYAN = "#D0DAD2"
GREEN = "#568B7C"
RED = "#C74732"
GRAY_LIGHT = "#D0DAD2"
GRAY_MID = "#829B93"
GRAY_DARK = "#829B93"
GRAY_BORDER = "#244444"          # teal CRT bezel border
BLUE = "#287BEA"
FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

SVG_W = 880
SVG_H = 420

# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_num(n: int) -> str:
    """Format integer with comma separators."""
    return f"{n:,}"


def escape_xml(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
         .replace('"', "&quot;")
         .replace("'", "&apos;")
    )


# ---------------------------------------------------------------------------
# SVG builder helpers
# ---------------------------------------------------------------------------

def _attrs(**kw) -> str:
    parts = []
    for k, v in kw.items():
        attr = k.replace("_", "-").replace("cls", "class").replace("fr", "for")
        parts.append(f'{attr}="{v}"')
    return " ".join(parts)


def rect(x, y, w, h, **kw) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {_attrs(**kw)}/>'


def text(x, y, content, **kw) -> str:
    return f'<text x="{x}" y="{y}" {_attrs(**kw)}>{escape_xml(str(content))}</text>'


def line(x1, y1, x2, y2, **kw) -> str:
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {_attrs(**kw)}/>'


# ---------------------------------------------------------------------------
# Main SVG generation
# ---------------------------------------------------------------------------

def build_svg(data: dict) -> str:
    year = data["year"]
    total_add = data["total_additions"]
    total_del = data["total_deletions"]
    net = data["net_lines"]
    total_chg = data["total_changed"]
    monthly = data["monthly"]
    period_start = data.get("period_start", "")[:10]
    period_end = data.get("period_end", "")[:10]
    updated_raw = data.get("updated", "")
    repos_scanned = data.get("repos_scanned", 0)
    total_commits = data.get("total_commits", 0)
    skipped = data.get("skipped_commits", 0)
    is_seed = data.get("note", "") != ""

    # Format updated timestamp
    try:
        dt = datetime.fromisoformat(updated_raw.replace("Z", "+00:00"))
        updated_str = dt.strftime("%Y-%m-%d %H:%M UTC")
    except (ValueError, AttributeError):
        updated_str = updated_raw

    # Determine current month to only show bars up to now
    current_month = datetime.now(timezone.utc).month
    if year < datetime.now(timezone.utc).year:
        current_month = 12  # historical year — show all months

    # Collect monthly bar data for months up to current
    bar_data = []
    for m in range(1, current_month + 1):
        key = str(m)
        add = monthly.get(key, {}).get("additions", 0)
        dlt = monthly.get(key, {}).get("deletions", 0)
        bar_data.append((m, add, dlt))

    max_val = max((max(a, d) for _, a, d in bar_data), default=1) or 1
    BAR_AREA_W = 340  # px available for bars

    # -----------------------------------------------------------------------
    # Layout
    # -----------------------------------------------------------------------
    PAD_L = 36        # left padding (after accent bar)
    ACCENT_W = 4      # left accent bar width
    PAD_T = 28        # top padding
    TITLE_H = 42      # title row height
    METRICS_H = 100   # summary metrics block height
    DIVIDER_H = 10
    BAR_SECTION_T = PAD_T + TITLE_H + METRICS_H + DIVIDER_H
    BAR_ROW_H = 24    # height per month row
    BAR_SECTION_H = len(bar_data) * BAR_ROW_H + 14
    FOOTER_H = 72
    TOTAL_H = max(SVG_H, BAR_SECTION_T + BAR_SECTION_H + FOOTER_H + 14)

    # Column positions for bar chart
    LABEL_X = PAD_L + 12     # month label
    BAR_START = LABEL_X + 46  # bars start
    NUM_X = BAR_START + BAR_AREA_W + 8  # number after bar

    elements = []

    # -------------------------------------------------------------------
    # Defs: CSS animations and clip path
    # -------------------------------------------------------------------
    elements.append(f"""<defs>
  <style>
    .loc-title {{
      font: bold 15px {FONT};
      fill: {GOLD};
      letter-spacing: 1px;
    }}
    .loc-label {{
      font: 12px {FONT};
      fill: {CYAN};
    }}
    .loc-value {{
      font: bold 13px {FONT};
      fill: {GOLD};
    }}
    .loc-green {{
      font: bold 13px {FONT};
      fill: {GREEN};
    }}
    .loc-red {{
      font: bold 13px {FONT};
      fill: {RED};
    }}
    .loc-month {{
      font: 10px {FONT};
      fill: {GRAY_MID};
    }}
    .loc-num {{
      font: 10px {FONT};
      fill: {GRAY_LIGHT};
    }}
    .loc-footer {{
      font: 10px {FONT};
      fill: {GRAY_DARK};
    }}
    .loc-seed {{
      font: italic 11px {FONT};
      fill: {GRAY_MID};
    }}
    .loc-bar-add {{
      fill: {GREEN};
      opacity: 0.75;
    }}
    .loc-bar-del {{
      fill: {RED};
      opacity: 0.65;
    }}
    .loc-meta {{
      font: 10px {FONT};
      fill: {GRAY_MID};
    }}
    @keyframes fadeIn {{
      from {{ opacity: 0; }}
      to   {{ opacity: 1; }}
    }}
    @keyframes slideRight {{
      from {{ transform: scaleX(0); }}
      to   {{ transform: scaleX(1); }}
    }}
    .loc-animated {{
      animation: fadeIn 0.8s ease-out forwards;
    }}
  </style>
</defs>""")

    # -------------------------------------------------------------------
    # Background & inner CRT bezel + scanlines
    # -------------------------------------------------------------------
    elements.append("""<defs>
  <pattern id="loc-scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#000000" opacity="0.14"/>
  </pattern>
</defs>""")
    elements.append(rect(0, 0, SVG_W, TOTAL_H, fill=BG, rx="4"))
    elements.append(rect(6, 6, SVG_W - 12, TOTAL_H - 12, fill="#192A2B", stroke=GRAY_BORDER, stroke_width="1", rx="2"))
    elements.append(rect(0, 0, SVG_W, TOTAL_H, fill="url(#loc-scan)", rx="4"))

    # -------------------------------------------------------------------
    # Left electric-blue phosphor accent bar
    # -------------------------------------------------------------------
    elements.append(rect(0, 0, ACCENT_W, TOTAL_H,
                         fill=BLUE, opacity="0.9", rx="2"))

    # -------------------------------------------------------------------
    # Title row
    # -------------------------------------------------------------------
    title_y = PAD_T + 16
    elements.append(
        text(PAD_L + 12, title_y,
             f"CRT-03 // ANNUAL GIT CHANGE SCOREBOARD · {year}",
             cls="loc-title")
    )
    # Thin electric-blue / teal underline
    elements.append(
        line(PAD_L + 12, title_y + 8, SVG_W - 20, title_y + 8,
             stroke=BLUE, stroke_width="1.2", opacity="0.7")
    )

    # -------------------------------------------------------------------
    # Metrics block (two columns)
    # -------------------------------------------------------------------
    MET_Y = PAD_T + TITLE_H + 10
    COL1_X = PAD_L + 12
    COL2_X = 320

    def metric_row(x, y, label, value_str, value_cls="loc-value"):
        return [
            text(x, y, label, cls="loc-label"),
            text(x + 160, y, value_str, cls=value_cls),
        ]

    rows = [
        (COL1_X, MET_Y,      "LINES ADDED",    f"+{fmt_num(total_add)}", "loc-green"),
        (COL1_X, MET_Y + 22, "LINES DELETED",  f"-{fmt_num(total_del)}", "loc-red"),
        (COL1_X, MET_Y + 44, "NET CHANGE",     fmt_num(net),
         "loc-green" if net >= 0 else "loc-red"),
        (COL1_X, MET_Y + 66, "TOTAL TRACKED",  fmt_num(total_chg), "loc-value"),

        (COL2_X, MET_Y,      "REPOS SCANNED",  str(repos_scanned), "loc-value"),
        (COL2_X, MET_Y + 22, "COMMITS",        str(total_commits), "loc-value"),
        (COL2_X, MET_Y + 44, "SKIPPED",        str(skipped), "loc-value"),
    ]

    for x, y, lbl, val, vcls in rows:
        elements.extend(metric_row(x, y, lbl, val, vcls))

    # -------------------------------------------------------------------
    # Divider
    # -------------------------------------------------------------------
    div_y = BAR_SECTION_T - 6
    elements.append(
        line(PAD_L + 12, div_y, SVG_W - 20, div_y,
             stroke=GRAY_MID, stroke_width="0.5", opacity="0.4")
    )

    # -------------------------------------------------------------------
    # Bar chart header
    # -------------------------------------------------------------------
    header_y = BAR_SECTION_T + 2
    elements.append(text(LABEL_X, header_y, "MONTHLY BREAKDOWN", cls="loc-label"))
    legend_x = BAR_START + BAR_AREA_W - 126
    elements.append(rect(legend_x, header_y - 8, 8, 8, fill=GREEN, opacity="0.85", rx="1"))
    elements.append(text(legend_x + 13, header_y, "ADDED", cls="loc-meta"))
    elements.append(rect(legend_x + 62, header_y - 8, 8, 8, fill=RED, opacity="0.85", rx="1"))
    elements.append(text(legend_x + 75, header_y, "DELETED", cls="loc-meta"))

    # -------------------------------------------------------------------
    # Monthly bars
    # -------------------------------------------------------------------
    for idx, (month, add, dlt) in enumerate(bar_data):
        row_y = BAR_SECTION_T + 20 + idx * BAR_ROW_H
        bar_mid = row_y + BAR_ROW_H // 2 - 1

        # Month label
        elements.append(text(LABEL_X, bar_mid + 4, MONTH_NAMES[month - 1], cls="loc-month"))

        # Addition bar
        add_w = int(BAR_AREA_W * add / max_val) if max_val > 0 else 0
        del_w = int(BAR_AREA_W * dlt / max_val) if max_val > 0 else 0

        if add_w > 0:
            elements.append(
                rect(BAR_START, bar_mid - 5, add_w, 7,
                     fill=GREEN, opacity="0.75", rx="1")
            )
        if del_w > 0:
            elements.append(
                rect(BAR_START, bar_mid + 2, del_w, 5,
                     fill=RED, opacity="0.65", rx="1")
            )

        # Empty track
        elements.append(
            rect(BAR_START, bar_mid - 5, BAR_AREA_W, 12,
                 fill="none", stroke=GRAY_DARK,
                 stroke_width="0.5", opacity="0.3", rx="1")
        )

        # Number label
        if add > 0 or dlt > 0:
            num_label = f"+{fmt_num(add)} / -{fmt_num(dlt)}"
        else:
            num_label = "—"
        elements.append(text(NUM_X, bar_mid + 4, num_label, cls="loc-num"))

    # -------------------------------------------------------------------
    # Seed data notice
    # -------------------------------------------------------------------
    if is_seed:
        seed_y = BAR_SECTION_T + 20 + len(bar_data) * BAR_ROW_H + 12
        elements.append(
            text(PAD_L + 12, seed_y,
                 "⚠ Seed data — will be populated by GitHub Actions on first run",
                 cls="loc-seed")
        )

    # -------------------------------------------------------------------
    # Footer
    # -------------------------------------------------------------------
    footer_y = TOTAL_H - FOOTER_H + 16
    elements.append(
        line(PAD_L + 12, footer_y - 8, SVG_W - 20, footer_y - 8,
             stroke=GRAY_MID, stroke_width="0.5", opacity="0.3")
    )
    elements.append(
        text(PAD_L + 12, footer_y,
             f"PERIOD: {period_start} → {period_end}", cls="loc-footer")
    )
    elements.append(
        text(PAD_L + 12, footer_y + 16,
             f"UPDATED: {updated_str}", cls="loc-footer")
    )
    methodology = data.get("methodology", "")
    if methodology:
        elements.append(
            text(PAD_L + 12, footer_y + 32,
                 methodology, cls="loc-footer")
        )

    # -------------------------------------------------------------------
    # Assemble SVG
    # -------------------------------------------------------------------
    body = "\n  ".join(elements)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{SVG_W}" height="{TOTAL_H}" '
        f'viewBox="0 0 {SVG_W} {TOTAL_H}" '
        f'role="img" '
        f'aria-label="Annual Code Activity {year}">\n'
        f'  <!-- Generated by generate_loc_svg.py · chess-profile -->\n'
        f'  {body}\n'
        f'</svg>\n'
    )
    return svg


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    if not INPUT_PATH.exists():
        print(f"ERROR: Input file not found: {INPUT_PATH}")
        raise SystemExit(1)

    with open(INPUT_PATH) as f:
        data = json.load(f)

    svg = build_svg(data)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        f.write(svg)

    print(f"SVG written to: {OUTPUT_PATH}")
    print(f"  Year:          {data['year']}")
    print(f"  Net lines:     {data['net_lines']:,}")
    print(f"  Total changed: {data['total_changed']:,}")


if __name__ == "__main__":
    main()
