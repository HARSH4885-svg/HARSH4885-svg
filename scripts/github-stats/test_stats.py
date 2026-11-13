#!/usr/bin/env python3
"""
Unit tests for update_stats.py

Run:
    python3 -m unittest scripts/github-stats/test_stats.py -v
"""

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Import the module under test from its non-package path
# ---------------------------------------------------------------------------

_HERE = Path(__file__).parent
_MODULE_PATH = _HERE / "update_stats.py"

spec = importlib.util.spec_from_file_location("update_stats", _MODULE_PATH)
us = importlib.util.module_from_spec(spec)
spec.loader.exec_module(us)


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

SAMPLE_NODES = [
    {"stargazerCount": 10, "primaryLanguage": {"name": "TypeScript"}},
    {"stargazerCount": 5,  "primaryLanguage": {"name": "Python"}},
    {"stargazerCount": 2,  "primaryLanguage": {"name": "TypeScript"}},
    {"stargazerCount": 0,  "primaryLanguage": None},
    {"stargazerCount": 1,  "primaryLanguage": {"name": "Python"}},
]

SAMPLE_GQL_RESPONSE = {
    "user": {
        "repositories": {
            "totalCount": 36,
            "nodes": SAMPLE_NODES,
        },
        "followers": {"totalCount": 4},
        "contributionsCollection": {
            "totalCommitContributions": 100,
            "totalPullRequestContributions": 42,
            "totalIssueContributions": 1,
        },
    }
}


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestCountStars(unittest.TestCase):
    """count_stars() sums stargazerCount across all nodes."""

    def test_sum_star_counts(self):
        total = us.count_stars(SAMPLE_NODES)
        self.assertEqual(total, 18)   # 10+5+2+0+1

    def test_empty_nodes(self):
        self.assertEqual(us.count_stars([]), 0)

    def test_missing_key_treated_as_zero(self):
        nodes = [{"primaryLanguage": None}, {"stargazerCount": 3}]
        self.assertEqual(us.count_stars(nodes), 3)


class TestDetectTopLanguage(unittest.TestCase):
    """detect_top_language() returns the most frequent language."""

    def test_most_common_language(self):
        # TypeScript appears twice, Python twice — but TypeScript encountered first
        # Counter.most_common is stable for equal counts; we only need *a* winner.
        result = us.detect_top_language(SAMPLE_NODES)
        self.assertIn(result, ("TypeScript", "Python"))

    def test_clear_winner(self):
        nodes = [
            {"primaryLanguage": {"name": "Rust"}},
            {"primaryLanguage": {"name": "Rust"}},
            {"primaryLanguage": {"name": "Go"}},
        ]
        self.assertEqual(us.detect_top_language(nodes), "Rust")

    def test_all_null_languages(self):
        nodes = [{"primaryLanguage": None}, {"primaryLanguage": None}]
        self.assertEqual(us.detect_top_language(nodes), "Unknown")

    def test_empty_nodes(self):
        self.assertEqual(us.detect_top_language([]), "Unknown")

    def test_missing_name_key(self):
        nodes = [{"primaryLanguage": {}}]
        self.assertEqual(us.detect_top_language(nodes), "Unknown")


class TestParseGraphqlStats(unittest.TestCase):
    """parse_graphql_stats() correctly unpacks a full GraphQL response."""

    def setUp(self):
        self.stats = us.parse_graphql_stats(SAMPLE_GQL_RESPONSE)

    def test_repo_count(self):
        self.assertEqual(self.stats["repos"], 36)

    def test_star_count(self):
        self.assertEqual(self.stats["stars"], 18)

    def test_followers(self):
        self.assertEqual(self.stats["followers"], 4)

    def test_commits_year(self):
        self.assertEqual(self.stats["commits_year"], 100)

    def test_prs(self):
        self.assertEqual(self.stats["prs"], 42)

    def test_issues(self):
        self.assertEqual(self.stats["issues"], 1)

    def test_top_language_is_string(self):
        self.assertIsInstance(self.stats["top_language"], str)
        self.assertGreater(len(self.stats["top_language"]), 0)


class TestGraphqlQuery(unittest.TestCase):
    """graphql_query() makes a POST request and parses the response."""

    def test_successful_query(self):
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"user": {}}}
        mock_response.raise_for_status = MagicMock()

        with patch("requests.post", return_value=mock_response) as mock_post:
            result = us.graphql_query("{ dummy }")
            mock_post.assert_called_once()
            self.assertEqual(result, {"user": {}})

    def test_graphql_errors_raise(self):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "errors": [{"message": "Field 'xyz' doesn't exist"}]
        }
        mock_response.raise_for_status = MagicMock()

        with patch("requests.post", return_value=mock_response):
            with self.assertRaises(RuntimeError):
                us.graphql_query("{ bad_field }")

    def test_http_error_propagates(self):
        import requests as req

        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = req.HTTPError("403 Forbidden")

        with patch("requests.post", return_value=mock_response):
            with self.assertRaises(req.HTTPError):
                us.graphql_query("{ query }")

    def test_network_error_propagates(self):
        import requests as req

        with patch("requests.post", side_effect=req.ConnectionError("timeout")):
            with self.assertRaises(req.ConnectionError):
                us.graphql_query("{ query }")


class TestWriteIfChanged(unittest.TestCase):
    """write_if_changed() writes only when content has actually changed."""

    def test_new_file_is_written(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "out.txt")
            written = us.write_if_changed(path, "hello world")
            self.assertTrue(written)
            self.assertEqual(Path(path).read_text(), "hello world")

    def test_identical_content_not_rewritten(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "out.txt")
            Path(path).write_text("same content")
            written = us.write_if_changed(path, "same content")
            self.assertFalse(written)

    def test_changed_content_is_rewritten(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "out.txt")
            Path(path).write_text("old content")
            written = us.write_if_changed(path, "new content")
            self.assertTrue(written)
            self.assertEqual(Path(path).read_text(), "new content")

    def test_creates_missing_parent_directories(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "nested", "deep", "out.txt")
            written = us.write_if_changed(path, "nested content")
            self.assertTrue(written)
            self.assertTrue(Path(path).exists())


class TestMainGracefulApiFailure(unittest.TestCase):
    """main() must not crash or overwrite files when the API fails."""

    def test_api_failure_exits_gracefully(self):
        """When GraphQL request fails, main() should sys.exit(0) gracefully."""
        import requests as req

        with patch("requests.post", side_effect=req.ConnectionError("network down")):
            with self.assertRaises(SystemExit) as cm:
                us.main()
            self.assertEqual(cm.exception.code, 0)   # graceful exit

    def test_existing_json_preserved_on_failure(self):
        """Pre-existing stats JSON must not be touched when the API fails."""
        import requests as req

        seed = {"repos": 10, "note": "preserved"}

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "github-stats.json")
            Path(json_path).write_text(json.dumps(seed))

            with (
                patch.object(us, "STATS_JSON_PATH", json_path),
                patch("requests.post", side_effect=req.ConnectionError("down")),
            ):
                try:
                    us.main()
                except SystemExit:
                    pass

            preserved = json.loads(Path(json_path).read_text())
            self.assertEqual(preserved["repos"], 10)


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main(verbosity=2)
