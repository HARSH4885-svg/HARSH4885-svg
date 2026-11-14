#!/usr/bin/env python3
"""
Renders the final, approved Concept B animated GIFs for the About Me section:
- assets/about-illustration-dark.gif
- assets/about-illustration-light.gif

Features:
- Concept B authentic laptop hardware (unibody CNC chamfer, cylindrical clutch hinge, 5-row chiclet keys, force touch trackpad)
- Organic coffee steam rising from stoneware mug (continuous upward drift, bell-curve opacity, seamless loop)
- Progressive code typing in engine.ts with reactive status bar and blinking cursor
- Strict zero chess objects in About Me illustration
"""

import os
import io
import math
import time
from PIL import Image
from playwright.sync_api import sync_playwright

TOTAL_FRAMES = 36
FRAME_DURATION_MS = 95  # ~10.5 fps -> ~3.42s loop

def get_palette(theme):
    if theme == 'dark':
        return {
            'bg': "#07080B",
            'border': "#1B1D25",
            'desk_bg': "#0F1118",
            'desk_line': "#1C1F2C",
            'pad_bg': "#141722",
            'pad_border': "#252B3C",
            'pad_stitch': "#1F2433",
            'screen_glow_color': "#58A6FF",
            'screen_glow_op': "0.09",
            'lamp_glow_color': "#D4AF37",
            'lamp_glow_op': "0.08",
            'lid_outer': "#1E222D",
            'lid_rim': "#1E222D",
            'lid_inner_bevel': "#161822",
            'bezel': "#0D0E13",
            'camera_dot': "#060709",
            'hinge_body': "#11131A",
            'hinge_edge': "#1A1D27",
            'base_top': "#1C1F2B",
            'base_front': "#151720",
            'base_side': "#12141C",
            'base_highlight': "#333A4D",
            'well_bg': "#0E1017",
            'well_shadow': "#08090D",
            'key_cap': "#1B1E28",
            'key_edge': "#12141B",
            'trackpad': "#171A24",
            'trackpad_border': "#2B3245",
            'screen_bg': "#07080D",
            'screen_header': "#0F121A",
            'tab_bg': "#171B26",
            'tab_text': "#F0EAE1",
            'tab_border': "#2A3144",
            'line_num': "#41475A",
            'code_comment': "#656D82",
            'code_kw': "#FF7B72",
            'code_fn': "#79C0FF",
            'code_type': "#FFA657",
            'code_text': "#E6EDF3",
            'code_str': "#A5D6FF",
            'code_cursor': "#E3B341",
            'status_bg': "#0B0D13",
            'status_text': "#5A6277",
            'status_hi': "#E3B341",
            'mug_body': "#C99A5A",
            'mug_shade': "#9C7338",
            'mug_glaze': "#E5BA75",
            'coffee_liquid': "#21140B",
            'coffee_crema': "#3D2515",
            'steam_color': "#F0EAE1",
            'shadow_dark': "rgba(0,0,0,0.65)"
        }
    else:
        return {
            'bg': "#FBF9F4",
            'border': "#E6E0D4",
            'desk_bg': "#F3EDE2",
            'desk_line': "#E0D7C7",
            'pad_bg': "#E8E2D5",
            'pad_border': "#D5CCC0",
            'pad_stitch': "#DDD5C9",
            'screen_glow_color': "#0550AE",
            'screen_glow_op': "0.03",
            'lamp_glow_color': "#C99A5A",
            'lamp_glow_op': "0.06",
            'lid_outer': "#D4DAE5",
            'lid_rim': "#EFF2F7",
            'lid_inner_bevel': "#C2C9D6",
            'bezel': "#B0B8C8",
            'camera_dot': "#2B2D33",
            'hinge_body': "#9EA7B8",
            'hinge_edge': "#8690A2",
            'base_top': "#CBD1DF",
            'base_front': "#B5BDCD",
            'base_side': "#A2ABB9",
            'base_highlight': "#F0F4FA",
            'well_bg': "#B4BCCB",
            'well_shadow': "#9FA8B8",
            'key_cap': "#ECEFF5",
            'key_edge': "#9DA6B6",
            'trackpad': "#DCE1EC",
            'trackpad_border': "#B8C0D0",
            'screen_bg': "#FFFFFF",
            'screen_header': "#F0F4FA",
            'tab_bg': "#FFFFFF",
            'tab_text': "#24292F",
            'tab_border': "#D0D7DE",
            'line_num': "#8C95A6",
            'code_comment': "#6E7787",
            'code_kw': "#CF222E",
            'code_fn': "#0550AE",
            'code_type': "#953800",
            'code_text': "#24292F",
            'code_str': "#0A3069",
            'code_cursor': "#9E7D3B",
            'status_bg': "#E9EEF6",
            'status_text': "#57606A",
            'status_hi': "#8A6D2F",
            'mug_body': "#8A4B38",
            'mug_shade': "#663425",
            'mug_glaze': "#A35C47",
            'coffee_liquid': "#18120E",
            'coffee_crema': "#2E1E16",
            'steam_color': "#7A6855",
            'shadow_dark': "rgba(60,40,20,0.14)"
        }

