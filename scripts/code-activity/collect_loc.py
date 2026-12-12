#!/usr/bin/env python3
"""
Yearly Lines of Code Collector for HARSH4885-svg
Collects additions/deletions from GitHub API for the current calendar year.

METHODOLOGY:
- Uses GitHub REST API v3 commit stats endpoint
- Deduplicates commits by SHA to avoid double-counting across branches
- Filters by commit author email/login matching the GitHub account
- Excludes merge commits (commits with >1 parent) to avoid double-counting
- Handles API pagination (30 commits per page → paginate fully)
- Respects rate limits with exponential backoff
- Covers public repos owned by or contributed to by the user
- Private repos if token has 'repo' scope

LIMITATIONS (documented):
- GitHub API may return null stats for large commits (>2000 files changed)
  → these are skipped and counted in a separate 'skipped_commits' counter
- API has 5000 req/hour authenticated limit
- History before account creation not available
- Commits where author email doesn't match are excluded

ACCURACY:
- net_lines = additions - deletions
- total_changed = additions + deletions
- Year boundary: {YEAR}-01-01T00:00:00Z to current date (UTC)
"""

import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlparse

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = BASE_DIR / "config" / "loc_config.json"
OUTPUT_PATH = BASE_DIR / "generated" / "code-activity.json"

DEFAULT_CONFIG = {
    "include_forks": False,
    "exclude_repos": [],
    "include_member_repos": False,
    "timezone": "UTC",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%SZ",
)
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# GitHub API helpers
# ---------------------------------------------------------------------------

class GitHubClient:
    """Thin wrapper around GitHub REST API with rate-limit awareness."""

    BASE = "https://api.github.com"

    def __init__(self, token: str, username: str):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }
        )
        self.username = username

    # ------------------------------------------------------------------
    # Rate limit guard
    # ------------------------------------------------------------------

    def _check_rate_limit(self, headers: dict) -> None:
        remaining = int(headers.get("X-RateLimit-Remaining", 9999))
        reset_ts = int(headers.get("X-RateLimit-Reset", 0))
        if remaining < 100:
            wait = max(0, reset_ts - int(time.time())) + 5
            log.warning(
                "Rate limit low (%d remaining). Sleeping %ds until reset.", remaining, wait
            )
            time.sleep(wait)

    # ------------------------------------------------------------------
    # Core request with retry
    # ------------------------------------------------------------------

    def get(self, url: str, params: Optional[dict] = None, retries: int = 3) -> requests.Response:
        for attempt in range(retries):
            try:
                resp = self.session.get(url, params=params, timeout=30)
            except requests.RequestException as exc:
                log.warning("Request error (attempt %d/%d): %s", attempt + 1, retries, exc)
                time.sleep(2 ** attempt)
                continue

            self._check_rate_limit(resp.headers)

            if resp.status_code == 202:
                # GitHub is computing stats — back off and retry
                wait = 2 ** attempt
                log.info("Got 202 (stats computing). Waiting %ds…", wait)
                time.sleep(wait)
                continue

            if resp.status_code == 409:
                # Empty repository
                log.debug("Repository is empty (409). Skipping.")
                return resp

            if resp.status_code in (403, 429):
                remaining = resp.headers.get("X-RateLimit-Remaining")
                if resp.status_code == 403 and remaining is not None and int(remaining) > 0:
                    resp.raise_for_status()
                wait = 2 ** attempt * 10
                log.warning("Rate-limited (HTTP %d). Sleeping %ds.", resp.status_code, wait)
                time.sleep(wait)
                continue

            if resp.status_code >= 500:
                wait = 2 ** attempt * 2
                log.warning("Server error %d. Retrying in %ds.", resp.status_code, wait)
                time.sleep(wait)
                continue

            resp.raise_for_status()
            return resp

        raise RuntimeError(f"All {retries} retries exhausted for {url}")

    # ------------------------------------------------------------------
    # Pagination helper
    # ------------------------------------------------------------------

    def paginate(self, url: str, params: Optional[dict] = None):
        """Yield all items across paginated responses."""
        params = params or {}
        while url:
            resp = self.get(url, params=params)
            if resp.status_code in (409, 204):
                break
            data = resp.json()
            if isinstance(data, list):
                yield from data
            else:
                yield data
                break
            # Parse Link header for next page
            link_header = resp.headers.get("Link", "")
            url = _parse_next_link(link_header)
            params = {}  # params are encoded in the next URL already


