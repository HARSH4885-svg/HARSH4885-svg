#!/usr/bin/env python3
"""
Unit tests for scripts/quote-updater/rotate_quote.py
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch, mock_open
import xml.etree.ElementTree as ET

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))

import rotate_quote as rq

class TestQuoteRotator(unittest.TestCase):
    def test_quotes_list_non_empty(self):
        self.assertGreaterEqual(len(rq.QUOTES), 5)
        for q in rq.QUOTES:
            self.assertIsInstance(q, str)
            self.assertTrue(len(q) > 10)

    def test_escape_xml(self):
        raw = 'Special & <chars> "quoted" \'apostrophe\''
        escaped = rq.escape_xml(raw)
        self.assertNotIn("<", escaped)
        self.assertNotIn(">", escaped)
        self.assertIn("&amp;", escaped)
        self.assertIn("&lt;", escaped)

    def test_render_svg_valid_xml(self):
        for quote in rq.QUOTES:
            svg = rq.render_svg(quote)
            root = ET.fromstring(svg)
            self.assertEqual(root.attrib.get("width"), "800")
            self.assertEqual(root.attrib.get("height"), "110")

    def test_rotation_advancement(self):
        with patch.object(rq, "load_quote_state", return_value={"index": 1, "quote": rq.QUOTES[1]}):
            with patch.object(rq, "QUOTE_JSON_PATH") as mock_path:
                mock_path.parent.mkdir.return_value = None
                with patch("builtins.open", mock_open()):
                    next_state = rq.rotate_quote(advance=True)
                    self.assertEqual(next_state["index"], 2)
                    self.assertEqual(next_state["quote"], rq.QUOTES[2])

    def test_rotation_wrap_around(self):
        last_idx = len(rq.QUOTES) - 1
        with patch.object(rq, "load_quote_state", return_value={"index": last_idx, "quote": rq.QUOTES[last_idx]}):
            with patch.object(rq, "QUOTE_JSON_PATH") as mock_path:
                mock_path.parent.mkdir.return_value = None
                with patch("builtins.open", mock_open()):
                    next_state = rq.rotate_quote(advance=True)
                    self.assertEqual(next_state["index"], 0)
                    self.assertEqual(next_state["quote"], rq.QUOTES[0])

if __name__ == "__main__":
    unittest.main()
