#!/usr/bin/env python3
"""
Unit tests for scripts/music-player/generate_music_card.py
"""

import unittest
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).parent
import sys
sys.path.insert(0, str(SCRIPT_DIR))

import generate_music_card as gmc

class TestMusicPlayer(unittest.TestCase):
    def test_get_fonts(self):
        fonts = gmc.get_fonts()
        self.assertIn("title", fonts)
        self.assertIn("artist", fonts)
        self.assertIn("meta", fonts)

    def test_generate_frames_dimensions_and_count(self):
        frames = gmc.generate_frames(w=800, h=120, num_frames=16)
        self.assertEqual(len(frames), 16)
        for frame in frames:
            self.assertEqual(frame.size, (800, 120))
            self.assertEqual(frame.mode, "RGB")

    def test_build_music_card(self):
        out_path = gmc.build_music_card()
        self.assertTrue(out_path.exists())
        self.assertGreater(out_path.stat().st_size, 1000)

        # Verify GIF properties
        with Image.open(out_path) as img:
            self.assertEqual(img.size, (800, 120))
            self.assertTrue(getattr(img, "is_animated", False))
            self.assertEqual(img.n_frames, 16)

if __name__ == "__main__":
    unittest.main()
