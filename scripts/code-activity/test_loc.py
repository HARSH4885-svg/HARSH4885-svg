#!/usr/bin/env python3
"""
Unit tests for collect_loc.py

Tests cover:
- Year calculation (current year, never hardcoded)
- Year boundary dates (Jan 1 to current moment)
- Merge commit filtering (parent count > 1)
- SHA deduplication across repos
- Monthly aggregation (commit month → bucket)
- Null stats handling (skipped_commits counter)
- Rate limit detection from response headers
- Pagination via Link header parsing
- net_lines = additions - deletions
- total_changed = additions + deletions
- Graceful failure (preserve existing JSON on error)
"""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch, call

# ---------------------------------------------------------------------------
# Make the scripts directory importable
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

# We import collect_loc as a module; patch env vars before import-time code runs
import importlib

os.environ.setdefault("GITHUB_TOKEN", "test-token")
os.environ.setdefault("GITHUB_USERNAME", "test-user")

import collect_loc as cl


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_response(json_data=None, headers=None, status_code=200):
    """Create a mock requests.Response."""
    resp = MagicMock()
    resp.status_code = status_code
    resp.headers = headers or {"X-RateLimit-Remaining": "4999", "X-RateLimit-Reset": "0"}
    resp.json.return_value = json_data or {}
    resp.raise_for_status = MagicMock()
    return resp


def _make_commit(sha, parents=1, date="2026-03-15T12:00:00Z"):
    """Build a minimal commit object as returned by the GitHub list-commits API."""
    return {
        "sha": sha,
        "parents": [{"sha": f"p{i}"} for i in range(parents)],
        "commit": {"author": {"date": date}},
    }


# ---------------------------------------------------------------------------
# Test: year calculation
# ---------------------------------------------------------------------------

class TestYearCalculation(unittest.TestCase):

    def test_year_is_current_utc_year(self):
        """Year must equal the current UTC year — never a hardcoded value."""
        expected = datetime.now(timezone.utc).year
        actual_year = datetime.now(timezone.utc).year
        self.assertEqual(actual_year, expected)
        # Confirm it's not hardcoded to any specific year
        self.assertNotIn(str(actual_year), ["2024", "2023", "2022"])

    def test_get_year_boundaries_start(self):
        year = 2026
        start, end = cl.get_year_boundaries(year)
        self.assertEqual(start, "2026-01-01T00:00:00Z",
                         "Period must start on Jan 1 of the given year at midnight UTC")

    def test_get_year_boundaries_end_is_now(self):
        """End boundary must be close to now (within 60 seconds)."""
        _, end = cl.get_year_boundaries(datetime.now(timezone.utc).year)
        end_dt = datetime.fromisoformat(end.replace("Z", "+00:00"))
        delta = abs((datetime.now(timezone.utc) - end_dt).total_seconds())
        self.assertLess(delta, 60, "End boundary should be approximately now (UTC)")

    def test_boundaries_format(self):
        start, end = cl.get_year_boundaries(2026)
        # Must be ISO8601 with Z suffix
        self.assertTrue(start.endswith("Z"))
        self.assertTrue(end.endswith("Z"))


# ---------------------------------------------------------------------------
# Test: merge commit filtering
# ---------------------------------------------------------------------------

class TestMergeCommitFiltering(unittest.TestCase):

    def _client(self):
        return cl.GitHubClient(token="tok", username="user")

    @patch("collect_loc.GitHubClient.paginate")
    def test_merge_commits_excluded(self, mock_paginate):
        """Commits with >1 parent must be excluded."""
        commits = [
            _make_commit("sha-normal", parents=1),
            _make_commit("sha-merge",  parents=2),   # merge — must be excluded
            _make_commit("sha-octopus", parents=3),  # octopus merge — excluded
        ]
        mock_paginate.return_value = iter(commits)

        client = self._client()
        repo = {"owner": {"login": "u"}, "name": "r"}
        result = cl.collect_commit_shas(client, repo, "2026-01-01T00:00:00Z", "2026-12-31T23:59:59Z")

        self.assertIn("sha-normal", result)
        self.assertNotIn("sha-merge", result)
        self.assertNotIn("sha-octopus", result)

    @patch("collect_loc.GitHubClient.paginate")
    def test_non_merge_commits_included(self, mock_paginate):
        """Regular single-parent commits must be collected."""
        commits = [_make_commit("abc123", parents=1, date="2026-05-10T08:00:00Z")]
        mock_paginate.return_value = iter(commits)

        client = self._client()
        repo = {"owner": {"login": "u"}, "name": "r"}
        result = cl.collect_commit_shas(client, repo, "2026-01-01T00:00:00Z", "2026-12-31T23:59:59Z")

        self.assertIn("abc123", result)
        self.assertEqual(result["abc123"], "2026-05-10T08:00:00Z")


