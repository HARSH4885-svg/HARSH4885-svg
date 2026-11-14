#!/usr/bin/env python3
"""
Tactical Chess Quotes Rotator
HARSH4885-svg Profile README

Rotates through authentic, attributable quotes from legendary World Champions.
Renders theme-aware, restrained chess quote cards for GitHub Dark and Light themes.
"""

import sys
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parents[2]
QUOTE_JSON_PATH = BASE_DIR / "generated" / "quote.json"
OUTPUT_SVG_DARK = BASE_DIR / "generated" / "chess-quotes-dark.svg"
OUTPUT_SVG_LIGHT = BASE_DIR / "generated" / "chess-quotes-light.svg"
OUTPUT_SVG_DEFAULT = BASE_DIR / "generated" / "chess-quotes.svg"

# Authentic, historically verified quotes from notable chess figures
QUOTE_ENTRIES = [
    {
        "quote": "Tactics is knowing what to do when there is something to do; strategy is knowing what to do when there is nothing to do.",
        "author": "Garry Kasparov",
        "title": "13th World Chess Champion"
    },
    {
        "quote": "When you see a good move, look for a better one.",
        "author": "Emanuel Lasker",
        "title": "2nd World Chess Champion & Mathematician"
    },
    {
        "quote": "You may learn much more from a game you lose than from a game you win. You have to lose hundreds of games before becoming a good player.",
        "author": "José Raúl Capablanca",
        "title": "3rd World Chess Champion"
    },
    {
        "quote": "You must take your opponent into a deep dark forest where 2+2=5, and the path leading out is only wide enough for one.",
        "author": "Mikhail Tal",
        "title": "8th World Chess Champion"
    },
    {
        "quote": "To win against me, you must beat me three times: first in the opening, then in the middlegame, and finally in the endgame.",
        "author": "Alexander Alekhine",
        "title": "4th World Chess Champion"
    }
]

# For backwards compatibility with test_quote.py
QUOTES = [item["quote"] for item in QUOTE_ENTRIES]

