#!/usr/bin/env python3
"""
Generate code-activity.svg from code-activity.json.

Reads  : generated/code-activity.json
Writes : generated/code-activity.svg

SVG dimensions: 880 x 376 px
Theme: Luminous Cyberpunk CRT Analyzer (obsidian-teal glass, cyan/mint/coral/amber accents)
"""

import json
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

BG_DEEP = "#081012"
BG_PANEL = "#0B161A"
SURFACE = "#0E1C20"
BORDER = "#1B3B42"
CYAN = "#22D3EE"
CYAN_BRIGHT = "#E2F3F0"
BLUE = "#3B82F6"
MINT = "#34D399"
CORAL = "#F43F5E"
AMBER = "#F59E0B"
TEXT = "#D6ECE8"
MUTED = "#7CA3AA"
FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

SVG_W = 880
SVG_H = 376


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_num(n: int) -> str:
    """Format integer with comma separators."""
    return f"{n:,}"


def fmt_compact(n: int) -> str:
    """Format compact integer label for chart columns."""
    if n >= 1000:
        return f"{n / 1000:.1f}k" if n < 10000 else f"{n / 1000:.0f}k"
    return str(n)


def escape_xml(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
         .replace('"', "&quot;")
         .replace("'", "&apos;")
    )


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

    try:
        dt = datetime.fromisoformat(updated_raw.replace("Z", "+00:00"))
        updated_str = dt.strftime("%Y-%m-%d %H:%M UTC")
    except (ValueError, AttributeError):
        updated_str = updated_raw

    # Gather all 12 months cleanly across the equalizer chart
    bar_data = []
    for m in range(1, 13):
        key = str(m)
        add = monthly.get(key, {}).get("additions", 0)
        dlt = monthly.get(key, {}).get("deletions", 0)
        bar_data.append((m, add, dlt))

    max_val = max((max(a, d) for _, a, d in bar_data), default=1) or 1

    elements = [
        f"""<defs>
  <pattern id="loc-scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#000000" opacity="0.15"/>
  </pattern>
  <style>
    .loc-h {{ font-family: {FONT}; font-size: 11px; font-weight: 700; letter-spacing: 0.7px; fill: {CYAN_BRIGHT}; }}
    .loc-sub {{ font-family: {FONT}; font-size: 10px; fill: {MUTED}; }}
    .loc-kpi-lbl {{ font-family: {FONT}; font-size: 9.5px; letter-spacing: 0.6px; fill: {MUTED}; }}
    .loc-kpi-val {{ font-family: {FONT}; font-size: 16px; font-weight: 700; }}
    .loc-month {{ font-family: {FONT}; font-size: 10px; font-weight: 700; fill: {MUTED}; }}
    .loc-bar-lbl {{ font-family: {FONT}; font-size: 8.5px; fill: {TEXT}; }}
    .loc-foot {{ font-family: {FONT}; font-size: 9.5px; fill: {MUTED}; }}
  </style>
</defs>""",
        rect(0, 0, SVG_W, SVG_H, fill=BG_DEEP, rx="5"),
        rect(6, 6, SVG_W - 12, SVG_H - 12, fill=SURFACE, stroke=BORDER, stroke_width="1", rx="3"),
        rect(0, 0, SVG_W, SVG_H, fill="url(#loc-scan)", rx="5"),
        rect(6, 6, SVG_W - 12, 3, fill=BLUE),
        # Header bar
        rect(7, 9, SVG_W - 14, 28, fill=BG_PANEL),
        rect(20, 19, 8, 8, fill=MINT, rx="1"),
        rect(32, 19, 8, 8, fill=CORAL, rx="1"),
        text(48, 27, f"GIT.DELTA // ANNUAL CODE ACTIVITY · {year}", cls="loc-h"),
        text(SVG_W - 22, 27, f"TRACKED: {fmt_num(total_chg)} LINES", cls="loc-sub", text_anchor="end"),
    ]

    # -------------------------------------------------------------------
    # 4-Card KPI Summary Strip
    # -------------------------------------------------------------------
    cards = [
        ("LINES ADDED", f"+{fmt_num(total_add)}", MINT),
        ("LINES DELETED", f"-{fmt_num(total_del)}", CORAL),
        ("NET DELTA", f"{'+' if net >= 0 else ''}{fmt_num(net)}", CYAN),
        ("REPOS / COMMITS", f"{repos_scanned} / {total_commits}", AMBER),
    ]
    card_y = 48
    card_w = 198
    card_h = 54
    gap = 16
    start_x = 20
    for idx, (lbl, val, col) in enumerate(cards):
        cx = start_x + idx * (card_w + gap)
        elements.append(rect(cx, card_y, card_w, card_h, fill=BG_DEEP, stroke=BORDER, stroke_width="1", rx="3"))
        elements.append(rect(cx, card_y, 3, card_h, fill=col))
        elements.append(text(cx + 12, card_y + 19, lbl, cls="loc-kpi-lbl"))
        elements.append(text(cx + 12, card_y + 42, val, cls="loc-kpi-val", fill=col))

    # -------------------------------------------------------------------
    # Vertical Equalizer Monthly Chart
    # -------------------------------------------------------------------
    chart_x = 20
    chart_y = 114
    chart_w = 840
    chart_h = 204
    elements.append(rect(chart_x, chart_y, chart_w, chart_h, fill=BG_PANEL, stroke=BORDER, stroke_width="1", rx="3"))

    # Chart header + legend
    elements.append(text(chart_x + 14, chart_y + 20, "MONTHLY VOLUME", cls="loc-sub", font_weight="700"))
    elements.append(rect(chart_x + chart_w - 154, chart_y + 12, 8, 8, fill=MINT, rx="1"))
    elements.append(text(chart_x + chart_w - 141, chart_y + 20, "ADDED", cls="loc-sub"))
    elements.append(rect(chart_x + chart_w - 84, chart_y + 12, 8, 8, fill=CORAL, rx="1"))
    elements.append(text(chart_x + chart_w - 71, chart_y + 20, "DELETED", cls="loc-sub"))

    plot_top = chart_y + 42
    plot_bottom = chart_y + 172
    plot_h = plot_bottom - plot_top

    # Subtle horizontal grid lines
    for frac in (0.0, 0.5, 1.0):
        gy = int(plot_bottom - frac * plot_h)
        elements.append(
            line(chart_x + 14, gy, chart_x + chart_w - 14, gy,
                 stroke=BORDER, stroke_width="1", stroke_dasharray="3,4" if frac > 0 else "none")
        )

    col_slot_w = (chart_w - 28) / 12.0
    bar_w = 15
    for idx, (month, add, dlt) in enumerate(bar_data):
        cx = chart_x + 14 + idx * col_slot_w + col_slot_w / 2.0
        add_h = max(3, int(plot_h * add / max_val)) if add > 0 else 0
        del_h = max(3, int(plot_h * dlt / max_val)) if dlt > 0 else 0

        if add_h > 0:
            elements.append(rect(int(cx - bar_w - 1), plot_bottom - add_h, bar_w, add_h, fill=MINT, rx="1"))
        else:
            elements.append(rect(int(cx - bar_w - 1), plot_bottom - 2, bar_w, 2, fill=BORDER))

        if del_h > 0:
            elements.append(rect(int(cx + 1), plot_bottom - del_h, bar_w, del_h, fill=CORAL, rx="1"))
        else:
            elements.append(rect(int(cx + 1), plot_bottom - 2, bar_w, 2, fill=BORDER))

        # Top peak label for active months
        peak_h = max(add_h, del_h)
        if add > 0 or dlt > 0:
            peak_lbl = f"+{fmt_compact(add)}" if add > 0 else f"-{fmt_compact(dlt)}"
            elements.append(
                text(int(cx), plot_bottom - peak_h - 6, peak_lbl,
                     cls="loc-bar-lbl", text_anchor="middle",
                     fill=CYAN_BRIGHT if add > 0 else CORAL)
            )

        elements.append(
            text(int(cx), plot_bottom + 18, MONTH_NAMES[month - 1],
                 cls="loc-month", text_anchor="middle",
                 fill=CYAN if (add > 0 or dlt > 0) else MUTED)
        )

    # -------------------------------------------------------------------
    # Footer
    # -------------------------------------------------------------------
    foot_y = 342
    elements.append(text(20, foot_y, f"PERIOD: {period_start} → {period_end}   ·   SKIPPED: {skipped}", cls="loc-foot"))
    elements.append(text(SVG_W - 20, foot_y, f"UPDATED: {updated_str}", cls="loc-foot", text_anchor="end"))
    methodology = data.get("methodology", "")
    if is_seed:
        methodology = "Seed data — awaiting scheduled GitHub Actions refresh"
    if methodology:
        elements.append(text(20, foot_y + 16, methodology, cls="loc-foot"))

    body = "\n  ".join(elements)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{SVG_W}" height="{SVG_H}" '
        f'viewBox="0 0 {SVG_W} {SVG_H}" '
        f'role="img" '
        f'aria-label="Annual Code Activity {year}">\n'
        f'  <!-- Generated by generate_loc_svg.py -->\n'
        f'  {body}\n'
        f'</svg>\n'
    )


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