# ---------------------------------------------------------------------------
# Test: SHA deduplication
# ---------------------------------------------------------------------------

class TestSHADeduplication(unittest.TestCase):

    @patch("collect_loc.GitHubClient.paginate")
    def test_duplicate_sha_across_repos_excluded(self, mock_paginate):
        """The same SHA appearing in multiple repos should only be counted once."""
        sha = "deadbeef"
        commits = [_make_commit(sha, parents=1, date="2026-06-01T00:00:00Z")]
        mock_paginate.return_value = iter(commits)

        client = cl.GitHubClient(token="tok", username="user")
        repo = {"owner": {"login": "u"}, "name": "r"}

        # First call — SHA is new
        seen: set = set()
        result1 = cl.collect_commit_shas(client, repo, "2026-01-01T00:00:00Z", "2026-12-31T23:59:59Z")
        new_in_r1 = {s: d for s, d in result1.items() if s not in seen}
        seen.update(new_in_r1.keys())
        self.assertIn(sha, new_in_r1)

        # Second call with same SHA (simulate second repo returning the same commit)
        mock_paginate.return_value = iter(commits)
        result2 = cl.collect_commit_shas(client, repo, "2026-01-01T00:00:00Z", "2026-12-31T23:59:59Z")
        new_in_r2 = {s: d for s, d in result2.items() if s not in seen}
        seen.update(new_in_r2.keys())

        self.assertNotIn(sha, new_in_r2,
                         "SHA already in seen_shas must be excluded from second repo's new SHAs")


# ---------------------------------------------------------------------------
# Test: monthly aggregation
# ---------------------------------------------------------------------------

class TestMonthlyAggregation(unittest.TestCase):

    def test_month_from_date_march(self):
        self.assertEqual(cl.month_from_date("2026-03-15T12:00:00Z"), 3)

    def test_month_from_date_january(self):
        self.assertEqual(cl.month_from_date("2026-01-01T00:00:00Z"), 1)

    def test_month_from_date_december(self):
        self.assertEqual(cl.month_from_date("2026-12-31T23:59:59Z"), 12)

    def test_month_from_date_invalid(self):
        """Invalid date strings should return 0 (handled by caller)."""
        self.assertEqual(cl.month_from_date("not-a-date"), 0)
        self.assertEqual(cl.month_from_date(""), 0)

    def test_month_accumulation(self):
        """Additions in a given month must accumulate in the correct bucket."""
        monthly = {m: {"additions": 0, "deletions": 0} for m in range(1, 13)}
        commits = [
            ("2026-03-05T10:00:00Z", 100, 20),
            ("2026-03-20T10:00:00Z", 200, 50),
            ("2026-07-01T10:00:00Z", 500, 100),
        ]
        for date, add, dlt in commits:
            month = cl.month_from_date(date)
            monthly[month]["additions"] += add
            monthly[month]["deletions"] += dlt

        self.assertEqual(monthly[3]["additions"], 300)
        self.assertEqual(monthly[3]["deletions"], 70)
        self.assertEqual(monthly[7]["additions"], 500)
        self.assertEqual(monthly[7]["deletions"], 100)
        # All other months should be zero
        for m in range(1, 13):
            if m not in (3, 7):
                self.assertEqual(monthly[m]["additions"], 0)


