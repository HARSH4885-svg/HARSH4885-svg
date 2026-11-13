#!/usr/bin/env python3
"""
Permanent Love Me Not Music Player Generator
HARSH4885-svg Profile README

Generates a looping animated GIF music player card in the chess-terminal aesthetic.
Dimensions: 800x120px
Song: Love Me Not (Ravyn Lenae)
"""

import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parents[2]
ASSETS_DIR = BASE_DIR / "assets"
GENERATED_DIR = BASE_DIR / "generated"
OUTPUT_GIF_PATH = ASSETS_DIR / "music-player.gif"
GENERATED_GIF_PATH = GENERATED_DIR / "music-player.gif"

def get_fonts():
    """Attempt to load high quality system fonts, falling back gracefully."""
    font_paths = {
        "mono_bold": ["/usr/share/fonts/adwaita-mono-fonts/AdwaitaMono-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSansMono-Bold.ttf"],
        "mono_reg": ["/usr/share/fonts/adwaita-mono-fonts/AdwaitaMono-Regular.ttf", "/usr/share/fonts/dejavu/DejaVuSansMono.ttf"],
        "symbola": ["/usr/share/fonts/gdouros-symbola/Symbola.ttf"]
    }

    def load_first(paths, size):
        for p in paths:
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
        return ImageFont.load_default()

    return {
        "title": load_first(font_paths["mono_bold"], 18),
        "artist": load_first(font_paths["mono_reg"], 12),
        "meta": load_first(font_paths["mono_reg"], 10),
        "symbola": load_first(font_paths["symbola"], 42),
    }

def generate_frames(w: int = 800, h: int = 120, num_frames: int = 16) -> list[Image.Image]:
    """Render all frames for the looping animated GIF."""
    bg = (10, 10, 10)           # #0a0a0a
    card_bg = (17, 17, 19)      # #111113
    border = (201, 168, 76)     # #c9a84c
    green = (74, 222, 128)      # #4ade80
    offwhite = (244, 244, 245)  # #f4f4f5
    gold = (201, 168, 76)       # #c9a84c
    gray = (140, 140, 145)      # #8c8c91
    dim = (65, 65, 70)          # #414146

    fonts = get_fonts()
    num_bars = 14
    bar_w = 5
    bar_gap = 4
    eq_total_w = num_bars * (bar_w + bar_gap)
    eq_x = w - eq_total_w - 40
    eq_base_y = 80

    frames = []

    for frame_idx in range(num_frames):
        img = Image.new("RGB", (w, h), bg)
        draw = ImageDraw.Draw(img)

        # Outer Card
        draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=6, fill=card_bg, outline=border, width=1)

        # Left gold accent bar
        draw.rounded_rectangle([0, 0, 4, h], radius=2, fill=gold)

        # Album Art Box (90x90 at x=16, y=15)
        art_x, art_y, art_s = 16, 15, 90
        draw.rounded_rectangle([art_x, art_y, art_x + art_s, art_y + art_s], radius=8, fill=(22, 22, 25), outline=border, width=1)

        # Vinyl disc grooves inside album box
        cx, cy = art_x + art_s // 2, art_y + art_s // 2
        draw.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=(12, 12, 14), outline=dim, width=1)
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=(30, 30, 35), width=1)
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(28, 24, 18), outline=gold, width=1)
        
        # Center piece inside vinyl
        try:
            draw.text((cx - 12, cy - 26), "♞", font=fonts["symbola"], fill=gold)
        except Exception:
            draw.text((cx - 6, cy - 8), "M", font=fonts["title"], fill=gold)

        # Track Information
        tx = 126
        # Status row
        draw.ellipse([tx, 24, tx + 6, 30], fill=green)
        draw.text((tx + 12, 20), "NOW PLAYING  ·  FEATURED TRACK", font=fonts["meta"], fill=green)

        # Title
        draw.text((tx, 38), "Love Me Not", font=fonts["title"], fill=offwhite)

        # Artist & Album
        draw.text((tx, 64), "Ravyn Lenae  ·  Bird's Eye", font=fonts["artist"], fill=gold)

        # Scrub bar
        draw.text((tx, 86), "01:42", font=fonts["meta"], fill=gray)
        bar_start_x = tx + 38
        bar_end_x = bar_start_x + 180
        bar_y = 91
        draw.line([bar_start_x, bar_y, bar_end_x, bar_y], fill=dim, width=2)
        prog_x = bar_start_x + int(180 * 0.52)
        draw.line([bar_start_x, bar_y, prog_x, bar_y], fill=gold, width=2)
        draw.ellipse([prog_x - 3, bar_y - 3, prog_x + 3, bar_y + 3], fill=offwhite)
        draw.text((bar_end_x + 8, 86), "03:15", font=fonts["meta"], fill=gray)

        # Animated Equalizer Bars
        for b in range(num_bars):
            phase = (frame_idx / num_frames) * 2 * math.pi
            freq1 = math.sin(phase + b * 0.5)
            freq2 = math.cos(phase * 2 + b * 0.7)
            norm = (freq1 * 0.6 + freq2 * 0.4 + 1) / 2
            bar_height = int(6 + norm * 34)

            bx = eq_x + b * (bar_w + bar_gap)
            by1 = eq_base_y
            by0 = by1 - bar_height

            draw.rectangle([bx, by0, bx + bar_w, by1], fill=green)
            if bar_height > 12:
                draw.rectangle([bx, by0, bx + bar_w, by0 + 3], fill=gold)

        draw.text((eq_x, eq_base_y + 8), "STEREO VISUALIZER", font=fonts["meta"], fill=dim)
        frames.append(img)

    return frames

def build_music_card() -> Path:
    """Generate and save the music card animated GIF."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)

    frames = generate_frames()
    
    # Save to assets/music-player.gif
    frames[0].save(
        OUTPUT_GIF_PATH,
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0,
        optimize=True,
    )

    # Also sync to generated/music-player.gif
    frames[0].save(
        GENERATED_GIF_PATH,
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0,
        optimize=True,
    )

    print(f"✅ Generated music-player.gif ({OUTPUT_GIF_PATH.stat().st_size} bytes)")
    return OUTPUT_GIF_PATH

if __name__ == "__main__":
    build_music_card()
