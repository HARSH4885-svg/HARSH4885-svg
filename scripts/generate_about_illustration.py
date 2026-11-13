#!/usr/bin/env python3
"""
Generates high-fidelity, art-directed editorial vector illustrations for About Me section:
- assets/about-illustration-dark.svg
- assets/about-illustration-light.svg

Art Direction: "The Master's Console: Strategy × Execution"
- Sculpted noble Staunton Knight (Cburnett authentic silhouette, lathe-turned rings, noble almond eye)
- High-contrast, clean developer strategy terminal with perfectly spaced 10.5px monospace code
- Stepped perspective tactical board squares (d4, e4, d5, e5) with outpost trajectory
- Clean, architectural metadata foundation bar spanning the base
"""

import os

def build_svg(theme='dark'):
    if theme == 'dark':
        bg_card = 'url(#bgDark)'
        border_card = '#262830'
        inner_stroke = '#EDE8DC'
        inner_op = '0.04'
        grid_stroke = '#EDE8DC'
        grid_op = '0.08'
        
        # Terminal colors
        term_bg = 'url(#codeBgDark)'
        term_border = '#2A2C35'
        term_header = '#181A20'
        term_header_line = '#252730'
        tab_text = '#EDE8DC'
        pill_bg = '#121316'
        pill_border = '#3A3322'
        pill_text = '#D4AF37'
        line_num = '#4E525E'
        code_comment = '#7E8594'
        code_kw = '#79C0FF'
        code_text = '#EDE8DC'
        code_var = '#FFA657'
        code_type = '#7EE787'
        code_str = '#A5D6FF'
        code_ret = '#FF7B72'
        code_accent = '#D4AF37'
        code_success = '#3FB950'
        term_footer_bg = '#131418'
        term_footer_border = '#22242B'
        term_footer_sub = '#8B949E'
        term_footer_hi = '#B49A62'
        
        # Board colors
        sq_light = '#2B2822'
        sq_dark = '#18181B'
        sq_outpost = '#3A3220'
        sq_stroke = '#3A3832'
        sq_outpost_stroke = '#D4AF37'
        sq_skirt1 = '#131315'
        sq_skirt2 = '#1A1815'
        sq_skirt_stroke = '#282725'
        coord_muted = '#756F62'
        coord_hi = '#D4AF37'
        traj_stroke = '#D4AF37'
        traj_bg = '#16171B'
        traj_border = '#AA8828'
        traj_text = '#FAF6EE'
        shadow_board = '#000000'
        shadow_board_op = '0.6'

        # Knight colors (Warm tournament ivory)
        shadow_knight = '#000000'
        shadow_knight_op = '0.75'
        ped_felt = '#8A7B65'
        ped_ring1 = '#D8CCB5'
        ped_ring2 = '#FAF6EE'
        ped_stroke = '#1A1713'
        knight_body = '#FAF6EE'
        knight_shadow_facet = '#DDD1BA'
        knight_stroke = '#1A1713'
        knight_eye = '#1A1713'
        knight_brow = '#1A1713'
        gold_collar = '#D4AF37'
        
        # Bottom bar
        bar_bg = '#141519'
        bar_border = '#262832'
        bar_text_main = '#EDE8DC'
        bar_text_hi = '#D4AF37'
        bar_text_sub = '#8B949E'
        dot_color = '#D4AF37'
    else:
        # Light theme (warm ivory canvas, tournament sand board, deep ebony knight)
        bg_card = 'url(#bgLight)'
        border_card = '#DCD3C4'
        inner_stroke = '#665544'
        inner_op = '0.06'
        grid_stroke = '#8C8270'
        grid_op = '0.2'
        
        # Terminal colors
        term_bg = 'url(#codeBgLight)'
        term_border = '#D6CCBC'
        term_header = '#F2ECE2'
        term_header_line = '#DDD3C4'
        tab_text = '#22252A'
        pill_bg = '#FFFFFF'
        pill_border = '#9E7D3B'
        pill_text = '#7A5E26'
        line_num = '#9A9284'
        code_comment = '#756D60'
        code_kw = '#0550AE'
        code_text = '#1F2328'
        code_var = '#953800'
        code_type = '#116329'
        code_str = '#0A3069'
        code_ret = '#CF222E'
        code_accent = '#7A5E26'
        code_success = '#1A7F37'
        term_footer_bg = '#F6F1E9'
        term_footer_border = '#E4DCD0'
        term_footer_sub = '#6B6254'
        term_footer_hi = '#7A5E26'
        
        # Board colors
        sq_light = '#EDE6D8'
        sq_dark = '#C2B7A3'
        sq_outpost = '#E8DBBE'
        sq_stroke = '#8C8270'
        sq_outpost_stroke = '#9E7D3B'
        sq_skirt1 = '#B8AE9C'
        sq_skirt2 = '#C5BBA9'
        sq_skirt_stroke = '#8C8270'
        coord_muted = '#5A5243'
        coord_hi = '#7A5E26'
        traj_stroke = '#9E7D3B'
        traj_bg = '#FFFFFF'
        traj_border = '#9E7D3B'
        traj_text = '#22252A'
        shadow_board = '#443322'
        shadow_board_op = '0.15'

        # Knight colors (Deep tournament ebony)
        shadow_knight = '#3D3020'
        shadow_knight_op = '0.25'
        ped_felt = '#111317'
        ped_ring1 = '#262933'
        ped_ring2 = '#363A47'
        ped_stroke = '#0A0B0E'
        knight_body = '#242730'
        knight_shadow_facet = '#14161C'
        knight_stroke = '#0A0B0E'
        knight_eye = '#FAF6EE'
        knight_brow = '#FAF6EE'
        gold_collar = '#9E7D3B'
        
        # Bottom bar
        bar_bg = '#FFFFFF'
        bar_border = '#DCD3C4'
        bar_text_main = '#22252A'
        bar_text_hi = '#7A5E26'
        bar_text_sub = '#6B6254'
        dot_color = '#9E7D3B'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="310" viewBox="0 0 440 310" role="img" aria-label="Strategy and Execution: Developer Console and Staunton Knight">
  <defs>
    <!-- Background Card Gradients -->
    <linearGradient id="bgDark" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#111113"/>
      <stop offset="100%" stop-color="#09090B"/>
    </linearGradient>
    <linearGradient id="bgLight" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FCFAF7"/>
      <stop offset="100%" stop-color="#F4EFE6"/>
    </linearGradient>

    <!-- Code Card Gradients -->
    <linearGradient id="codeBgDark" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#16171B"/>
      <stop offset="100%" stop-color="#0F1012"/>
    </linearGradient>
    <linearGradient id="codeBgLight" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#FBF9F5"/>
    </linearGradient>

    <!-- Filters -->
    <filter id="cardShadow" x="-10%" y="-10%" width="120%" height="125%">
      <feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#000000" flood-opacity="0.45"/>
    </filter>
  </defs>

  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
  </style>

  <!-- 1. Canvas Boundary & Architectural Frame -->
  <rect x="1" y="1" width="438" height="308" rx="8" fill="{bg_card}" stroke="{border_card}" stroke-width="1.2"/>
  <rect x="6" y="6" width="428" height="298" rx="5" fill="none" stroke="{inner_stroke}" stroke-opacity="{inner_op}" stroke-width="1"/>

  <!-- Subtle Architectural Coordinate Axes -->
  <g opacity="{grid_op}" stroke="{grid_stroke}" stroke-width="0.75" stroke-dasharray="2,4">
    <line x1="22" y1="40" x2="22" y2="260"/>
    <line x1="226" y1="20" x2="226" y2="260"/>
    <line x1="418" y1="40" x2="418" y2="260"/>
    <line x1="20" y1="256" x2="420" y2="256"/>
  </g>

  <!-- 2. Developer Strategy Terminal Card (Left) -->
  <g transform="translate(20, 22)" filter="url(#cardShadow)">
    <rect width="224" height="196" rx="6" fill="{term_bg}" stroke="{term_border}" stroke-width="1.2"/>
    
    <!-- Titlebar -->
    <rect width="224" height="26" rx="6 6 0 0" fill="{term_header}"/>
    <rect y="25" width="224" height="1" fill="{term_header_line}"/>
    <circle cx="14" cy="13" r="3.2" fill="#ED6A5E"/>
    <circle cx="24" cy="13" r="3.2" fill="#F5BF4F"/>
    <circle cx="34" cy="13" r="3.2" fill="#62C554"/>
    <text x="48" y="17" fill="{tab_text}" class="mono" font-size="9" font-weight="600">search.cpp</text>
    
    <!-- Depth Pill -->
    <rect x="156" y="5" width="58" height="15" rx="3" fill="{pill_bg}" stroke="{pill_border}" stroke-width="0.8"/>
    <circle cx="163" cy="12.5" r="2" fill="{pill_text}"/>
    <text x="169" y="15.5" fill="{pill_text}" class="mono" font-size="7.5" font-weight="700">DEPTH 34</text>

    <!-- Code Lines Area -->
    <g class="mono" font-size="10.5" fill="{line_num}" text-anchor="end">
      <text x="20" y="50">1</text>
      <text x="20" y="72">2</text>
      <text x="20" y="94">3</text>
      <text x="20" y="116">4</text>
      <text x="20" y="138">5</text>
      <text x="20" y="160">6</text>
    </g>

    <g class="mono" font-size="10.5">
      <!-- Line 1: // tactical minimax search -->
      <text x="30" y="50" fill="{code_comment}" font-style="italic">// tactical minimax search</text>

      <!-- Line 2: auto move = search( -->
      <text x="30" y="72" fill="{code_kw}" font-weight="600">auto</text>
      <text x="62" y="72" fill="{code_text}">move = search(</text>

      <!-- Line 3: board, depth=34, α, β); -->
      <text x="44" y="94" fill="{code_var}">board</text>
      <text x="76" y="94" fill="{code_text}">, </text>
      <text x="86" y="94" fill="{code_type}" font-weight="600">depth=34</text>
      <text x="140" y="94" fill="{code_text}">, α, β);</text>

      <!-- Line 4: if (move.isOutpost("e5")) -->
      <text x="30" y="116" fill="{code_ret}" font-weight="600">if</text>
      <text x="46" y="116" fill="{code_text}"> (move.isOutpost(</text>
      <text x="144" y="116" fill="{code_str}">"e5"</text>
      <text x="168" y="116" fill="{code_text}">))</text>

      <!-- Line 5: return move.execute(); -->
      <text x="44" y="138" fill="{code_ret}" font-weight="600">return</text>
      <text x="88" y="138" fill="{code_text}">move.</text>
      <text x="122" y="138" fill="{code_accent}" font-weight="700">execute()</text>
      <text x="176" y="138" fill="{code_text}">;</text>

      <!-- Line 6: ✔ +1.28 [optimal move] -->
      <text x="30" y="160" fill="{code_success}" font-weight="600">✔ +1.28 [optimal move]</text>
    </g>

    <!-- Terminal Footer Status Bar -->
    <rect y="171" width="224" height="25" rx="0 0 6 6" fill="{term_footer_bg}"/>
    <line x1="0" y1="171" x2="224" y2="171" stroke="{term_footer_border}" stroke-width="1"/>
    <text x="10" y="187" fill="{term_footer_sub}" class="mono" font-size="8">Stockfish 16 Core</text>
    <text x="112" y="187" fill="{term_footer_hi}" class="mono" font-size="8" font-weight="700">e5 OUTPOST</text>
    <circle cx="212" cy="183" r="2.8" fill="{code_success}"/>
  </g>

  <!-- 3. Stepped Isometric Platform (Right: d4, e4, d5, e5) -->
  <g transform="translate(194, 142)">
    <!-- Base Shadow -->
    <ellipse cx="110" cy="96" rx="90" ry="22" fill="{shadow_board}" fill-opacity="{shadow_board_op}"/>

    <!-- d5 square (back-left) -->
    <polygon points="50,28 105,5 160,28 105,51" fill="{sq_dark}" stroke="{sq_stroke}" stroke-width="1"/>
    <!-- e5 square (back-right - Outpost!) -->
    <polygon points="105,51 160,28 215,51 160,74" fill="{sq_outpost}" stroke="{sq_outpost_stroke}" stroke-width="1.5"/>
    <!-- d4 square (front-left) -->
    <polygon points="-5,51 50,28 105,51 50,74" fill="{sq_light}" stroke="{sq_stroke}" stroke-width="1"/>
    <!-- e4 square (front-right) -->
    <polygon points="50,74 105,51 160,74 105,97" fill="{sq_dark}" stroke="{sq_stroke}" stroke-width="1"/>

    <!-- Platform Skirt (3D Edge) -->
    <polygon points="-5,51 50,74 50,82 -5,59" fill="{sq_skirt1}" stroke="{sq_skirt_stroke}" stroke-width="0.8"/>
    <polygon points="50,74 105,97 105,105 50,82" fill="{sq_skirt2}" stroke="{sq_skirt_stroke}" stroke-width="0.8"/>
    <polygon points="105,97 160,74 160,82 105,105" fill="{sq_skirt1}" stroke="{sq_skirt_stroke}" stroke-width="0.8"/>
    <polygon points="160,74 215,51 215,59 160,82" fill="{sq_skirt2}" stroke="{sq_skirt_stroke}" stroke-width="0.8"/>

    <!-- Inscribed Coordinates -->
    <text x="50" y="39" fill="{coord_muted}" class="mono" font-size="8" text-anchor="middle" font-weight="600">d5</text>
    <text x="160" y="39" fill="{coord_hi}" class="mono" font-size="8.5" text-anchor="middle" font-weight="700">e5</text>
    <text x="50" y="62" fill="{coord_muted}" class="mono" font-size="8" text-anchor="middle" font-weight="600">d4</text>
    <text x="105" y="85" fill="{coord_muted}" class="mono" font-size="8" text-anchor="middle" font-weight="600">e4</text>

    <!-- Outpost Trajectory Vector (Nf3 -> e5) -->
    <path d="M 35,92 Q 95,105 148,60" fill="none" stroke="{traj_stroke}" stroke-width="1.8" stroke-dasharray="3,3" stroke-linecap="round"/>
    <polygon points="150,58 141,59 146,67" fill="{traj_stroke}"/>
    <!-- Trajectory label pill -->
    <rect x="58" y="94" width="56" height="14" rx="3" fill="{traj_bg}" stroke="{traj_border}" stroke-width="0.8"/>
    <text x="86" y="104" fill="{traj_text}" class="mono" font-size="7.5" text-anchor="middle" font-weight="700">♞ Nf3-e5</text>
  </g>

  <!-- 4. Hero Staunton Knight (Sculpted on e5 Outpost) -->
  <g transform="translate(288, 38)">
    <!-- Pedestal Shadow -->
    <ellipse cx="68" cy="176" rx="44" ry="12" fill="{shadow_knight}" fill-opacity="{shadow_knight_op}"/>

    <!-- Lathe-Turned Stepped Pedestal Base -->
    <!-- Tier 1: Felt Bottom Rim -->
    <path d="M 26,168 C 26,162 110,162 110,168 C 110,175 26,175 26,168 Z" fill="{ped_felt}" stroke="{ped_stroke}" stroke-width="1.2"/>
    <!-- Tier 2: Lower Bead Ring -->
    <path d="M 32,162 C 32,157 104,157 104,162 C 104,168 32,168 32,162 Z" fill="{ped_ring1}" stroke="{ped_stroke}" stroke-width="1.2"/>
    <!-- Tier 3: Upper Collar Ring -->
    <path d="M 40,156 C 40,151 96,151 96,156 C 96,161 40,161 40,156 Z" fill="{ped_ring2}" stroke="{ped_stroke}" stroke-width="1.2"/>
    <!-- Gold Trim Line -->
    <line x1="40" y1="156" x2="96" y2="156" stroke="{gold_collar}" stroke-width="2"/>

    <!-- Noble Staunton Knight Head (Scale 3.8, sits flush on y=156) -->
    <g transform="translate(-6, 8) scale(3.8)">
      <!-- Full solid body path including proud chest & neck -->
      <path d="M 22,10 
               C 32.5,11 38.5,18 38,39 
               L 12,39 
               C 12,34 16,30 20,29 
               C 18.5,27 16,27 13.5,29 
               C 11.5,30.5 11,31 10,30 
               C 9,30 6,31 6,26 
               C 6,24 12,14 12,14 
               C 12,14 13.89,12.1 14,10.5 
               C 13.5,8.5 13.5,7.5 14.5,6.5 
               C 16.5,10 16.5,10 18.5,10 
               C 18.5,10 19.28,8 21,7 
               C 22,7 22,10 22,10 Z"
            fill="{knight_body}" stroke="{knight_stroke}" stroke-width="1.2" stroke-linejoin="round"/>

      <!-- Sculpted Shadow Facet (Dorsal crest & back neck) -->
      <path d="M 22,10 
               C 32.5,11 38.5,18 38,39 
               L 26,39 
               C 28,30 27,20 22,10 Z" 
            fill="{knight_shadow_facet}" stroke="none"/>

      <!-- Calm Noble Nostril & Mouth Notch -->
      <ellipse cx="7.5" cy="26.2" rx="0.6" ry="0.4" transform="rotate(-15 7.5 26.2)" fill="{knight_stroke}"/>
      <line x1="6" y1="27.8" x2="9" y2="27.8" stroke="{knight_stroke}" stroke-width="0.8" stroke-linecap="round"/>

      <!-- Calm Noble Staunton Eye -->
      <ellipse cx="10.2" cy="24.2" rx="1.1" ry="0.7" transform="rotate(-20 10.2 24.2)" fill="{knight_eye}"/>
      <!-- Brow line -->
      <path d="M 8.8,22.8 C 10.2,22.2 11.8,22.6 12.5,23.5" fill="none" stroke="{knight_brow}" stroke-width="0.6" stroke-linecap="round"/>

      <!-- Ear details -->
      <path d="M 14,7 C 14.5,8.5 15.5,9 16,10" fill="none" stroke="{knight_stroke}" stroke-width="0.6"/>
      <path d="M 20.5,7.5 C 20.8,8.8 21.5,9.2 21.8,10" fill="none" stroke="{knight_stroke}" stroke-width="0.6"/>

      <!-- Mane locks -->
      <path d="M 16.5,12 C 19,13 22,16 21,18" fill="none" stroke="{knight_stroke}" stroke-width="0.7" stroke-linecap="round"/>
      <path d="M 21,18 C 24,19 28,23 27,26" fill="none" stroke="{knight_stroke}" stroke-width="0.7" stroke-linecap="round"/>
      <path d="M 26,26 C 29,27 34,31 33,35" fill="none" stroke="{knight_stroke}" stroke-width="0.7" stroke-linecap="round"/>

      <!-- Outer contour crisp line -->
      <path d="M 22,10 C 32.5,11 38.5,18 38,39 L 12,39 C 12,34 16,30 20,29 C 18.5,27 16,27 13.5,29 C 11.5,30.5 11,31 10,30 C 9,30 6,31 6,26 C 6,24 12,14 12,14 C 12,14 13.89,12.1 14,10.5 C 13.5,8.5 13.5,7.5 14.5,6.5 C 16.5,10 16.5,10 18.5,10 C 18.5,10 19.28,8 21,7 C 22,7 22,10 22,10 Z"
            fill="none" stroke="{knight_stroke}" stroke-width="1.0" stroke-linejoin="round"/>
    </g>
  </g>

  <!-- 5. Sleek Architectural Bottom Strip -->
  <g transform="translate(20, 260)">
    <rect width="400" height="30" rx="5" fill="{bar_bg}" stroke="{bar_border}" stroke-width="1"/>
    <circle cx="14" cy="15" r="3.5" fill="{dot_color}"/>
    <text x="26" y="19" fill="{bar_text_main}" class="mono" font-size="9" font-weight="700" letter-spacing="1">THEORY × ARCHITECTURE</text>
    
    <text x="215" y="19" fill="{bar_text_hi}" class="mono" font-size="8.5" font-weight="700">♞ OUTPOST [e5]</text>
    <text x="310" y="19" fill="{bar_text_sub}" class="mono" font-size="8.5">· 3 MOVES AHEAD</text>
  </g>
</svg>'''

def main():
    assets_dir = "/home/harshvardhan/.gemini/antigravity/scratch/chess-profile/assets"
    dark_path = os.path.join(assets_dir, "about-illustration-dark.svg")
    light_path = os.path.join(assets_dir, "about-illustration-light.svg")

    with open(dark_path, "w") as f:
        f.write(build_svg('dark'))
    print(f"Generated: {dark_path}")

    with open(light_path, "w") as f:
        f.write(build_svg('light'))
    print(f"Generated: {light_path}")

if __name__ == "__main__":
    main()
