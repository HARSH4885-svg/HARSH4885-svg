#!/usr/bin/env python3
"""
Weekly Chess Quote Rotator
HARSH4885-svg Profile README

Rotates through curated, original chess & engineering aphorisms
and renders a stylish chess-themed SVG card in generated/chess-quotes.svg.
"""

import sys
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parents[2]
QUOTE_JSON_PATH = BASE_DIR / "generated" / "quote.json"
OUTPUT_SVG_PATH = BASE_DIR / "generated" / "chess-quotes.svg"

# Curated original aphorisms (unambiguously original, no false attribution)
QUOTES = [
    "Every move is a decision. Every decision shapes the game.",
    "Code is like chess: one careless move can change everything.",
    "The opening defines you. The endgame reveals you.",
    "Think several moves ahead. Write code that lasts.",
    "A grandmaster plays the board. An engineer plays the system.",
]

def load_quote_state() -> dict:
    """Load the current quote state or initialize if missing."""
    if QUOTE_JSON_PATH.exists():
        try:
            with open(QUOTE_JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "index" in data and 0 <= data["index"] < len(QUOTES):
                    return data
        except Exception as e:
            print(f"Warning: Failed to read {QUOTE_JSON_PATH} ({e}), resetting.", file=sys.stderr)

    return {
        "index": 0,
        "quote": QUOTES[0],
        "updated": datetime.now(timezone.utc).isoformat()
    }

def rotate_quote(advance: bool = True) -> dict:
    """Advance quote index or keep current, updating JSON state."""
    state = load_quote_state()
    curr_idx = state.get("index", 0)

    if advance:
        next_idx = (curr_idx + 1) % len(QUOTES)
    else:
        next_idx = curr_idx

    new_state = {
        "index": next_idx,
        "quote": QUOTES[next_idx],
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

def render_svg(quote_text: str) -> str:
    """Generate dark-mode, chess-themed SVG card for the quote."""
    escaped_quote = escape_xml(quote_text)
    
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
     width="800" height="110"
     viewBox="0 0 800 110"
     role="img"
     aria-label="Chess Quote: {escaped_quote}">

  <defs>
    <linearGradient id="quoteGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#c9a84c" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#c9a84c" stop-opacity="0.1"/>
    </linearGradient>
    <style>
      .quote-title {{
        font-family: 'Courier New', Courier, monospace;
        font-size: 10px;
        fill: #c9a84c;
        letter-spacing: 2px;
        font-weight: bold;
      }}
      .quote-text {{
        font-family: 'Courier New', Courier, monospace;
        font-size: 14px;
        fill: #e8e8e8;
        font-weight: 500;
      }}
      .quote-attr {{
        font-family: 'Courier New', Courier, monospace;
        font-size: 11px;
        fill: #888888;
        font-style: italic;
      }}
      .quote-mark {{
        font-family: Georgia, 'Times New Roman', serif;
        font-size: 64px;
        fill: #c9a84c;
        fill-opacity: 0.18;
      }}
      .piece-glyph {{
        font-size: 20px;
        fill: #c9a84c;
        fill-opacity: 0.7;
      }}
    </style>
  </defs>

  <!-- Background card -->
  <rect width="800" height="110" rx="6" ry="6" fill="#0a0a0a"/>

  <!-- Subtle chessboard checkerboard accent on the right -->
  <g opacity="0.08">
    <rect x="730" y="10" width="15" height="15" fill="#c9a84c"/>
    <rect x="745" y="25" width="15" height="15" fill="#c9a84c"/>
    <rect x="760" y="10" width="15" height="15" fill="#c9a84c"/>
    <rect x="775" y="25" width="15" height="15" fill="#c9a84c"/>
    <rect x="730" y="40" width="15" height="15" fill="#c9a84c"/>
    <rect x="745" y="55" width="15" height="15" fill="#c9a84c"/>
    <rect x="760" y="40" width="15" height="15" fill="#c9a84c"/>
    <rect x="775" y="55" width="15" height="15" fill="#c9a84c"/>
  </g>

  <!-- Outer border -->
  <rect x="1" y="1" width="798" height="108"
        rx="6" ry="6"
        fill="none"
        stroke="#c9a84c" stroke-opacity="0.35" stroke-width="1"/>

  <!-- Left gold accent bar -->
  <rect x="0" y="0" width="4" height="110" rx="2" fill="url(#quoteGrad)"/>

  <!-- Decorative large quote mark -->
  <text x="18" y="58" class="quote-mark" aria-hidden="true">&#x201C;</text>

  <!-- Header line -->
  <text x="46" y="28" class="quote-title">&#x2658; GRANDMASTER&#x27;S NOTE &#x00B7; APHORISM</text>

  <!-- Quote content -->
  <text x="46" y="58" class="quote-text">&#x201C;{escaped_quote}&#x201D;</text>

  <!-- Attribution -->
  <text x="46" y="86" class="quote-attr">&#x2014; original aphorism &#x00B7; HARSH4885-svg</text>

  <!-- Chess motif glyph right -->
  <text x="750" y="62" class="piece-glyph" text-anchor="middle">&#x265A;</text>

</svg>"""
    return svg

def write_if_changed(path: Path, content: str) -> bool:
    """Write content to path only if content has changed."""
    encoded = content.encode("utf-8")
    new_hash = hashlib.md5(encoded).hexdigest()

    if path.exists():
        old_hash = hashlib.md5(path.read_bytes()).hexdigest()
        if old_hash == new_hash:
            print(f"Skipping {path.name}: content unchanged.")
            return False

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(encoded)
    print(f"Updated: {path}")
    return True

def main():
    advance = "--generate-only" not in sys.argv
    state = rotate_quote(advance=advance)
    svg_content = render_svg(state["quote"])
    write_if_changed(OUTPUT_SVG_PATH, svg_content)
    print(f"Active quote [{state['index']}]: {state['quote']}")

if __name__ == "__main__":
    main()
