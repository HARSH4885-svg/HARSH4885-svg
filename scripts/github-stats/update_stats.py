#!/usr/bin/env python3
"""
GitHub Statistics & Language Telemetry Updater
Fetches live metrics via GitHub GraphQL API and dynamically renders:
  - generated/github-stats.json
  - generated/terminal-stats.svg  (from assets/terminal-stats.svg template)
  - generated/lang-telemetry.svg  (language spectrum + 24w heatmap + streaks)
"""

import hashlib
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from xml.sax.saxutils import escape

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME", "HARSH4885-svg")
GITHUB_TOKEN = os.environ.get("PAT_TOKEN") or os.environ.get("GITHUB_TOKEN", "")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GENERATED_DIR = os.path.join(BASE_DIR, "generated")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

STATS_JSON_PATH = os.path.join(GENERATED_DIR, "github-stats.json")
SVG_TEMPLATE_PATH = os.path.join(ASSETS_DIR, "terminal-stats.svg")
SVG_OUTPUT_PATH = os.path.join(GENERATED_DIR, "terminal-stats.svg")
LANG_SVG_OUTPUT_PATH = os.path.join(GENERATED_DIR, "lang-telemetry.svg")

GRAPHQL_URL = "https://api.github.com/graphql"
MONO_FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

PALETTE = {
    "bg_deep": "#081012",
    "bg": "#0B161A",
    "surface": "#0E1C20",
    "border": "#1B3B42",
    "border_bright": "#2B5B66",
    "blue": "#3B82F6",
    "cyan": "#22D3EE",
    "cyan_bright": "#E2F3F0",
    "mint": "#34D399",
    "amber": "#F59E0B",
    "coral": "#F43F5E",
    "text": "#D6ECE8",
    "muted": "#7CA3AA",
}

GRAPHQL_QUERY = """
{
  user(login: "%s") {
    repositories(first: 100, isFork: false, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        stargazerCount
        primaryLanguage { name }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionYears
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
""" % GITHUB_USERNAME


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def _build_headers() -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    else:
        print(
            "⚠️  GITHUB_TOKEN is not set. Using unauthenticated requests — "
            "rate limits will be very low (60 req/hr).",
            file=sys.stderr,
        )
    return headers


