#!/usr/bin/env python3
"""
Builds high-quality animated GIFs for the About Me section:
- assets/about-illustration-dark.gif
- assets/about-illustration-light.gif

Concept:
- Minimal cozy developer workspace: Laptop with progressive code typing + Coffee cup with gentle rising steam
- Zero chess objects, refined vector geometry, flawless seamless looping
"""

import os
import io
import math
from PIL import Image
from playwright.sync_api import sync_playwright

TOTAL_FRAMES = 32
FRAME_DURATION_MS = 100  # 10 fps -> 3.2s seamless loop

def render_svg_frame(t, theme='dark'):
    # Dimensions: 440 x 300
    if theme == 'dark':
        bg_fill = '#0B0C0E'
        card_border = '#1F2128'
        desk_fill = '#13141A'
        desk_edge = '#222530'
        
        # Laptop
        laptop_metal = '#242630'
        laptop_metal_hi = '#303340'
        laptop_bezel = '#14151B'
        screen_bg = '#0A0B0E'
        screen_header = '#12141A'
        screen_tab = '#FAF6EE'
        line_num = '#4A4E5C'
        text_dim = '#767C8E'
        text_white = '#FAF6EE'
        kw_color = '#79C0FF'
        val_color = '#7EE787'
        prop_color = '#FFA657'
        str_color = '#A5D6FF'
        call_color = '#D4AF37'
        cursor_color = '#D4AF37'
        key_color = '#191B22'
        
        # Mug
        cup_body = '#FAF6EE'
        cup_shade = '#D8D1C2'
        cup_inside = '#2C1B10'
        coffee_surface = '#3B2416'
        saucer_fill = '#EDE6D8'
        saucer_shade = '#D0C8B8'
        steam_stroke = '#FAF6EE'
        
        # Lighting / glow
        screen_glow = 'rgba(121, 192, 255, 0.05)'
        coffee_glow = 'rgba(212, 175, 55, 0.06)'
    else:
        # Light theme (warm ivory, clean slate aluminum, matte charcoal ceramic)
        bg_fill = '#FCFAF7'
        card_border = '#DCD3C4'
        desk_fill = '#EFEAE1'
        desk_edge = '#DDD5C7'
        
        # Laptop
        laptop_metal = '#D8DDE6'
        laptop_metal_hi = '#E8ECF2'
        laptop_bezel = '#BAC1CD'
        screen_bg = '#FFFFFF'
        screen_header = '#EEF1F6'
        screen_tab = '#22252A'
        line_num = '#9CA3AF'
        text_dim = '#6B7280'
        text_white = '#1F2328'
        kw_color = '#0550AE'
        val_color = '#116329'
        prop_color = '#953800'
        str_color = '#0A3069'
        call_color = '#7A5E26'
        cursor_color = '#7A5E26'
        key_color = '#C8CFDC'
        
        # Mug (rich dark charcoal / matte ebony)
        cup_body = '#24262E'
        cup_shade = '#17181F'
        cup_inside = '#111215'
        coffee_surface = '#2C1B10'
        saucer_fill = '#353742'
        saucer_shade = '#22232B'
        steam_stroke = '#807668'
        
        # Lighting / glow
        screen_glow = 'rgba(5, 80, 174, 0.03)'
        coffee_glow = 'rgba(122, 94, 38, 0.05)'

    # ─── Progressive Code Typing Simulation ───
    # Sequence:
    # 0.00 .. 0.10: cursor blinks after Line 2
    # 0.10 .. 0.42: Line 3 types: stack: ["C++", "TS", "React"],
    # 0.42 .. 0.74: Line 4 types: mindset: "think ahead",
    # 0.74 .. 0.85: Line 5 appears: };
    # 0.85 .. 0.95: Line 6 types: dev.execute();
    # 0.95 .. 1.00: cursor blinks at end of dev.execute()
    
    full_l3 = '  stack: ["C++", "TS", "React"],'
    full_l4 = '  mindset: "think ahead",'
    full_l6 = 'dev.execute();'

    # Initialize c_line and c_col with defaults (cursor on line 2 at start)
    c_line = 2
    c_col = 11  # end of "const dev = {"

    # Line 3 text & syntax
    if t < 0.10:
        l3_text = ''
        c_line = 2
        c_col = 11
    elif t < 0.42:
        p = (t - 0.10) / 0.32
        n = int(p * len(full_l3))
        l3_text = full_l3[:n]
        c_line = 3
        c_col = n
    else:
        l3_text = full_l3
        c_line = 3
        c_col = len(full_l3)

    # Line 4 text
    if t < 0.42:
        l4_text = ''
    elif t < 0.74:
        p = (t - 0.42) / 0.32
        n = int(p * len(full_l4))
        l4_text = full_l4[:n]
        c_line = 4
        c_col = n
    else:
        l4_text = full_l4
        c_line = 4
        c_col = len(full_l4)

    # Line 5 text
    l5_text = '};' if t >= 0.74 else ''

    # Line 6 text
    if t < 0.80:
        l6_text = ''
    elif t < 0.94:
        p = (t - 0.80) / 0.14
        n = int(p * len(full_l6))
        l6_text = full_l6[:n]
        c_line = 6
        c_col = n
    else:
        l6_text = full_l6
        c_line = 6
        c_col = len(full_l6)

    # Cursor blink
    cursor_on = (int(t * 16) % 2 == 0)

    # Cursor coordinate
    line_y_map = {1: 56, 2: 76, 3: 96, 4: 116, 5: 136, 6: 156}
    cur_y = line_y_map[c_line]
    cur_x = 40 + c_col * 5.85

    cursor_svg = f'<rect x="{cur_x:.1f}" y="{cur_y - 9.5}" width="2" height="11" fill="{cursor_color}"/>' if cursor_on else ''

    # ─── Organic Rising Coffee Steam Wisps ───
    # 2 smooth, interweaving natural wisps
    mug_cx = 356
    mug_top_y = 191
    steam_elements = []

    for wisp_id in range(2):
        phase = (t + wisp_id * 0.5) % 1.0
        # Steam height: rises 65px
        h = phase * 65.0
        y_wisp_top = mug_top_y - h
        y_wisp_mid1 = mug_top_y - h * 0.33
        y_wisp_mid2 = mug_top_y - h * 0.66
        
        # Smooth gentle sine wave drift
        drift_dir = 1.0 if wisp_id == 0 else -1.0
        d1 = math.sin(phase * math.pi * 2) * 5.0 * drift_dir
        d2 = math.cos(phase * math.pi * 2) * 9.0 * drift_dir
        d3 = math.sin(phase * math.pi * 2 + 1.0) * 14.0 * drift_dir
        
        # Bell-curve opacity: 0 at rim, 0.45 in midair, 0 at top
        op = math.sin(phase * math.pi) ** 1.4 * 0.48
        
        x0 = mug_cx - 4 + wisp_id * 8
        x1 = x0 + d1
        x2 = x0 + d2
        x3 = x0 + d3
        
        steam_elements.append(
            f'<path d="M {x0:.1f},{mug_top_y} C {x1:.1f},{y_wisp_mid1:.1f} {x2:.1f},{y_wisp_mid2:.1f} {x3:.1f},{y_wisp_top:.1f}" '
            f'fill="none" stroke="{steam_stroke}" stroke-width="2" stroke-opacity="{op:.3f}" '
            f'stroke-linecap="round"/>'
        )

    steam_svg = '\n'.join(steam_elements)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="300" viewBox="0 0 440 300">
  <defs>
    <radialGradient id="screenGlow" cx="0.45" cy="0.45" r="0.55">
      <stop offset="0%" stop-color="{screen_glow}"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    <radialGradient id="coffeeAromaGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0%" stop-color="{coffee_glow}"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    <filter id="softShadow" x="-10%" y="-10%" width="120%" height="125%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#000000" flood-opacity="0.35"/>
    </filter>
  </defs>

  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; }}
  </style>

  <!-- Canvas Container Card -->
  <rect x="0.5" y="0.5" width="439" height="299" rx="8" fill="{bg_fill}" stroke="{card_border}" stroke-width="1"/>
  
  <!-- Ambient Atmospheric Light Pools -->
  <circle cx="170" cy="140" r="170" fill="url(#screenGlow)"/>
  <circle cx="356" cy="180" r="85" fill="url(#coffeeAromaGlow)"/>

  <!-- Clean Minimal Horizon Desk Surface -->
  <rect y="222" width="440" height="78" rx="0 0 8 8" fill="{desk_fill}"/>
  <line x1="0" y1="222" x2="440" y2="222" stroke="{desk_edge}" stroke-width="1.2"/>

  <!-- ═══════════════════════════════════════════════════════════
       1. THE LAPTOP WORKSTATION (Left: x=34..286, y=42..244)
  ════════════════════════════════════════════════════════════════ -->
  <g transform="translate(34, 42)" filter="url(#softShadow)">
    <!-- Screen Chassis (Lid Outer Shell) -->
    <rect x="6" y="0" width="244" height="165" rx="8" fill="{laptop_metal}" stroke="{desk_edge}" stroke-width="1"/>
    <!-- Lid Top Highlight Bevel -->
    <path d="M 14,1 L 242,1" stroke="{laptop_metal_hi}" stroke-width="1" stroke-linecap="round"/>

    <!-- Screen Bezel -->
    <rect x="11" y="6" width="234" height="153" rx="5" fill="{laptop_bezel}"/>
    <!-- Web Camera -->
    <circle cx="128" cy="9.5" r="1.3" fill="#111111"/>

    <!-- Display Screen Surface -->
    <rect x="15" y="14" width="226" height="141" rx="3" fill="{screen_bg}"/>

    <!-- Code Editor Titlebar -->
    <rect x="15" y="14" width="226" height="22" rx="3 3 0 0" fill="{screen_header}"/>
    <!-- macOS Dot Controls -->
    <circle cx="26" cy="25" r="3" fill="#ED6A5E"/>
    <circle cx="35" cy="25" r="3" fill="#F5BF4F"/>
    <circle cx="44" cy="25" r="3" fill="#62C554"/>
    <!-- Active Tab -->
    <rect x="56" y="17" width="76" height="16" rx="2" fill="{screen_bg}"/>
    <text x="64" y="28.5" fill="{screen_tab}" class="mono" font-size="8.5" font-weight="600">developer.ts</text>

    <!-- Code Line Numbers -->
    <g class="mono" font-size="9" fill="{line_num}" text-anchor="end">
      <text x="30" y="56">1</text>
      <text x="30" y="76">2</text>
      <text x="30" y="96">3</text>
      <text x="30" y="116">4</text>
      <text x="30" y="136">5</text>
      <text x="30" y="156">6</text>
    </g>

    <!-- Code Syntax Text Lines -->
    <g class="mono" font-size="9.5">
      <!-- Line 1: Comment -->
      <text x="40" y="56" fill="{text_dim}" font-style="italic">// deliberate engineering</text>

      <!-- Line 2: const dev = {{ -->
      <text x="40" y="76" fill="{kw_color}" font-weight="600">const</text>
      <text x="74" y="76" fill="{text_white}"> dev = {{</text>

      <!-- Line 3: stack: ["C++", "TS", "React"], -->
      <text x="40" y="96" fill="{text_white}">{l3_text}</text>

      <!-- Line 4: mindset: "think ahead", -->
      <text x="40" y="116" fill="{text_white}">{l4_text}</text>

      <!-- Line 5: }}; -->
      <text x="40" y="136" fill="{text_white}">{l5_text}</text>

      <!-- Line 6: dev.execute(); -->
      <text x="40" y="156" fill="{call_color}" font-weight="600">{l6_text}</text>
    </g>

    <!-- Blinking Cursor -->
    {cursor_svg}

    <!-- ── Laptop Keyboard Base / Lower Chassis ── -->
    <!-- Base Trapezoid (Aluminum Unibody) -->
    <polygon points="-8,165 264,165 248,187 8,187" fill="{laptop_metal}" stroke="{desk_edge}" stroke-width="1"/>
    <!-- Subtle Keyboard Recess -->
    <polygon points="18,167 238,167 232,172 24,172" fill="{key_color}" opacity="0.6"/>
    <!-- Trackpad Outline -->
    <rect x="102" y="171" width="52" height="12" rx="2" fill="{screen_header}" stroke="{desk_edge}" stroke-width="0.6"/>
    <!-- Center Thumb Notch (Lid open groove) -->
    <rect x="114" y="165" width="28" height="2" rx="1" fill="{desk_edge}"/>
  </g>

  <!-- ═══════════════════════════════════════════════════════════
       2. COFFEE CUP & SAUCER (Right: x=328..384, y=184..246)
  ════════════════════════════════════════════════════════════════ -->
  <g transform="translate(0, 0)">
    <!-- Saucer Shadow -->
    <ellipse cx="356" cy="242" rx="30" ry="7" fill="#000000" fill-opacity="0.3"/>
    <!-- Ceramic Saucer (Outer Rim & Recess) -->
    <ellipse cx="356" cy="239" rx="28" ry="6" fill="{saucer_fill}" stroke="{desk_edge}" stroke-width="1"/>
    <ellipse cx="356" cy="239" rx="22" ry="4.5" fill="{saucer_shade}" opacity="0.4"/>

    <!-- Coffee Mug Handle -->
    <path d="M 374,198 C 392,198 392,222 374,222" fill="none" stroke="{cup_body}" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M 374,198 C 392,198 392,222 374,222" fill="none" stroke="{cup_shade}" stroke-width="1.5" stroke-linecap="round" opacity="0.5"/>

    <!-- Mug Ceramic Body (Tapered Cylinder) -->
    <path d="M 338,191 L 342,231 C 342,235 370,235 370,231 L 374,191 Z" fill="{cup_body}" stroke="{desk_edge}" stroke-width="1"/>
    <!-- Subtle Mug Shading (Right shadow curve) -->
    <path d="M 364,191 L 366,231 C 368,233 370,233 370,231 L 374,191 Z" fill="{cup_shade}" opacity="0.45"/>

    <!-- Coffee Brim & Liquid Ellipses -->
    <ellipse cx="356" cy="191" rx="18" ry="5.5" fill="{cup_inside}"/>
    <ellipse cx="355" cy="191" rx="15" ry="4" fill="{coffee_surface}"/>
    <!-- Crema / Specular Reflection -->
    <ellipse cx="353" cy="190" rx="9" ry="2.2" fill="#5A3720" opacity="0.5"/>

    <!-- Rising Steam Wisps (Looping Seamlessly) -->
    {steam_svg}
  </g>
</svg>'''

def generate_gif(theme='dark', out_path=''):
    print(f"🎬 Generating {theme} GIF ({TOTAL_FRAMES} frames)...")
    frames = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 440, 'height': 300})
        
        for i in range(TOTAL_FRAMES):
            t = i / float(TOTAL_FRAMES)
            svg_content = render_svg_frame(t, theme)
            page.set_content(f'''<!DOCTYPE html>
<html>
<head><style>body {{ margin:0; padding:0; overflow:hidden; background:transparent; }}</style></head>
<body>{svg_content}</body>
</html>''')
            shot_bytes = page.screenshot()
            im = Image.open(io.BytesIO(shot_bytes)).convert('RGBA')
            frames.append(im)
            
        browser.close()

    # Convert RGBA to palette GIF with optimized dithering
    gif_frames = []
    for f in frames:
        # Convert to RGB on white or black
        bg_color = (11, 12, 14) if theme == 'dark' else (252, 250, 247)
        solid = Image.new('RGB', f.size, bg_color)
        solid.paste(f, mask=f.split()[3])
        p_frame = solid.convert('P', palette=Image.ADAPTIVE, colors=128)
        gif_frames.append(p_frame)

    # Save animated looping GIF
    gif_frames[0].save(
        out_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        optimize=True
    )
    size_kb = os.path.getsize(out_path) / 1024.0
    print(f"✅ Saved {out_path} ({size_kb:.1f} KB, {TOTAL_FRAMES} frames @ {FRAME_DURATION_MS}ms)")

def main():
    assets_dir = "/home/harshvardhan/.gemini/antigravity/scratch/chess-profile/assets"
    os.makedirs(assets_dir, exist_ok=True)
    
    dark_gif = os.path.join(assets_dir, "about-illustration-dark.gif")
    light_gif = os.path.join(assets_dir, "about-illustration-light.gif")
    
    generate_gif('dark', dark_gif)
    generate_gif('light', light_gif)

if __name__ == "__main__":
    main()