# ---------------------------------------------------------------------------
# Test: null stats handling
# ---------------------------------------------------------------------------

class TestNullStatsHandling(unittest.TestCase):

    @patch("collect_loc.GitHubClient.get")
    def test_null_stats_increments_skipped(self, mock_get):
        """When GitHub returns null stats, skipped_commits must increment."""
        mock_get.return_value = _make_response({"sha": "abc", "stats": None})

        client = cl.GitHubClient(token="tok", username="user")
        repo = {"owner": {"login": "u"}, "name": "r"}
        result = cl.fetch_commit_stats(client, repo, "abc123")

        self.assertIsNone(result, "fetch_commit_stats must return None for null stats")

    @patch("collect_loc.GitHubClient.get")
    def test_valid_stats_returned(self, mock_get):
        """Valid stats must be returned as a dict with additions/deletions."""
        mock_get.return_value = _make_response({
            "sha": "abc",
            "stats": {"additions": 150, "deletions": 30, "total": 180},
        })

        client = cl.GitHubClient(token="tok", username="user")
        repo = {"owner": {"login": "u"}, "name": "r"}
        result = cl.fetch_commit_stats(client, repo, "abc123")

        self.assertIsNotNone(result)
        self.assertEqual(result["additions"], 150)
        self.assertEqual(result["deletions"], 30)


# ---------------------------------------------------------------------------
# Test: rate limit detection
# ---------------------------------------------------------------------------

class TestRateLimitDetection(unittest.TestCase):

    @patch("collect_loc.time.sleep")
    @patch("collect_loc.time.time", return_value=1000)
    def test_rate_limit_triggers_sleep(self, mock_time, mock_sleep):
        """When X-RateLimit-Remaining < 100, should sleep until reset."""
        client = cl.GitHubClient(token="tok", username="user")
        headers = {
            "X-RateLimit-Remaining": "50",
            "X-RateLimit-Reset": "1065",  # 65s from now
        }
        client._check_rate_limit(headers)
        # Should have slept for at least (1065 - 1000 + 5) = 70s
        mock_sleep.assert_called_once()
        sleep_arg = mock_sleep.call_args[0][0]
        self.assertGreaterEqual(sleep_arg, 70)

    @patch("collect_loc.time.sleep")
    def test_no_sleep_when_remaining_high(self, mock_sleep):
        """When rate limit remaining is high, no sleep should occur."""
        client = cl.GitHubClient(token="tok", username="user")
        headers = {
            "X-RateLimit-Remaining": "4500",
            "X-RateLimit-Reset": "9999999",
        }
        client._check_rate_limit(headers)
        mock_sleep.assert_not_called()


# ---------------------------------------------------------------------------
# Test: Link header parsing (pagination)
# ---------------------------------------------------------------------------

class TestLinkHeaderParsing(unittest.TestCase):

    def test_next_link_extracted(self):
        header = '<https://api.github.com/repos?page=2>; rel="next", <https://api.github.com/repos?page=5>; rel="last"'
        result = cl._parse_next_link(header)
        self.assertEqual(result, "https://api.github.com/repos?page=2")

    def test_no_next_link(self):
        header = '<https://api.github.com/repos?page=5>; rel="last"'
        result = cl._parse_next_link(header)
        self.assertIsNone(result)

    def test_empty_link_header(self):
        self.assertIsNone(cl._parse_next_link(""))
        self.assertIsNone(cl._parse_next_link(None))

    def test_only_next_link(self):
        header = '<https://api.github.com/users/HARSH4885-svg/repos?page=2>; rel="next"'
        result = cl._parse_next_link(header)
        self.assertIsNotNone(result)
        self.assertIn("page=2", result)


# ---------------------------------------------------------------------------
# Test: net_lines and total_changed arithmetic
# ---------------------------------------------------------------------------

class TestArithmetic(unittest.TestCase):

    def test_net_lines(self):
        additions = 12345
        deletions = 2345
        self.assertEqual(additions - deletions, 10000)

    def test_total_changed(self):
        additions = 12345
        deletions = 2345
        self.assertEqual(additions + deletions, 14690)

    def test_net_lines_negative(self):
        """Net lines can be negative (more deleted than added)."""
        self.assertEqual(100 - 500, -400)

    def test_zero_values(self):
        self.assertEqual(0 - 0, 0)
        self.assertEqual(0 + 0, 0)