def load_quote_state() -> dict:
    """Load the current quote state or initialize if missing."""
    if QUOTE_JSON_PATH.exists():
        try:
            with open(QUOTE_JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "index" in data and 0 <= data["index"] < len(QUOTE_ENTRIES):
                    return data
        except Exception as e:
            print(f"Warning: Failed to read {QUOTE_JSON_PATH} ({e}), resetting.", file=sys.stderr)

    return {
        "index": 0,
        "quote": QUOTE_ENTRIES[0]["quote"],
        "author": QUOTE_ENTRIES[0]["author"],
        "title": QUOTE_ENTRIES[0]["title"],
        "updated": datetime.now(timezone.utc).isoformat()
    }

def rotate_quote(advance: bool = True) -> dict:
    """Advance quote index or keep current, updating JSON state."""
    state = load_quote_state()
    curr_idx = state.get("index", 0)

    if advance:
        next_idx = (curr_idx + 1) % len(QUOTE_ENTRIES)
    else:
        next_idx = curr_idx

    entry = QUOTE_ENTRIES[next_idx]
    new_state = {
        "index": next_idx,
        "quote": entry["quote"],
        "author": entry["author"],
        "title": entry["title"],
        "updated": datetime.now(timezone.utc).isoformat()
    }

    QUOTE_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(QUOTE_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(new_state, f, indent=2)

    return new_state

def escape_xml(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
         .replace('"', "&quot;")
         .replace("'", "&apos;")
    )

def render_svg(quote_input, theme: str = "dark") -> str:
    """Generate theme-aware, restrained chess-themed SVG card for the quote."""
    if isinstance(quote_input, dict):
        quote_text = quote_input.get("quote", "")
        author = quote_input.get("author", "Grandmaster")
        author_title = quote_input.get("title", "Chess Tactical Wisdom")
    else:
        quote_text = str(quote_input)
        # Search author if known
        match = next((item for item in QUOTE_ENTRIES if item["quote"] == quote_text), None)
        if match:
            author = match["author"]
            author_title = match["title"]
        else:
            author = "Grandmaster"
            author_title = "Tactical Insight"

    escaped_quote = escape_xml(quote_text)
    escaped_author = escape_xml(author)
    escaped_title = escape_xml(author_title)

    if theme == "dark":
        bg_fill = "#0B0C0E"
        border_stroke = "#2A2518"
        accent_gold = "#C9A84C"
        text_primary = "#EDE8DC"
        text_muted = "#9E9A90"
        decor_opacity = "0.06"
        bar_grad_start = "rgba(201, 168, 76, 0.9)"
        bar_grad_end = "rgba(201, 168, 76, 0.1)"
    else:
        bg_fill = "#FCFAF7"
        border_stroke = "#DCD5C6"
        accent_gold = "#8A6D2F"
        text_primary = "#1F2328"
        text_muted = "#57606A"
        decor_opacity = "0.04"
        bar_grad_start = "rgba(138, 109, 47, 0.85)"
        bar_grad_end = "rgba(138, 109, 47, 0.1)"

    # Text wrapping for long quotes
    words = escaped_quote.split()
    line1_words = []
    line2_words = []
    
    current_len = 0
    for w in words:
        if current_len + len(w) < 85 and not line2_words:
            line1_words.append(w)
            current_len += len(w) + 1
        else:
            line2_words.append(w)
            
    line1 = " ".join(line1_words)
    line2 = " ".join(line2_words)

    if line2:
        text_svg = f"""<text x="46" y="52" class="quote-text">&#x201C;{line1}</text>
  <text x="46" y="70" class="quote-text">{line2}&#x201D;</text>
  <text x="46" y="93" class="quote-attr">&#x2014; {escaped_author} <tspan class="quote-title">&#x00B7; {escaped_title}</tspan></text>"""
    else:
        text_svg = f"""<text x="46" y="58" class="quote-text">&#x201C;{line1}&#x201D;</text>
  <text x="46" y="86" class="quote-attr">&#x2014; {escaped_author} <tspan class="quote-title">&#x00B7; {escaped_title}</tspan></text>"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
     width="800" height="110"
     viewBox="0 0 800 110"
     role="img"
     aria-label="Chess Quote: {escaped_quote} - {escaped_author}">

  <defs>
    <linearGradient id="quoteBar_{theme}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{bar_grad_start}"/>
      <stop offset="100%" stop-color="{bar_grad_end}"/>
    </linearGradient>
    <style>
      .quote-header {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 9px;
        fill: {accent_gold};
        letter-spacing: 2px;
        font-weight: 700;
      }}
      .quote-text {{
        font-family: Georgia, -apple-system, 'Times New Roman', serif;
        font-size: 13.5px;
        fill: {text_primary};
        font-style: italic;
        line-height: 1.4;
      }}
      .quote-attr {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 11px;
        fill: {accent_gold};
        font-weight: 600;
      }}
      .quote-title {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 10px;
        fill: {text_muted};
        font-weight: 400;
      }}
      .quote-mark {{
        font-family: Georgia, 'Times New Roman', serif;
        font-size: 64px;
        fill: {accent_gold};
        fill-opacity: 0.15;
      }}
      .piece-glyph {{
        font-size: 26px;
        fill: {accent_gold};
        fill-opacity: 0.25;
      }}
    </style>
  </defs>

  <!-- Background card -->
  <rect width="800" height="110" rx="8" ry="8" fill="{bg_fill}"/>

  <!-- Subtle chessboard checkerboard accent on the right -->
  <g opacity="{decor_opacity}">
    <rect x="710" y="15" width="18" height="18" fill="{accent_gold}"/>
    <rect x="728" y="33" width="18" height="18" fill="{accent_gold}"/>
    <rect x="746" y="15" width="18" height="18" fill="{accent_gold}"/>
    <rect x="764" y="33" width="18" height="18" fill="{accent_gold}"/>
    <rect x="710" y="51" width="18" height="18" fill="{accent_gold}"/>
    <rect x="728" y="69" width="18" height="18" fill="{accent_gold}"/>
    <rect x="746" y="51" width="18" height="18" fill="{accent_gold}"/>
    <rect x="764" y="69" width="18" height="18" fill="{accent_gold}"/>
  </g>

  <!-- Outer border -->
  <rect x="0.5" y="0.5" width="799" height="109"
        rx="7.5" ry="7.5"
        fill="none"
        stroke="{border_stroke}" stroke-width="1"/>

  <!-- Left gold accent bar -->
  <rect x="0" y="0" width="3.5" height="110" rx="1.75" fill="url(#quoteBar_{theme})"/>

  <!-- Decorative large quote mark -->
  <text x="18" y="54" class="quote-mark" aria-hidden="true">&#x201C;</text>

  <!-- Header line -->
  <text x="46" y="26" class="quote-header">&#x2658; GRANDMASTER&#x27;S NOTE &#x00B7; TACTICAL WISDOM</text>

  <!-- Dynamic Quote Content -->
  {text_svg}

  <!-- Staunton Knight Silhouette watermark on right -->
  <text x="742" y="68" class="piece-glyph" text-anchor="middle">&#x265E;</text>

</svg>"""
    return svg

def write_if_changed(path: Path, content: str) -> bool:
    """Write content to path only if content has changed."""
    encoded = content.encode("utf-8")
    new_hash = hashlib.md5(encoded).hexdigest()

    if path.exists():
        old_hash = hashlib.md5(path.read_bytes()).hexdigest()
        if old_hash == new_hash:
            return False

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(encoded)
    print(f"Updated: {path}")
    return True

def main():
    advance = "--generate-only" not in sys.argv
    state = rotate_quote(advance=advance)
    
    dark_svg = render_svg(state, theme="dark")
    light_svg = render_svg(state, theme="light")
    
    write_if_changed(OUTPUT_SVG_DARK, dark_svg)
    write_if_changed(OUTPUT_SVG_LIGHT, light_svg)
    write_if_changed(OUTPUT_SVG_DEFAULT, dark_svg)
    
    # Also copy to assets/ for convenience
    assets_dir = BASE_DIR / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    write_if_changed(assets_dir / "chess-quotes-dark.svg", dark_svg)
    write_if_changed(assets_dir / "chess-quotes-light.svg", light_svg)
    
    print(f"Active quote [{state['index']}]: \"{state['quote']}\" — {state['author']}")

if __name__ == "__main__":
    main()