def slice_line_tokens(tokens, char_count):
    res = []
    rem = char_count
    for text, color, style, weight in tokens:
        if rem <= 0:
            break
        if len(text) <= rem:
            part = text
            rem -= len(text)
        else:
            part = text[:rem]
            rem = 0
        escaped = part.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        attrs = f'fill="{color}"'
        if weight != 400:
            attrs += f' font-weight="{weight}"'
        if style != 'normal':
            attrs += f' font-style="{style}"'
        res.append(f'<tspan {attrs}>{escaped}</tspan>')
    return "".join(res)

def generate_svg(f_idx, n_frames, theme):
    c = get_palette(theme)
    t = f_idx / float(n_frames)
    
    l1_tokens = [('// think ahead · build to last', c['code_comment'], 'italic', 400)]
    l2_tokens = [
        ('const ', c['code_kw'], 'normal', 600),
        ('dev', c['code_type'], 'normal', 600),
        (': Dev = {', c['code_text'], 'normal', 400),
    ]
    l3_tokens = [
        ('  focus', c['code_fn'], 'normal', 400),
        (': [', c['code_text'], 'normal', 400),
        ('"DSA"', c['code_str'], 'normal', 400),
        (', ', c['code_text'], 'normal', 400),
        ('"WebDev"', c['code_str'], 'normal', 400),
        ('],', c['code_text'], 'normal', 400),
    ]
    l4_tokens = [
        ('  execute', c['code_fn'], 'normal', 400),
        (': () => ', c['code_text'], 'normal', 400),
        ('"deliberate"', c['code_str'], 'normal', 400),
        (',', c['code_text'], 'normal', 400),
    ]
    l5_tokens = [
        ('};', c['code_text'], 'normal', 400),
    ]
    l6_tokens = [
        ('dev.execute();', c['code_fn'], 'normal', 600),
    ]
    
    len1 = sum(len(x[0]) for x in l1_tokens)
    len2 = sum(len(x[0]) for x in l2_tokens)
    len3 = sum(len(x[0]) for x in l3_tokens)
    len4 = sum(len(x[0]) for x in l4_tokens)
    len5 = sum(len(x[0]) for x in l5_tokens)
    len6 = sum(len(x[0]) for x in l6_tokens)
    
    is_editing = False
    if f_idx < 4:
        c3, c4, c5, c6 = 0, 0, 0, 0
        act_line = 2
        char_off = len2
    elif f_idx < 15:
        is_editing = True
        p = (f_idx - 4) / 10.0
        c3 = int(p * len3)
        c4, c5, c6 = 0, 0, 0
        act_line = 3
        char_off = c3
    elif f_idx < 25:
        is_editing = True
        c3 = len3
        p = (f_idx - 15) / 9.0
        c4 = int(p * len4)
        c5, c6 = 0, 0
        act_line = 4
        char_off = c4
    elif f_idx < 28:
        is_editing = True
        c3 = len3
        c4 = len4
        c5 = len5
        c6 = 0
        act_line = 5
        char_off = len5
    elif f_idx < 32:
        is_editing = True
        c3 = len3
        c4 = len4
        c5 = len5
        p = (f_idx - 28) / 3.0
        c6 = min(len6, int(p * len6) + 3)
        act_line = 6
        char_off = c6
    else:
        c3, c4, c5, c6 = len3, len4, len5, len6
        act_line = 6
        char_off = len6
        
    line_y = {1: 51, 2: 69, 3: 87, 4: 105, 5: 123, 6: 141}
    cur_vis = True if is_editing else (f_idx % 4 < 2)
    cursor_color = c["code_cursor"]
    cur_x = 44 + char_off * 5.5156
    cur_y = line_y[act_line] - 9.5
    cursor_svg = f'<rect x="{cur_x:.1f}" y="{cur_y:.1f}" width="2" height="11" fill="{cursor_color}"/>' if cur_vis else ''
    
    s1 = slice_line_tokens(l1_tokens, len1)
    s2 = slice_line_tokens(l2_tokens, len2)
    s3 = slice_line_tokens(l3_tokens, c3) if c3 > 0 else ''
    s4 = slice_line_tokens(l4_tokens, c4) if c4 > 0 else ''
    s5 = slice_line_tokens(l5_tokens, c5) if c5 > 0 else ''
    s6 = slice_line_tokens(l6_tokens, c6) if c6 > 0 else ''
    
    if is_editing:
        status_dot = "#E3B341"
        status_lbl = "EDITING"
        status_mod = "LATE NIGHT FLOW"
    else:
        status_dot = "#2EA043"
        status_lbl = "READY"
        status_mod = "DELIBERATE MOVE"

    # Smooth continuous steam animation
    steam_items = []
    steam_col = c['steam_color']
    for i in range(3):
        ph = (t + i / 3.0) % 1.0
        wisp_l = 34.0 + 8.0 * math.sin(ph * math.pi)
        y_bot = 2.0 - ph * 68.0
        y_tp = y_bot - wisp_l
        xb = 28.0 + (i - 1) * 4.5
        dsign = 1.0 if (i % 2 == 0) else -1.0
        op = (math.sin(ph * math.pi) ** 1.3) * 0.44
        if op < 0.02:
            continue
        xp0 = xb + math.sin(ph * math.pi * 2 + i) * 3.0 * dsign
        yp1 = y_bot - wisp_l * 0.35
        xp1 = xb + math.sin(ph * math.pi * 2 + i + 1.2) * 6.5 * dsign
        yp2 = y_bot - wisp_l * 0.70
        xp2 = xb + math.sin(ph * math.pi * 2 + i + 2.4) * 9.0 * dsign
        yp3 = y_tp
        xp3 = xb + math.sin(ph * math.pi * 2 + i + 3.6) * 12.0 * dsign
        sw = 1.8 - 0.5 * ph
        steam_items.append(
            f'<path d="M {xp0:.1f},{y_bot:.1f} C {xp1:.1f},{yp1:.1f} {xp2:.1f},{yp2:.1f} {xp3:.1f},{yp3:.1f}" '
            f'fill="none" stroke="{steam_col}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-opacity="{op:.3f}"/>'
        )
    steam_svg = "\n".join(steam_items)

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="460" height="320" viewBox="0 0 460 320" role="img" aria-label="Developer Workspace">
  <defs>
    <!-- Screen Radial Illumination -->
    <radialGradient id="screenBeam" cx="0.4" cy="0.45" r="0.6">
      <stop offset="0%" stop-color="{c['screen_glow_color']}" stop-opacity="{c['screen_glow_op']}"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    <!-- Warm Coffee Aroma Lamp Glow -->
    <radialGradient id="aromaGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0%" stop-color="{c['lamp_glow_color']}" stop-opacity="{c['lamp_glow_op']}"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    <!-- Keyboard Deck Ambient Illumination Pool -->
    <radialGradient id="deckGlow" cx="0.5" cy="0.2" r="0.7">
      <stop offset="0%" stop-color="{c['screen_glow_color']}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="transparent"/>
    </radialGradient>
    <filter id="laptopShadow" x="-15%" y="-15%" width="130%" height="135%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="{c['shadow_dark']}"/>
    </filter>
  </defs>

  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
  </style>

  <rect width="460" height="320" rx="10" fill="{c['bg']}"/>
  <circle cx="170" cy="140" r="190" fill="url(#screenBeam)"/>
  <circle cx="370" cy="190" r="100" fill="url(#aromaGlow)"/>

  <rect y="228" width="460" height="92" rx="0 0 10 10" fill="{c['desk_bg']}"/>
  <line x1="0" y1="228" x2="460" y2="228" stroke="{c['desk_line']}" stroke-width="1.2"/>

  <rect x="20" y="202" width="420" height="106" rx="7" fill="{c['pad_bg']}" stroke="{c['pad_border']}" stroke-width="1"/>
  <rect x="23" y="205" width="414" height="100" rx="5" fill="none" stroke="{c['pad_stitch']}" stroke-width="0.7" stroke-dasharray="3,3"/>

  <g transform="translate(30, 24)" filter="url(#laptopShadow)">
    <rect x="12" y="0" width="260" height="166" rx="9" fill="{c['lid_outer']}" stroke="{c['desk_line']}" stroke-width="1"/>
    <path d="M 22,1 L 262,1" stroke="{c['lid_rim']}" stroke-width="1.2" stroke-linecap="round"/>
    <path d="M 13,8 L 13,158" stroke="{c['lid_rim']}" stroke-width="0.8" opacity="0.6"/>
    <path d="M 271,8 L 271,158" stroke="{c['lid_inner_bevel']}" stroke-width="0.8" opacity="0.6"/>

    <rect x="17" y="5" width="250" height="155" rx="6" fill="{c['bezel']}"/>
    <rect x="135" y="6" width="14" height="3" rx="1.5" fill="#050608"/>
    <circle cx="140" cy="7.5" r="0.9" fill="{c['camera_dot']}"/>
    <circle cx="144" cy="7.5" r="0.5" fill="#1C4B82" opacity="0.8"/>

    <rect x="20" y="11" width="244" height="146" rx="3.5" fill="{c['screen_bg']}"/>

    <rect x="20" y="11" width="244" height="23" rx="3.5 3.5 0 0" fill="{c['screen_header']}"/>
    <circle cx="31" cy="22.5" r="3" fill="#ED6A5E"/>
    <circle cx="40" cy="22.5" r="3" fill="#F5BF4F"/>
    <circle cx="49" cy="22.5" r="3" fill="#62C554"/>
    
    <rect x="63" y="14" width="86" height="17" rx="3 3 0 0" fill="{c['tab_bg']}" stroke="{c['tab_border']}" stroke-width="0.8"/>
    <circle cx="73" cy="22.5" r="2.5" fill="#58A6FF"/>
    <text x="80" y="26" fill="{c['tab_text']}" class="mono" font-size="8.5" font-weight="600">engine.ts</text>
    <text x="256" y="26" fill="{c['status_text']}" class="mono" font-size="7.5" text-anchor="end">main · 98%</text>

    <g class="mono" font-size="8.8" fill="{c['line_num']}" text-anchor="end">
      <text x="34" y="51">1</text>
      <text x="34" y="69">2</text>
      <text x="34" y="87">3</text>
      <text x="34" y="105">4</text>
      <text x="34" y="123">5</text>
      <text x="34" y="141">6</text>
    </g>

    <g class="mono" font-size="9.2">
      <text x="44" y="51">{s1}</text>
      <text x="44" y="69">{s2}</text>
      <text x="44" y="87">{s3}</text>
      <text x="44" y="105">{s4}</text>
      <text x="44" y="123">{s5}</text>
      <text x="44" y="141">{s6}</text>
      {cursor_svg}
    </g>

    <rect x="20" y="145" width="244" height="12" rx="0 0 3.5 3.5" fill="{c['status_bg']}"/>
    <circle cx="29" cy="151" r="2.2" fill="{status_dot}"/>
    <text x="37" y="154" fill="{c['status_text']}" class="mono" font-size="7">{status_lbl}</text>
    <text x="140" y="154" fill="{c['status_hi']}" class="mono" font-size="7" font-weight="600" text-anchor="middle">{status_mod}</text>
    <text x="256" y="154" fill="{c['status_text']}" class="mono" font-size="7" text-anchor="end">TypeScript</text>

    <rect x="36" y="165" width="212" height="6.5" rx="2.5" fill="{c['hinge_body']}" stroke="{c['hinge_edge']}" stroke-width="0.8"/>
    <line x1="42" y1="166.5" x2="242" y2="166.5" stroke="{c['base_highlight']}" stroke-width="0.6" opacity="0.4"/>
    <line x1="70" y1="168.5" x2="110" y2="168.5" stroke="{c['well_shadow']}" stroke-width="1" stroke-dasharray="2,2"/>
    <line x1="174" y1="168.5" x2="214" y2="168.5" stroke="{c['well_shadow']}" stroke-width="1" stroke-dasharray="2,2"/>

    <polygon points="12,170 272,170 288,224 -4,224" fill="{c['base_top']}" stroke="{c['base_highlight']}" stroke-width="0.8"/>
    <polygon points="12,170 272,170 288,224 -4,224" fill="url(#deckGlow)"/>

    <polygon points="12,170 -4,224 -2,231 14,174" fill="{c['base_side']}"/>
    <polygon points="272,170 288,224 286,231 270,174" fill="{c['base_side']}"/>
    <polygon points="-4,224 288,224 286,231 -2,231" fill="{c['base_front']}" stroke="{c['desk_line']}" stroke-width="0.8"/>
    <line x1="-3" y1="224.5" x2="287" y2="224.5" stroke="{c['base_highlight']}" stroke-width="1"/>
    <rect x="127" y="224" width="30" height="2.8" rx="1.4" fill="{c['desk_line']}"/>

    <polygon points="22,173 262,173 255,206 29,206" fill="{c['well_bg']}" stroke="{c['well_shadow']}" stroke-width="0.8"/>

    <g fill="{c['key_cap']}" stroke="{c['key_edge']}" stroke-width="0.4">
      <rect x="25" y="174.5" width="15" height="4.5" rx="0.8"/>
      <rect x="42" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="58" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="74" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="90" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="106" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="122" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="138" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="154" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="170" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="186" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="202" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="218" y="174.5" width="14" height="4.5" rx="0.8"/>
      <rect x="234" y="174.5" width="24" height="4.5" rx="0.8"/>
    </g>

    <g fill="{c['key_cap']}" stroke="{c['key_edge']}" stroke-width="0.4">
      <rect x="26" y="180.5" width="15" height="5.2" rx="0.8"/>
      <rect x="43" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="59" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="75" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="91" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="107" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="123" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="139" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="155" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="171" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="187" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="203" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="219" y="180.5" width="14" height="5.2" rx="0.8"/>
      <rect x="235" y="180.5" width="24" height="5.2" rx="0.8"/>
    </g>

    <g fill="{c['key_cap']}" stroke="{c['key_edge']}" stroke-width="0.4">
      <rect x="27" y="187" width="20" height="5.4" rx="0.8"/>
      <rect x="49" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="65" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="81" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="97" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="113" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="129" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="145" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="161" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="177" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="193" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="209" y="187" width="14" height="5.4" rx="0.8"/>
      <rect x="225" y="187" width="32" height="5.4" rx="0.8"/>
    </g>

    <g fill="{c['key_cap']}" stroke="{c['key_edge']}" stroke-width="0.4">
      <rect x="28" y="193.5" width="23" height="5.6" rx="0.8"/>
      <rect x="53" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="69" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="85" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="101" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="117" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="133" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="149" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="165" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="181" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="197" y="193.5" width="14" height="5.6" rx="0.8"/>
      <rect x="213" y="193.5" width="42" height="5.6" rx="0.8"/>
    </g>

    <g fill="{c['key_cap']}" stroke="{c['key_edge']}" stroke-width="0.4">
      <rect x="29" y="200" width="18" height="5.8" rx="0.8"/>
      <rect x="49" y="200" width="15" height="5.8" rx="0.8"/>
      <rect x="66" y="200" width="16" height="5.8" rx="0.8"/>
      <rect x="84" y="200" width="102" height="5.8" rx="1"/>
      <rect x="188" y="200" width="16" height="5.8" rx="0.8"/>
      <rect x="206" y="200" width="14" height="5.8" rx="0.8"/>
      <rect x="222" y="200" width="10" height="5.8" rx="0.6"/>
      <rect x="233" y="200" width="10" height="2.8" rx="0.5"/>
      <rect x="233" y="203" width="10" height="2.8" rx="0.5"/>
      <rect x="244" y="200" width="10" height="5.8" rx="0.6"/>
    </g>

    <rect x="106" y="209" width="72" height="13.5" rx="2" fill="{c['trackpad']}" stroke="{c['trackpad_border']}" stroke-width="0.75"/>
    <line x1="110" y1="210" x2="174" y2="210" stroke="{c['base_highlight']}" stroke-width="0.5" opacity="0.6"/>
  </g>

  <g transform="translate(362, 178)">
    <ellipse cx="28" cy="62" rx="30" ry="8" fill="{c['shadow_dark']}"/>

    <path d="M 46,14 C 65,14 65,45 46,45" fill="none" stroke="{c['mug_body']}" stroke-width="5.5" stroke-linecap="round"/>
    <path d="M 46,14 C 65,14 65,45 46,45" fill="none" stroke="{c['mug_shade']}" stroke-width="2" stroke-linecap="round" opacity="0.4"/>

    <path d="M 10,7 C 9,28 12,48 16,53 C 20,57 36,57 40,53 C 44,48 47,28 46,7 Z" 
          fill="{c['mug_body']}" stroke="{c['desk_line']}" stroke-width="1"/>
    <path d="M 10,7 C 9.5,19 10.5,30 12,34 C 16,36 38,36 44,34 C 45.5,30 46.5,19 46,7 Z" 
          fill="{c['mug_glaze']}" opacity="0.65"/>
    <path d="M 38,7 C 42,27 44,44 40,53 C 44,48 47,28 46,7 Z" fill="{c['mug_shade']}" opacity="0.5"/>

    <ellipse cx="28" cy="7" rx="18" ry="6" fill="{c['mug_glaze']}" stroke="{c['desk_line']}" stroke-width="0.8"/>
    <ellipse cx="28" cy="7" rx="15" ry="4.8" fill="{c['coffee_liquid']}"/>
    <ellipse cx="27.5" cy="7" rx="12.5" ry="3.8" fill="{c['coffee_crema']}"/>
    <ellipse cx="25" cy="6.2" rx="7" ry="2" fill="#8C5329" opacity="0.7"/>

    <g opacity="0.95">
      {steam_svg}
    </g>
  </g>