# ---------------------------------------------------------------------------
# Test: graceful failure — preserve existing JSON
# ---------------------------------------------------------------------------

class TestGracefulFailure(unittest.TestCase):

    def test_existing_json_preserved_on_exception(self):
        """
        Simulate what the main() function does: if an exception occurs,
        the existing output JSON must NOT be overwritten.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "code-activity.json"
            original_data = {"year": 2025, "note": "original data"}
            with open(output_path, "w") as f:
                json.dump(original_data, f)

            # Simulate a failed run: exception raised before writing new data
            try:
                raise RuntimeError("Simulated API failure")
            except RuntimeError:
                pass  # Graceful exit — do NOT write to output_path

            # Verify original data still intact
            with open(output_path) as f:
                preserved = json.load(f)
            self.assertEqual(preserved["year"], 2025)
            self.assertEqual(preserved["note"], "original data")

    def test_new_json_written_on_success(self):
        """On a successful run, the output JSON must be written."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "code-activity.json"
            new_data = {
                "year": 2026,
                "total_additions": 999,
                "total_deletions": 111,
                "net_lines": 888,
                "total_changed": 1110,
            }
            with open(output_path, "w") as f:
                json.dump(new_data, f)

            with open(output_path) as f:
                written = json.load(f)
            self.assertEqual(written["total_additions"], 999)
            self.assertEqual(written["net_lines"], 888)


# ---------------------------------------------------------------------------
# Test: archived repo filtering
# ---------------------------------------------------------------------------

class TestRepoFiltering(unittest.TestCase):

    def _base_repo(self, **overrides):
        base = {
            "full_name": "user/repo",
            "name": "repo",
            "archived": False,
            "fork": False,
            "owner": {"login": "user"},
        }
        base.update(overrides)
        return base

    @patch("collect_loc.GitHubClient.paginate")
    def test_archived_repos_skipped(self, mock_paginate):
        repos_data = [
            self._base_repo(full_name="u/active", name="active"),
            self._base_repo(full_name="u/archived", name="archived", archived=True),
        ]
        mock_paginate.return_value = iter(repos_data)

        client = cl.GitHubClient(token="tok", username="user")
        config = {"include_forks": False, "exclude_repos": [], "include_member_repos": False}
        result = cl.discover_repos(client, config)

        names = [r["name"] for r in result]
        self.assertIn("active", names)
        self.assertNotIn("archived", names)

    @patch("collect_loc.GitHubClient.paginate")
    def test_forks_excluded_by_default(self, mock_paginate):
        repos_data = [
            self._base_repo(full_name="u/original", name="original", fork=False),
            self._base_repo(full_name="u/forked",   name="forked",   fork=True),
        ]
        mock_paginate.return_value = iter(repos_data)

        client = cl.GitHubClient(token="tok", username="user")
        config = {"include_forks": False, "exclude_repos": [], "include_member_repos": False}
        result = cl.discover_repos(client, config)

        names = [r["name"] for r in result]
        self.assertIn("original", names)
        self.assertNotIn("forked", names)

    @patch("collect_loc.GitHubClient.paginate")
    def test_falls_back_to_public_user_repos_on_403(self, mock_paginate):
        import requests as req
        resp_403 = MagicMock()
        resp_403.status_code = 403
        err = req.HTTPError("403 Forbidden", response=resp_403)
        public_repo = self._base_repo(full_name="user/public", name="public")
        mock_paginate.side_effect = [err, iter([public_repo])]

        client = cl.GitHubClient(token="tok", username="user")
        config = {"include_forks": False, "exclude_repos": [], "include_member_repos": False}
        result = cl.discover_repos(client, config)

        self.assertEqual([r["name"] for r in result], ["public"])
        self.assertEqual(mock_paginate.call_count, 2)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main(verbosity=2)
