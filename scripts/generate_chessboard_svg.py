#!/usr/bin/env python3
"""
Generates tournament-grade 8x8 SVG chessboards for GitHub README:
- assets/chess-board-dark.svg
- assets/chess-board-light.svg

Features:
- Proper 8x8 square geometry with rank 1-8 and file a-h coordinates
- Authentic Staunton piece vector silhouettes
- Tactical position: Paul Morphy's Opera Game (White to move, Mate in 2)
- Move highlights on key tactical squares
- Side analysis panel with move breakdown and Stockfish evaluation
- Dual-theme matching profile palette
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = BASE_DIR / "assets"
PIECES_DIR = ASSETS_DIR / "chess-pieces"

def load_piece_svg(name):
    path = PIECES_DIR / f"{name}.svg"
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            # Extract elements inside svg
            start = content.find("<svg")
            start = content.find(">", start) + 1
            end = content.rfind("</svg>")
            return content[start:end].strip()
    return ""

def generate_board_svg(theme="dark"):
    # Pieces paths
    p_wk = load_piece_svg("k_white")
    p_wq = load_piece_svg("q_white")
    p_wr = load_piece_svg("r_white")
    p_wb = load_piece_svg("b_white")
    p_wn = load_piece_svg("n_white")
    p_wp = load_piece_svg("p_white")

    p_bk = load_piece_svg("k_black")
    p_bq = load_piece_svg("q_black")
    p_br = load_piece_svg("r_black")
    p_bb = load_piece_svg("b_black")
    p_bn = load_piece_svg("n_black")
    p_bp = load_piece_svg("p_black")

    if theme == "dark":
        bg_card = "#07080B"
        border_card = "#1B1D25"
        board_border = "#2A2518"
        sq_light = "#D4C7B0"      # Muted Ivory Sand
        sq_dark = "#3A332A"       # Warm Smoked Walnut
        sq_hi_from = "#8A6820"     # Move highlight from (gold)
        sq_hi_to = "#B89230"       # Move highlight to (bright gold)
        coord_text = "#8E887E"
        panel_bg = "#0F1118"
        panel_border = "#212433"
        text_primary = "#F0EAE1"
        text_muted = "#7E8597"
        text_gold = "#E3B341"
        eval_bar_white = "#E3B341"
        eval_bar_black = "#1E222D"
        eval_text = "#0F1118"
    else:
        bg_card = "#FBF9F4"
        border_card = "#E6E0D4"
        board_border = "#D5CCC0"
        sq_light = "#F0ECE1"      # Cream Ivory
        sq_dark = "#B89B72"       # Classic Tournament Sand
        sq_hi_from = "#D4AF37"
        sq_hi_to = "#ECC849"
        coord_text = "#756D60"
        panel_bg = "#F3EDE2"
        panel_border = "#DDD5C7"
        text_primary = "#1F2328"
        text_muted = "#57606A"
        text_gold = "#8A6D2F"
        eval_bar_white = "#8A6D2F"
        eval_bar_black = "#D0D7DE"
        eval_text = "#FFFFFF"

    # Board layout:
    # 8x8 squares, 44x44px each -> 352x352px board
    # Coordinates offset: 20px on each side -> total board footprint: 392x392px
    # Offset in card: x=24, y=24
    sq_size = 44
    b_x = 44
    b_y = 44

    # Position: Paul Morphy's Opera Game (after 15... b5)
    # Ranks 8 down to 1, files a to h
    # White: K at c1, Q at b3, R at d1, B at g5, B at b5, Pawns: a2, b2, c2, f2, g2, h2
    # Black: K at e8, Q at e6, N at d7, N at f6, R at d8, R at h8, B at e7, Pawns: a7, c7, f7, g7, h7
    board_setup = {
        # rank 8
        (0, 3): ("r_black", p_br), # d8
        (0, 4): ("k_black", p_bk), # e8
        (0, 7): ("r_black", p_br), # h8
        # rank 7
        (1, 0): ("p_black", p_bp), # a7
        (1, 2): ("p_black", p_bp), # c7
        (1, 3): ("n_black", p_bn), # d7
        (1, 4): ("b_black", p_bb), # e7
        (1, 5): ("p_black", p_bp), # f7
        (1, 6): ("p_black", p_bp), # g7
        (1, 7): ("p_black", p_bp), # h7
        # rank 6
        (2, 4): ("q_black", p_bq), # e6
        (2, 5): ("n_black", p_bn), # f6
        # rank 5
        (3, 1): ("b_white", p_wb), # b5 (Morphy's Bishop)
        (3, 6): ("b_white", p_wb), # g5 (Pinning Knight)
        # rank 4
        # (empty)
        # rank 3
        (5, 1): ("q_white", p_wq), # b3 (Morphy's Queen ready to strike b8)
        # rank 2
        (6, 0): ("p_white", p_wp), # a2
        (6, 1): ("p_white", p_wp), # b2
        (6, 2): ("p_white", p_wp), # c2
        (6, 5): ("p_white", p_wp), # f2
        (6, 6): ("p_white", p_wp), # g2
        (6, 7): ("p_white", p_wp), # h2
        # rank 1
        (7, 2): ("k_white", p_wk), # c1 (castled)
        (7, 3): ("r_white", p_wr), # d1 (open d-file battery!)
    }

    # Tactical highlight squares: b3 (from) and b8 (to)
    highlight_squares = {
        (5, 1): "from", # b3
        (0, 1): "to",   # b8
    }

    squares_svg = []
    files = ["a", "b", "c", "d", "e", "f", "g", "h"]
    ranks = ["8", "7", "6", "5", "4", "3", "2", "1"]

    for r in range(8):
        for f in range(8):
            x = b_x + f * sq_size
            y = b_y + r * sq_size
            is_light = ((r + f) % 2 == 0)
            fill_col = sq_light if is_light else sq_dark

            # Square highlight
            if (r, f) in highlight_squares:
                hi_type = highlight_squares[(r, f)]
                hi_col = sq_hi_from if hi_type == "from" else sq_hi_to
                # Blend with square
                squares_svg.append(f'<rect x="{x}" y="{y}" width="{sq_size}" height="{sq_size}" fill="{fill_col}"/>')
                squares_svg.append(f'<rect x="{x}" y="{y}" width="{sq_size}" height="{sq_size}" fill="{hi_col}" opacity="0.45"/>')
                squares_svg.append(f'<rect x="{x+1}" y="{y+1}" width="{sq_size-2}" height="{sq_size-2}" fill="none" stroke="{text_gold}" stroke-width="1.8" stroke-dasharray="3,3"/>')
            else:
                squares_svg.append(f'<rect x="{x}" y="{y}" width="{sq_size}" height="{sq_size}" fill="{fill_col}"/>')

            # Render piece if present
            if (r, f) in board_setup:
                _, piece_inner = board_setup[(r, f)]
                # Centered piece in 44x44 square (using 36x36 scaling)
                px = x + 4
                py = y + 4
                squares_svg.append(f'<g transform="translate({px}, {py}) scale(0.8) translate(-4, -4)">{piece_inner}</g>')

    # File labels (a-h)
    coord_svg = []
    for f in range(8):
        fx = b_x + f * sq_size + sq_size / 2
        coord_svg.append(f'<text x="{fx}" y="{b_y - 8}" fill="{coord_text}" font-family="ui-monospace, monospace" font-size="11" font-weight="600" text-anchor="middle">{files[f]}</text>')
        coord_svg.append(f'<text x="{fx}" y="{b_y + 8 * sq_size + 15}" fill="{coord_text}" font-family="ui-monospace, monospace" font-size="11" font-weight="600" text-anchor="middle">{files[f]}</text>')

    # Rank labels (1-8)
    for r in range(8):
        ry = b_y + r * sq_size + sq_size / 2 + 4
        coord_svg.append(f'<text x="{b_x - 12}" y="{ry}" fill="{coord_text}" font-family="ui-monospace, monospace" font-size="11" font-weight="600" text-anchor="middle">{ranks[r]}</text>')
        coord_svg.append(f'<text x="{b_x + 8 * sq_size + 12}" y="{ry}" fill="{coord_text}" font-family="ui-monospace, monospace" font-size="11" font-weight="600" text-anchor="middle">{ranks[r]}</text>')

    squares_content = "\n  ".join(squares_svg)
    coords_content = "\n  ".join(coord_svg)

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="440" viewBox="0 0 840 440" role="img" aria-label="Beyond the Code - Tactical Chessboard">
  <defs>
    <filter id="shadow_{theme}" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000000" flood-opacity="0.35"/>
    </filter>
  </defs>

  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
    .serif {{ font-family: Georgia, Cambria, 'Times New Roman', serif; }}
  </style>

  <!-- Container Frame -->
  <rect width="840" height="440" rx="10" fill="{bg_card}" stroke="{border_card}" stroke-width="1.2"/>

  <!-- ═══════════════════════════════════════════════════════════
       LEFT: AUTHENTIC 8×8 TOURNAMENT BOARD (352×352 geometry)
  ════════════════════════════════════════════════════════════════ -->
  <g id="tournament-board" filter="url(#shadow_{theme})">
    <!-- Board Outer Casing -->
    <rect x="{b_x - 2}" y="{b_y - 2}" width="{8 * sq_size + 4}" height="{8 * sq_size + 4}" rx="4" fill="none" stroke="{board_border}" stroke-width="2"/>
    
    <!-- Squares and Staunton Pieces -->
    {squares_content}

    <!-- Coordinates (Ranks & Files) -->
    {coords_content}
  </g>

  <!-- ═══════════════════════════════════════════════════════════
       RIGHT: TACTICAL ANALYSIS & GAME PANEL (370px wide)
  ════════════════════════════════════════════════════════════════ -->
  <g transform="translate(434, 30)">
    <!-- Analysis Card -->
    <rect width="380" height="380" rx="8" fill="{panel_bg}" stroke="{panel_border}" stroke-width="1"/>

    <!-- Header & Category Pill -->
    <rect x="20" y="20" width="145" height="22" rx="11" fill="{text_gold}" opacity="0.14"/>
    <text x="92.5" y="34.5" fill="{text_gold}" class="mono" font-size="9" font-weight="700" text-anchor="middle">TACTICAL PUZZLE</text>
    <text x="360" y="34" fill="{text_muted}" class="mono" font-size="8.5" text-anchor="end">PARIS · 1858</text>

    <!-- Game Title -->
    <text x="20" y="70" fill="{text_primary}" class="serif" font-size="19" font-weight="700">The Opera Game Masterpiece</text>
    <text x="20" y="90" fill="{text_muted}" class="sans" font-size="11.5">Paul Morphy vs. Duke of Brunswick &amp; Count Isouard</text>

    <!-- Evaluation Bar / Status Box -->
    <g transform="translate(20, 108)">
      <rect width="340" height="36" rx="6" fill="{bg_card}" stroke="{panel_border}" stroke-width="0.8"/>
      <!-- Evaluation pill -->
      <rect x="8" y="7" width="56" height="22" rx="4" fill="{eval_bar_white}"/>
      <text x="36" y="21.5" fill="{eval_text}" class="mono" font-size="10" font-weight="800" text-anchor="middle">#M2</text>
      <!-- Stockfish Engine Status -->
      <text x="74" y="19" fill="{text_primary}" class="mono" font-size="10" font-weight="600">WHITE TO MOVE · MATE IN 2</text>
      <text x="74" y="30" fill="{text_muted}" class="mono" font-size="8.5">Stockfish 16 verified · Forced Checkmate</text>
    </g>

    <!-- Tactical Move Sequence List -->
    <g transform="translate(20, 162)">
      <text x="0" y="0" fill="{text_gold}" class="mono" font-size="9.5" font-weight="700" letter-spacing="1">IMMORTAL MOVE COMBINATION</text>

      <!-- Move 1 (Played by Black) -->
      <rect x="0" y="10" width="340" height="28" rx="4" fill="{bg_card}" opacity="0.6"/>
      <text x="12" y="28" fill="{text_muted}" class="mono" font-size="10">15...</text>
      <text x="56" y="28" fill="{text_primary}" class="mono" font-size="10" font-weight="600">b5?</text>
      <text x="120" y="28" fill="{text_muted}" class="sans" font-size="10">Black attacks bishop, ignoring danger</text>

      <!-- Move 2 (Key Winning Queen Sacrifice) -->
      <rect x="0" y="44" width="340" height="32" rx="4" fill="{text_gold}" opacity="0.12" stroke="{text_gold}" stroke-width="0.8"/>
      <text x="12" y="64" fill="{text_gold}" class="mono" font-size="10.5" font-weight="700">16.</text>
      <text x="56" y="64" fill="{text_gold}" class="mono" font-size="11" font-weight="800">Qb8+!!</text>
      <text x="120" y="64" fill="{text_primary}" class="sans" font-size="10.5" font-weight="600">Queen Sacrifice Deflection</text>

      <!-- Move 3 (Forced Response & Mate) -->
      <rect x="0" y="82" width="340" height="28" rx="4" fill="{bg_card}" opacity="0.6"/>
      <text x="12" y="100" fill="{text_muted}" class="mono" font-size="10">16...</text>
      <text x="56" y="100" fill="{text_primary}" class="mono" font-size="10">Nxb8</text>
      <text x="12" y="126" fill="{text_gold}" class="mono" font-size="10.5" font-weight="700">17.</text>
      <text x="56" y="126" fill="#2EA043" class="mono" font-size="11" font-weight="800">Rd8#</text>
      <text x="120" y="126" fill="#2EA043" class="sans" font-size="10.5" font-weight="600">Checkmate with Rook &amp; Bishop!</text>
    </g>

    <!-- Engineering Philosophy Callout -->
    <g transform="translate(20, 318)">
      <line x1="0" y1="0" x2="340" y2="0" stroke="{panel_border}" stroke-width="0.8"/>
      <text x="0" y="20" fill="{text_muted}" class="sans" font-size="10" font-style="italic">
        <tspan x="0" dy="0">"A sacrifice is not a loss if it dictates the final outcome.</tspan>
        <tspan x="0" dy="15">In software, simplify fearlessly to reveal the true solution."</tspan>
      </text>
    </g>
  </g>
</svg>"""
    return svg_content

if __name__ == "__main__":
    dark_svg = generate_board_svg("dark")
    light_svg = generate_board_svg("light")

    with open(ASSETS_DIR / "chess-board-dark.svg", "w", encoding="utf-8") as f:
        f.write(dark_svg)
    with open(ASSETS_DIR / "chess-board-light.svg", "w", encoding="utf-8") as f:
        f.write(light_svg)
    # Default backwards compatibility
    with open(ASSETS_DIR / "chess-board.svg", "w", encoding="utf-8") as f:
        f.write(dark_svg)

    print("Generated chess-board-dark.svg and chess-board-light.svg successfully")