</svg>"""
    return svg_content

def build_gif(theme, out_path):
    t0 = time.time()
    n_frames = TOTAL_FRAMES
    rgb_frames = []
    c = get_palette(theme)
    bg_color = c['bg']
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 460, "height": 320})
        
        for i in range(n_frames):
            svg_str = generate_svg(i, n_frames, theme)
            html_page = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0 !important; padding: 0 !important; box-sizing: border-box !important; }}
  html, body {{
    width: 460px !important;
    height: 320px !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
    background-color: {bg_color} !important;
  }}
  svg {{
    display: block !important;
    width: 460px !important;
    height: 320px !important;
    margin: 0 !important;
    padding: 0 !important;
  }}
</style>
</head>
<body>
  {svg_str}
</body>
</html>'''
            page.set_content(html_page)
            png_bytes = page.screenshot()
            pil_img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            rgb_frames.append(pil_img)
            
        browser.close()
        
    palette_img = rgb_frames[0].convert("P", palette=Image.ADAPTIVE, colors=256)
    opt_frames = [palette_img]
    for f in rgb_frames[1:]:
        opt_frames.append(f.quantize(palette=palette_img, dither=Image.Dither.NONE))
        
    opt_frames[0].save(
        out_path,
        save_all=True,
        append_images=opt_frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        optimize=True
    )
    sz = os.path.getsize(out_path) / 1024.0
    print(f"Generated {theme} GIF: {out_path} ({sz:.1f} KB in {time.time()-t0:.2f}s)")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assets_dir = os.path.join(base_dir, "assets")
    
    dark_path = os.path.join(assets_dir, "about-illustration-dark.gif")
    light_path = os.path.join(assets_dir, "about-illustration-light.gif")
    
    build_gif('dark', dark_path)
    build_gif('light', light_path)