def graphql_query(query: str) -> dict:
    """Execute a GraphQL query and return the parsed JSON response."""
    response = requests.post(
        GRAPHQL_URL,
        json={"query": query},
        headers=_build_headers(),
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    return payload["data"]


# ---------------------------------------------------------------------------
# Stat extraction helpers
# ---------------------------------------------------------------------------

def count_stars(nodes: list) -> int:
    """Sum stargazerCount across a list of repository nodes."""
    return sum(node.get("stargazerCount", 0) for node in nodes)


def detect_top_language(nodes: list) -> str:
    """
    Return the top language by total byte size if language edges exist,
    falling back to most frequent primaryLanguage name or 'Unknown'.
    """
    byte_totals: Counter[str] = Counter()
    for node in nodes:
        edges = (node.get("languages") or {}).get("edges") or []
        for edge in edges:
            name = (edge.get("node") or {}).get("name")
            size = edge.get("size", 0)
            if name and size > 0:
                byte_totals[name] += size
    if byte_totals:
        return byte_totals.most_common(1)[0][0]

    languages = []
    for node in nodes:
        lang = node.get("primaryLanguage")
        if lang and lang.get("name"):
            languages.append(lang["name"])

    if not languages:
        return "Unknown"

    return Counter(languages).most_common(1)[0][0]


def compute_language_breakdown(nodes: list, top_n: int = 5) -> list[dict]:
    """Compute top language percentages across repositories from byte counts."""
    counts: Counter[str] = Counter()
    for node in nodes:
        edges = (node.get("languages") or {}).get("edges") or []
        for edge in edges:
            name = (edge.get("node") or {}).get("name")
            size = edge.get("size", 0)
            if name and size > 0:
                counts[name] += size

    total = sum(counts.values())
    if total == 0:
        return []

    bar_colors = [
        PALETTE["blue"],
        PALETTE["cyan"],
        PALETTE["mint"],
        PALETTE["amber"],
        PALETTE["coral"],
    ]
    top_items = counts.most_common(top_n)
    rest = sum(v for _, v in counts.most_common()[top_n:])

    result: list[dict] = []
    for idx, (name, val) in enumerate(top_items):
        result.append({
            "name": name,
            "bytes": val,
            "percent": round(val * 100.0 / total, 1),
            "color": bar_colors[idx % len(bar_colors)],
        })
    if rest > 0:
        result.append({
            "name": "Other",
            "bytes": rest,
            "percent": round(rest * 100.0 / total, 1),
            "color": PALETTE["muted"],
        })
    return result


def compute_streaks(weeks: list) -> tuple[int, int]:
    """Return (current_streak, longest_streak) from GraphQL calendar weeks."""
    days = [day for w in weeks for day in w.get("contributionDays", [])]
    if not days:
        return 0, 0

    best = 0
    cur = 0
    for d in days:
        if d.get("contributionCount", 0) > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0

    # Current streak: allow today to have 0 contributions if yesterday was active
    idx = len(days) - 1
    if idx >= 0 and days[idx].get("contributionCount", 0) == 0:
        idx -= 1
    current_streak = 0
    while idx >= 0 and days[idx].get("contributionCount", 0) > 0:
        current_streak += 1
        idx -= 1

    return current_streak, best


def parse_graphql_stats(data: dict) -> dict:
    """
    Extract individual statistics from a GraphQL response dict.

    Returns a dict including core flat keys:
        repos, stars, followers, commits_year, prs, issues, top_language
    plus dynamic language/calendar telemetry when present.
    """
    user = data["user"]
    repos_data = user["repositories"]
    repo_count: int = repos_data["totalCount"]
    nodes = repos_data.get("nodes", [])

    stars: int = count_stars(nodes)
    top_lang: str = detect_top_language(nodes)
    languages = compute_language_breakdown(nodes)
    followers: int = user["followers"]["totalCount"]

    contributions = user["contributionsCollection"]
    commits_year: int = contributions["totalCommitContributions"]
    prs: int = contributions["totalPullRequestContributions"]
    issues: int = contributions["totalIssueContributions"]
    restricted: int = contributions.get("restrictedContributionsCount", 0)

    calendar = contributions.get("contributionCalendar") or {}
    weeks = calendar.get("weeks") or []
    total_contributions: int = calendar.get(
        "totalContributions", commits_year + prs + issues + restricted
    )
    current_streak, longest_streak = compute_streaks(weeks)
    recent_weeks = [
        [d.get("contributionCount", 0) for d in w.get("contributionDays", [])]
        for w in weeks[-24:]
    ]

    return {
        "repos": repo_count,
        "stars": stars,
        "followers": followers,
        "commits_year": commits_year,
        "prs": prs,
        "issues": issues,
        "top_language": top_lang,
        "total_contributions": total_contributions,
        "all_time_contributions": total_contributions,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "contribution_years": contributions.get("contributionYears", []),
        "languages": languages,
        "recent_weeks": recent_weeks,
    }


def fetch_all_time_contributions(years: list[int]) -> int | None:
    """Query total contributions across all active contributionYears in one call."""
    if not years:
        return None
    aliases = []
    for y in years:
        aliases.append(
            f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", '
            f'to: "{y}-12-31T23:59:59Z") {{ '
            f'contributionCalendar {{ totalContributions }} }}'
        )
    query = f'{{ user(login: "{GITHUB_USERNAME}") {{ {" ".join(aliases)} }} }}'
    data = graphql_query(query)
    user = data.get("user", {})
    total = 0
    for y in years:
        cal = (user.get(f"y{y}") or {}).get("contributionCalendar") or {}
        total += cal.get("totalContributions", 0)
    return total


# ---------------------------------------------------------------------------
# File I/O helpers
# ---------------------------------------------------------------------------

def _file_hash(path: str) -> str:
    """Return MD5 hex digest of a file, or empty string if missing."""
    try:
        with open(path, "rb") as fh:
            return hashlib.md5(fh.read()).hexdigest()
    except FileNotFoundError:
        return ""


def write_if_changed(path: str, content: str) -> bool:
    """
    Write *content* to *path* only when the file has changed.
    Returns True if the file was written, False otherwise.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    new_hash = hashlib.md5(content.encode()).hexdigest()
    old_hash = _file_hash(path)

    if new_hash == old_hash:
        print(f"  ⏭  No change detected — skipping write to {os.path.basename(path)}")
        return False

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(f"  ✅ Written: {path}")
    return True


# ---------------------------------------------------------------------------
# SVG rendering
# ---------------------------------------------------------------------------

PLACEHOLDER_MAP = {
    "{{REPOS}}": "repos",
    "{{COMMITS}}": "commits_year",
    "{{PRS}}": "prs",
    "{{STARS}}": "stars",
    "{{ISSUES}}": "issues",
    "{{FOLLOWERS}}": "followers",
    "{{TOP_LANG}}": "top_language",
    "{{ALL_TIME}}": "all_time_contributions",
    "{{UPDATED}}": "updated",
}


def render_svg(stats: dict) -> str | None:
    """
    Load the SVG template and substitute all known placeholders.
    Returns the rendered SVG string, or None if the template is missing.
    """
    if not os.path.exists(SVG_TEMPLATE_PATH):
        print(
            f"  ⚠️  SVG template not found at {SVG_TEMPLATE_PATH}; skipping render.",
            file=sys.stderr,
        )
        return None

    with open(SVG_TEMPLATE_PATH, "r", encoding="utf-8") as fh:
        svg = fh.read()

    for placeholder, stat_key in PLACEHOLDER_MAP.items():
        val = stats.get(stat_key, "N/A")
        if isinstance(val, int):
            value_str = f"{val:,}"
        else:
            value_str = escape(str(val))
        svg = svg.replace(placeholder, value_str)

    return svg


def render_lang_telemetry_svg(stats: dict) -> str:
    """Dynamically render generated/lang-telemetry.svg from live GraphQL stats."""
    w, h = 430, 292
    languages = stats.get("languages") or []
    recent_weeks = stats.get("recent_weeks") or []
    total_contribs = stats.get("total_contributions", 0)
    cur_streak = stats.get("current_streak", 0)
    best_streak = stats.get("longest_streak", 0)

    # Stacked proportional language spectrum bar
    spec_x, spec_y, spec_w, spec_h = 20, 56, 390, 12
    spec_segments: list[str] = []
    cur_x = float(spec_x)
    for idx, lang in enumerate(languages):
        seg_w = (
            (spec_x + spec_w - cur_x)
            if idx == len(languages) - 1
            else max(3.0, spec_w * lang["percent"] / 100.0)
        )
        if cur_x + seg_w > spec_x + spec_w:
            seg_w = max(0.0, spec_x + spec_w - cur_x)
        if seg_w > 0:
            spec_segments.append(
                f'<rect x="{cur_x:.1f}" y="{spec_y}" width="{seg_w:.1f}" '
                f'height="{spec_h}" fill="{lang["color"]}"/>'
            )
            cur_x += seg_w

    # 2-column language legend pills (up to 6 items)
    legend_svg: list[str] = []
    for idx, lang in enumerate(languages[:6]):
        col_i = idx % 2
        row_i = idx // 2
        lx = 20 + col_i * 198
        ly = 82 + row_i * 27
        short_name = "Jupyter" if lang["name"] == "Jupyter Notebook" else lang["name"]
        legend_svg.append(
            f'<rect x="{lx}" y="{ly}" width="190" height="22" rx="2" '
            f'fill="{PALETTE["bg_deep"]}" stroke="{PALETTE["border"]}" stroke-width="0.8"/>'
        )
        legend_svg.append(
            f'<rect x="{lx + 7}" y="{ly + 7}" width="8" height="8" rx="1" fill="{lang["color"]}"/>'
        )
        legend_svg.append(
            f'<text x="{lx + 21}" y="{ly + 15}" font-family="{MONO_FONT}" font-size="10.5" '
            f'fill="{PALETTE["text"]}">{escape(short_name)}</text>'
        )
        legend_svg.append(
            f'<text x="{lx + 182}" y="{ly + 15}" text-anchor="end" font-family="{MONO_FONT}" '
            f'font-size="10.5" font-weight="700" fill="{lang["color"]}">{lang["percent"]:.1f}%</text>'
        )

    # 24-week contribution pixel heatmap
    heat_cells: list[str] = []
    hx0, hy0 = 20, 194
    cell, step = 6, 8
    for wi, week in enumerate(recent_weeks[-24:]):
        for di, cnt in enumerate(week[:7]):
            if cnt == 0:
                cfill = PALETTE["bg_deep"]
            elif cnt <= 2:
                cfill = "#164E63"
            elif cnt <= 5:
                cfill = "#0E7490"
            elif cnt <= 10:
                cfill = PALETTE["cyan"]
            else:
                cfill = PALETTE["mint"]
            cx = hx0 + wi * step
            cy = hy0 + di * step
            heat_cells.append(
                f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="1" fill="{cfill}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg"
     width="{w}" height="{h}"
     viewBox="0 0 {w} {h}"
     role="img"
     aria-label="Dynamic Language Spectrum and Contribution Pulse">
  <defs>
    <pattern id="scan-lang" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" opacity="0.16"/>
    </pattern>
    <clipPath id="spec-clip">
      <rect x="{spec_x}" y="{spec_y}" width="{spec_w}" height="{spec_h}" rx="3"/>
    </clipPath>
  </defs>
  <rect width="{w}" height="{h}" rx="5" fill="{PALETTE['bg_deep']}"/>
  <rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="3" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="5" fill="url(#scan-lang)"/>
  <rect x="6" y="6" width="{w - 12}" height="3" fill="{PALETTE['cyan']}"/>

  <!-- Header -->
  <rect x="7" y="9" width="{w - 14}" height="28" fill="{PALETTE['bg']}"/>
  <rect x="20" y="19" width="8" height="8" rx="1" fill="{PALETTE['blue']}"/>
  <rect x="32" y="19" width="8" height="8" rx="1" fill="{PALETTE['mint']}"/>
  <text x="48" y="27" font-family="{MONO_FONT}" font-size="11" font-weight="700" letter-spacing="0.6" fill="{PALETTE['cyan_bright']}">LANG.SPECTRUM // PULSE</text>
  <text x="410" y="27" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">LIVE GRAPHQL</text>

  <!-- Spectrum bar -->
  <rect x="{spec_x}" y="{spec_y}" width="{spec_w}" height="{spec_h}" rx="3" fill="{PALETTE['bg_deep']}" stroke="{PALETTE['border']}" stroke-width="0.8"/>
  <g clip-path="url(#spec-clip)">
    {"".join(spec_segments)}
  </g>

  <!-- Language legend grid -->
  {"".join(legend_svg)}

  <!-- Divider -->
  <line x1="20" y1="172" x2="410" y2="172" stroke="{PALETTE['border']}" stroke-width="1"/>
  <text x="20" y="186" font-family="{MONO_FONT}" font-size="10" font-weight="700" letter-spacing="0.7" fill="{PALETTE['muted']}">24-WEEK ACTIVITY HEATMAP</text>
  <text x="410" y="186" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['mint']}">{total_contribs:,} contribs (1Y)</text>

  <!-- Heatmap -->
  <rect x="16" y="191" width="198" height="62" rx="2" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" stroke-width="0.8"/>
  <g>
    {"".join(heat_cells)}
  </g>

  <!-- Right Streak Cards -->
  <rect x="224" y="191" width="186" height="29" rx="2" fill="{PALETTE['bg_deep']}" stroke="{PALETTE['border']}" stroke-width="0.8"/>
  <rect x="224" y="191" width="3" height="29" fill="{PALETTE['mint']}"/>
  <text x="234" y="209" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">CURRENT STREAK</text>
  <text x="402" y="210" text-anchor="end" font-family="{MONO_FONT}" font-size="12" font-weight="700" fill="{PALETTE['mint']}">{cur_streak}d</text>

  <rect x="224" y="224" width="186" height="29" rx="2" fill="{PALETTE['bg_deep']}" stroke="{PALETTE['border']}" stroke-width="0.8"/>
  <rect x="224" y="224" width="3" height="29" fill="{PALETTE['amber']}"/>
  <text x="234" y="242" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">LONGEST STREAK</text>
  <text x="402" y="243" text-anchor="end" font-family="{MONO_FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">{best_streak}d</text>

  <!-- Footer -->
  <text x="20" y="274" font-family="{MONO_FONT}" font-size="9.5" fill="{PALETTE['muted']}">SOURCE: OWNED NON-FORK REPOS (BYTES)</text>
  <rect x="348" y="264" width="62" height="14" rx="2" fill="{PALETTE['bg_deep']}" stroke="{PALETTE['cyan']}" stroke-opacity="0.4" stroke-width="0.8"/>
  <text x="379" y="274" text-anchor="middle" font-family="{MONO_FONT}" font-size="9" font-weight="700" fill="{PALETTE['cyan']}">DYNAMIC</text>
</svg>
"""


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main() -> None:
    print(f"🔄 Fetching GitHub stats for @{GITHUB_USERNAME} …")

    # ---- Fetch ----
    try:
        gql_data = graphql_query(GRAPHQL_QUERY)
    except Exception as exc:
        print(f"❌ GraphQL request failed: {exc}", file=sys.stderr)
        print("   Existing files will be preserved.", file=sys.stderr)
        sys.exit(0)   # Graceful — don't break CI

    # ---- Parse ----
    try:
        stats = parse_graphql_stats(gql_data)
    except Exception as exc:
        print(f"❌ Failed to parse GraphQL response: {exc}", file=sys.stderr)
        sys.exit(0)

    # Fetch all-time contributions across active years (best-effort)
    try:
        all_time = fetch_all_time_contributions(stats.get("contribution_years", []))
        if all_time is not None and all_time > 0:
            stats["all_time_contributions"] = all_time
    except Exception as exc:
        print(f"  ⚠️  All-time contribution lookup skipped: {exc}", file=sys.stderr)

    stats["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    print("  📊 Stats fetched:")
    for k in (
        "repos",
        "stars",
        "followers",
        "commits_year",
        "prs",
        "issues",
        "top_language",
        "total_contributions",
        "all_time_contributions",
        "current_streak",
        "longest_streak",
        "updated",
    ):
        print(f"     {k}: {stats.get(k)}")

    # ---- Write JSON ----
    json_payload = {
        k: stats[k]
        for k in (
            "repos",
            "stars",
            "followers",
            "commits_year",
            "prs",
            "issues",
            "top_language",
            "total_contributions",
            "all_time_contributions",
            "current_streak",
            "longest_streak",
            "languages",
            "updated",
        )
    }
    json_content = json.dumps(json_payload, indent=2) + "\n"
    write_if_changed(STATS_JSON_PATH, json_content)

    # ---- Render + write Terminal Stats SVG ----
    svg_content = render_svg(stats)
    if svg_content is not None:
        write_if_changed(SVG_OUTPUT_PATH, svg_content)

    # ---- Render + write Language & Pulse SVG ----
    lang_svg = render_lang_telemetry_svg(stats)
    write_if_changed(LANG_SVG_OUTPUT_PATH, lang_svg)

    print("✅ Done.")


if __name__ == "__main__":
    main()
