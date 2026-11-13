#!/usr/bin/env python3
"""
GitHub Statistics Updater
Fetches stats via GitHub GraphQL + REST APIs and renders a chess-themed SVG.
"""

import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME", "HARSH4885-svg")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GENERATED_DIR = os.path.join(BASE_DIR, "generated")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

STATS_JSON_PATH = os.path.join(GENERATED_DIR, "github-stats.json")
SVG_TEMPLATE_PATH = os.path.join(ASSETS_DIR, "terminal-stats.svg")
SVG_OUTPUT_PATH = os.path.join(GENERATED_DIR, "terminal-stats.svg")

GRAPHQL_URL = "https://api.github.com/graphql"
REST_URL = "https://api.github.com"

GRAPHQL_QUERY = """
{
  user(login: "%s") {
    repositories(first: 100, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        primaryLanguage { name }
      }
    }
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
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

def parse_graphql_stats(data: dict) -> dict:
    """
    Extract individual statistics from a GraphQL response dict.

    Returns a flat dict with keys:
        repos, stars, followers, commits_year, prs, issues, top_language
    """
    user = data["user"]

    repos_data = user["repositories"]
    repo_count: int = repos_data["totalCount"]

    nodes = repos_data.get("nodes", [])

    # Stars: sum of stargazerCount across all non-fork repos
    stars: int = count_stars(nodes)

    # Top language: most frequent primaryLanguage across non-fork repos
    top_lang: str = detect_top_language(nodes)

    followers: int = user["followers"]["totalCount"]

    contributions = user["contributionsCollection"]
    commits_year: int = contributions["totalCommitContributions"]
    prs: int = contributions["totalPullRequestContributions"]
    issues: int = contributions["totalIssueContributions"]

    return {
        "repos": repo_count,
        "stars": stars,
        "followers": followers,
        "commits_year": commits_year,
        "prs": prs,
        "issues": issues,
        "top_language": top_lang,
    }


def count_stars(nodes: list) -> int:
    """Sum stargazerCount across a list of repository nodes."""
    return sum(node.get("stargazerCount", 0) for node in nodes)


def detect_top_language(nodes: list) -> str:
    """
    Return the most frequently occurring primaryLanguage name
    across the given repository nodes.  Falls back to 'Unknown'.
    """
    languages = []
    for node in nodes:
        lang = node.get("primaryLanguage")
        if lang and lang.get("name"):
            languages.append(lang["name"])

    if not languages:
        return "Unknown"

    counter = Counter(languages)
    return counter.most_common(1)[0][0]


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
        value = str(stats.get(stat_key, "N/A"))
        svg = svg.replace(placeholder, value)

    return svg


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

    stats["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    print("  📊 Stats fetched:")
    for k, v in stats.items():
        print(f"     {k}: {v}")

    # ---- Write JSON ----
    json_content = json.dumps(stats, indent=2) + "\n"
    write_if_changed(STATS_JSON_PATH, json_content)

    # ---- Render + write SVG ----
    svg_content = render_svg(stats)
    if svg_content is not None:
        write_if_changed(SVG_OUTPUT_PATH, svg_content)

    print("✅ Done.")


if __name__ == "__main__":
    main()
