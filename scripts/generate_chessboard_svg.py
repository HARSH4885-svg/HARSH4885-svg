#!/usr/bin/env python3
"""
Generates tournament-grade 8x8 SVG chessboards for GitHub README:
- assets/chess-board-dark.svg
- assets/chess-board-light.svg
- assets/chess-board.svg

Game: Stepan Levitsky vs. Frank Marshall (Breslau, 1912 — French Defence)
Position: Immediately after 23... Qg3!! (White to move)
FEN: 5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1 w - - 2 24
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
            start = content.find("<svg")
            start = content.find(">", start) + 1
            end = content.rfind("</svg>")
            return content[start:end].strip()
    return ""

def generate_board_svg(theme="dark"):
    # Load piece inner SVG paths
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
        eval_pill = "#E3B341"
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
        eval_pill = "#8A6D2F"
        eval_text = "#FFFFFF"

    # Board layout: 8x8 squares, 44x44px each -> 352x352px board
    sq_size = 44
    b_x = 44
    b_y = 44

    # Position: Stepan Levitsky vs. Frank Marshall (Breslau 1912)
    # FEN: 5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1 w - - 2 24
    board_setup = {
        # rank 8 (row 0)
        (0, 5): ("r_black", p_br), # f8
        (0, 6): ("k_black", p_bk), # g8
        # rank 7 (row 1)
        (1, 0): ("p_black", p_bp), # a7
        (1, 1): ("p_black", p_bp), # b7
        (1, 6): ("p_black", p_bp), # g7
        (1, 7): ("p_black", p_bp), # h7
        # rank 6 (row 2)
        (2, 4): ("p_black", p_bp), # e6
        # rank 5 (row 3)
        (3, 2): ("r_white", p_wr), # c5
        (3, 6): ("q_white", p_wq), # g5
        # rank 4 (row 4)
        (4, 3): ("n_black", p_bn), # d4
        # rank 3 (row 5)
        (5, 6): ("q_black", p_bq), # g3 (Marshall's legendary queen offer!)
        (5, 7): ("r_black", p_br), # h3
        # rank 2 (row 6)
        (6, 0): ("p_white", p_wp), # a2
        (6, 2): ("p_white", p_wp), # c2
        (6, 5): ("p_white", p_wp), # f2
        (6, 6): ("p_white", p_wp), # g2
        (6, 7): ("p_white", p_wp), # h2
        # rank 1 (row 7)
        (7, 5): ("r_white", p_wr), # f1
        (7, 6): ("k_white", p_wk), # g1
    }

    # Tactical highlight squares:
    # c3 (where queen came from) and g3 (focal queen offer)
    highlight_squares = {
        (5, 2): "from", # c3
        (5, 6): "to",   # g3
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
                squares_svg.append(f'<rect x="{x}" y="{y}" width="{sq_size}" height="{sq_size}" fill="{fill_col}"/>')
                squares_svg.append(f'<rect x="{x}" y="{y}" width="{sq_size}" height="{sq_size}" fill="{hi_col}" opacity="0.45"/>')
                if hi_type == "to":
                    # Prominent dashed tactical aura for Marshall's Queen on g3
                    squares_svg.append(f'<rect x="{x+1}" y="{y+1}" width="{sq_size-2}" height="{sq_size-2}" fill="none" stroke="{text_gold}" stroke-width="2.2" stroke-dasharray="4,3"/>')
                else:
                    squares_svg.append(f'<rect x="{x+1}" y="{y+1}" width="{sq_size-2}" height="{sq_size-2}" fill="none" stroke="{text_gold}" stroke-width="1.2" stroke-dasharray="3,3" opacity="0.7"/>')
            else:
                squares_svg.append(f'<rect x="{x}" y="{y}" width="{sq_size}" height="{sq_size}" fill="{fill_col}"/>')

            # Render piece if present
            if (r, f) in board_setup:
                _, piece_inner = board_setup[(r, f)]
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

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="440" viewBox="0 0 840 440" role="img" aria-label="Beyond the Code - Levitsky vs Marshall 1912">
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
       RIGHT: TACTICAL ANALYSIS & GAME PANEL (380px wide)
  ════════════════════════════════════════════════════════════════ -->
  <g transform="translate(434, 28)">
    <!-- Analysis Card -->
    <rect width="380" height="384" rx="8" fill="{panel_bg}" stroke="{panel_border}" stroke-width="1"/>

    <!-- Header & Category Pill -->
    <rect x="20" y="18" width="160" height="22" rx="11" fill="{text_gold}" opacity="0.14"/>
    <text x="100" y="32.5" fill="{text_gold}" class="mono" font-size="9" font-weight="700" text-anchor="middle">IMMORTAL BRILLIANCY</text>
    <text x="360" y="32" fill="{text_muted}" class="mono" font-size="8.5" text-anchor="end">BRESLAU · 1912</text>

    <!-- Game Title -->
    <text x="20" y="66" fill="{text_primary}" class="serif" font-size="18.5" font-weight="700">Levitsky vs. Frank Marshall</text>
    <text x="20" y="84" fill="{text_muted}" class="sans" font-size="11">French Defence · Marshall's Legendary 23...Qg3!!</text>

    <!-- Status Box -->
    <g transform="translate(20, 100)">
      <rect width="340" height="36" rx="6" fill="{bg_card}" stroke="{panel_border}" stroke-width="0.8"/>
      <!-- Result pill -->
      <rect x="8" y="7" width="48" height="22" rx="4" fill="{eval_pill}"/>
      <text x="32" y="21.5" fill="{eval_text}" class="mono" font-size="10.5" font-weight="800" text-anchor="middle">0–1</text>
      <!-- Move status -->
      <text x="66" y="19" fill="{text_primary}" class="mono" font-size="9.5" font-weight="700">AFTER 23... Qg3!! · WHITE RESIGNS</text>
      <text x="66" y="30" fill="{text_muted}" class="mono" font-size="8.5">Queen offer capturable 3 ways — all lose</text>
    </g>

    <!-- Tactical Refutation Variations -->
    <g transform="translate(20, 150)">
      <text x="0" y="0" fill="{text_gold}" class="mono" font-size="9" font-weight="700" letter-spacing="0.8">THREE QUEEN CAPTURES — ALL REFUTED</text>

      <!-- Var 1: 24. hxg3 -->
      <rect x="0" y="10" width="340" height="30" rx="4" fill="{bg_card}" opacity="0.6"/>
      <text x="10" y="29" fill="{text_gold}" class="mono" font-size="10" font-weight="700">24. hxg3</text>
      <text x="74" y="29" fill="#2EA043" class="mono" font-size="10" font-weight="800">Ne2#</text>
      <text x="122" y="29" fill="{text_muted}" class="sans" font-size="9.5">Checkmate via open h-file rook</text>

      <!-- Var 2: 24. fxg3 -->
      <rect x="0" y="46" width="340" height="30" rx="4" fill="{bg_card}" opacity="0.6"/>
      <text x="10" y="65" fill="{text_gold}" class="mono" font-size="10" font-weight="700">24. fxg3</text>
      <text x="74" y="65" fill="{text_primary}" class="mono" font-size="10">Ne2+ 25.Kh1</text>
      <text x="175" y="65" fill="#2EA043" class="mono" font-size="10" font-weight="800">Rxf1#</text>
      <text x="228" y="65" fill="{text_muted}" class="sans" font-size="9.5">f-file mate</text>

      <!-- Var 3: 24. Qxg3 -->
      <rect x="0" y="82" width="340" height="30" rx="4" fill="{bg_card}" opacity="0.6"/>
      <text x="10" y="101" fill="{text_gold}" class="mono" font-size="10" font-weight="700">24. Qxg3</text>
      <text x="74" y="101" fill="{text_primary}" class="mono" font-size="10">Ne2+ 25.Kh1</text>
      <text x="175" y="101" fill="{text_primary}" class="mono" font-size="10" font-weight="700">Nxg3+</text>
      <text x="236" y="101" fill="{text_muted}" class="sans" font-size="9.5">Wins Queen</text>

      <!-- Quiet tries: Threatens 24... Qxh2# -->
      <rect x="0" y="118" width="340" height="26" rx="4" fill="{text_gold}" opacity="0.08" stroke="{text_gold}" stroke-width="0.6"/>
      <text x="10" y="135" fill="{text_gold}" class="mono" font-size="9.5" font-weight="600">Quiet tries?</text>
      <text x="82" y="135" fill="{text_primary}" class="sans" font-size="9.5">Black threatens 24... Qxh2# or 24... Ne2+ 25.Kh1 Rxh2#</text>
    </g>

    <!-- Historical Lore & Parallel Callout -->
    <g transform="translate(20, 322)">
      <line x1="0" y1="0" x2="340" y2="0" stroke="{panel_border}" stroke-width="0.8"/>
      <text x="0" y="17" fill="{text_muted}" class="sans" font-size="9.5" font-style="italic">
        <tspan x="0" dy="0">"Traditionally celebrated as 'The Gold Coins Game' (spectators reportedly</tspan>
        <tspan x="0" dy="14">showered the board with gold coins, though accounts differ). Pure deflection."</tspan>
      </text>
      <text x="0" y="47" fill="{text_gold}" class="sans" font-size="9.5" font-weight="600">
        In architecture: placing key state where it cannot be intercepted.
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
    with open(ASSETS_DIR / "chess-board.svg", "w", encoding="utf-8") as f:
        f.write(dark_svg)

    print("Generated Levitsky vs. Marshall chess-board-dark.svg and chess-board-light.svg successfully")