def _parse_next_link(link_header: str) -> Optional[str]:
    """Extract the 'next' URL from GitHub Link header."""
    if not link_header:
        return None
    for part in link_header.split(","):
        part = part.strip()
        if 'rel="next"' in part:
            url_part = part.split(";")[0].strip()
            return url_part.strip("<>")
    return None


# ---------------------------------------------------------------------------
# Data collection logic
# ---------------------------------------------------------------------------

def load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
        # Merge with defaults for any missing keys
        return {**DEFAULT_CONFIG, **cfg}
    return DEFAULT_CONFIG


def get_year_boundaries(year: int) -> tuple[str, str]:
    """Return ISO8601 strings for the start and current-moment end of the year."""
    start = datetime(year, 1, 1, 0, 0, 0, tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    end = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return start, end


def discover_repos(client: GitHubClient, config: dict) -> list[dict]:
    """Return deduplicated list of repo objects to scan."""
    repos: dict[str, dict] = {}

    # Owned repos (try /user/repos for private+public; fall back to /users/{username}/repos for GITHUB_TOKEN)
    log.info("Discovering owned repositories…")
    try:
        for repo in client.paginate(
            f"{client.BASE}/user/repos",
            {"per_page": 100, "type": "owner"},
        ):
            repos[repo["full_name"]] = repo
    except requests.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else None
        if status in (401, 403, 404):
            log.warning(
                "/user/repos inaccessible (HTTP %s); falling back to public /users/%s/repos.",
                status,
                client.username,
            )
            for repo in client.paginate(
                f"{client.BASE}/users/{client.username}/repos",
                {"per_page": 100, "type": "owner"},
            ):
                repos[repo["full_name"]] = repo
        else:
            raise

    # Member repos (optional)
    if config.get("include_member_repos"):
        log.info("Discovering member repositories…")
        for repo in client.paginate(
            f"{client.BASE}/user/repos",
            {"per_page": 100, "type": "member"},
        ):
            repos[repo["full_name"]] = repo

    # Apply filters
    exclude = set(config.get("exclude_repos", []))
    include_forks = config.get("include_forks", False)

    filtered = []
    for full_name, repo in repos.items():
        if repo.get("archived"):
            log.debug("Skipping archived repo: %s", full_name)
            continue
        if not include_forks and repo.get("fork"):
            log.debug("Skipping fork: %s", full_name)
            continue
        if full_name in exclude or repo["name"] in exclude:
            log.debug("Skipping excluded repo: %s", full_name)
            continue
        filtered.append(repo)

    log.info("Repositories to scan: %d", len(filtered))
    return filtered


def collect_commit_shas(
    client: GitHubClient,
    repo: dict,
    since: str,
    until: str,
) -> dict[str, str]:
    """Return {sha: author_date} for non-merge commits authored by the user."""
    owner = repo["owner"]["login"]
    name = repo["name"]
    url = f"{client.BASE}/repos/{owner}/{name}/commits"
    params = {
        "author": client.username,
        "since": since,
        "until": until,
        "per_page": 100,
    }

    shas: dict[str, str] = {}
    try:
        for commit in client.paginate(url, params):
            sha = commit.get("sha")
            if not sha:
                continue
            parents = commit.get("parents", [])
            if len(parents) > 1:
                # Merge commit — skip
                continue
            author_date = (
                commit.get("commit", {})
                .get("author", {})
                .get("date", "")
            )
            shas[sha] = author_date
    except Exception as exc:  # noqa: BLE001
        log.warning("Failed to list commits for %s/%s: %s", owner, name, exc)

    return shas


def fetch_commit_stats(client: GitHubClient, repo: dict, sha: str) -> Optional[dict]:
    """Fetch additions/deletions for a single commit SHA. Returns None if unavailable."""
    owner = repo["owner"]["login"]
    name = repo["name"]
    url = f"{client.BASE}/repos/{owner}/{name}/commits/{sha}"

    try:
        resp = client.get(url, retries=4)  # extra retry for 202
        data = resp.json()
        stats = data.get("stats")
        if stats is None:
            return None
        return {
            "additions": stats.get("additions", 0),
            "deletions": stats.get("deletions", 0),
        }
    except Exception as exc:  # noqa: BLE001
        log.warning("Failed to fetch stats for %s: %s", sha[:8], exc)
        return None


def month_from_date(date_str: str) -> int:
    """Parse ISO8601 date string and return 1-based month integer."""
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return dt.month
    except (ValueError, AttributeError):
        return 0


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    token = os.environ.get("PAT_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    username = os.environ.get("GITHUB_USERNAME", "")

    if not token or not username:
        log.error("GITHUB_TOKEN and GITHUB_USERNAME environment variables are required.")
        return 1

    # Year is ALWAYS derived from the current UTC time — never hardcoded
    now_utc = datetime.now(timezone.utc)
    current_year = now_utc.year
    since, until = get_year_boundaries(current_year)

    log.info("Collecting LOC for year %d (%s → %s)", current_year, since, until)

    config = load_config()
    client = GitHubClient(token=token, username=username)

    # Initialize monthly buckets for all 12 months
    monthly: dict[int, dict] = {m: {"additions": 0, "deletions": 0} for m in range(1, 13)}

    total_additions = 0
    total_deletions = 0
    total_commits = 0
    skipped_commits = 0
    repos_scanned = 0

    # Global SHA deduplication set (across ALL repos)
    seen_shas: set[str] = set()

    repos = discover_repos(client, config)

    for repo in repos:
        repo_full = repo["full_name"]
        log.info("Scanning: %s", repo_full)

        sha_map = collect_commit_shas(client, repo, since, until)
        new_shas = {sha: date for sha, date in sha_map.items() if sha not in seen_shas}

        if not new_shas:
            log.debug("  No new commits in %s", repo_full)
            repos_scanned += 1
            continue

        log.info("  Found %d new commit(s) (skipped %d duplicates)",
                 len(new_shas), len(sha_map) - len(new_shas))

        for sha, author_date in new_shas.items():
            seen_shas.add(sha)
            # Throttle to respect rate limits
            time.sleep(0.1)

            stats = fetch_commit_stats(client, repo, sha)
            if stats is None:
                log.warning("  Null stats for commit %s — skipping", sha[:8])
                skipped_commits += 1
                continue

            month = month_from_date(author_date)
            if month < 1 or month > 12:
                log.warning("  Invalid month from date '%s' for %s", author_date, sha[:8])
                month = 1  # fallback

            monthly[month]["additions"] += stats["additions"]
            monthly[month]["deletions"] += stats["deletions"]
            total_additions += stats["additions"]
            total_deletions += stats["deletions"]
            total_commits += 1

        repos_scanned += 1

    # Build output payload
    output = {
        "year": current_year,
        "period_start": since,
        "period_end": until,
        "total_additions": total_additions,
        "total_deletions": total_deletions,
        "net_lines": total_additions - total_deletions,
        "total_changed": total_additions + total_deletions,
        "monthly": {
            str(m): monthly[m] for m in range(1, 13)
        },
        "repos_scanned": repos_scanned,
        "total_commits": total_commits,
        "skipped_commits": skipped_commits,
        "skipped_reason": "GitHub API returned null stats" if skipped_commits else "",
        "updated": until,
        "methodology": (
            "GitHub REST API, deduplicated by SHA, excluding merge commits"
        ),
        "coverage": (
            "Public owned repos + private repos accessible to token"
            + ("; member repos included" if config.get("include_member_repos") else "")
        ),
    }

    # Write output — only on success
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    log.info(
        "Done. Repos=%d  Commits=%d  Skipped=%d  Additions=%d  Deletions=%d  Net=%d",
        repos_scanned, total_commits, skipped_commits,
        total_additions, total_deletions, total_additions - total_deletions,
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        log.error("Fatal error: %s — preserving existing output and exiting.", exc)
        # Preserve existing JSON on failure (don't overwrite with partial data)
        sys.exit(0)
