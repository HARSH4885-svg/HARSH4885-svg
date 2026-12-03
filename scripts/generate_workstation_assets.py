#!/usr/bin/env python3
"""Generate cohesive retro pixel-art workstation SVG assets for HARSH4885-svg."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

BASE_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = BASE_DIR / "assets"

# Workstation Palette (derived directly from assets/workstation.gif)
PALETTE = {
    "bg_deep": "#0B1415",
    "bg": "#101C1D",
    "surface": "#192A2B",
    "surface_alt": "#142324",
    "border": "#244444",
    "border_bright": "#3A6B66",
    "green": "#568B7C",
    "cyan": "#73D6D0",
    "cyan_bright": "#C7ECD7",
    "blue": "#287BEA",
    "blue_deep": "#1069FC",
    "red": "#C74732",
    "text": "#D0DAD2",
    "muted": "#829B93",
}

MONO_FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

# Crisp 5x7 pixel bitmap font for retro display headers
PIXEL_FONT_5X7: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def render_pixel_text(
    text: str,
    x: int,
    y: int,
    px: int = 3,
    gap: int = 1,
    fill: str = PALETTE["cyan_bright"],
    shadow_fill: str | None = None,
) -> str:
    """Render uppercase pixel bitmap text using crisp SVG rectangles."""
    rects: list[str] = []
    step_x = (5 + gap) * px
    cur_x = x
    for ch in text.upper():
        glyph = PIXEL_FONT_5X7.get(ch, PIXEL_FONT_5X7[" "])
        for row_idx, row in enumerate(glyph):
            for col_idx, bit in enumerate(row):
                if bit == "1":
                    rx = cur_x + col_idx * px
                    ry = y + row_idx * px
                    if shadow_fill:
                        rects.append(
                            f'<rect x="{rx + px}" y="{ry + px}" width="{px}" height="{px}" fill="{shadow_fill}" opacity="0.45"/>'
                        )
                    rects.append(
                        f'<rect x="{rx}" y="{ry}" width="{px}" height="{px}" fill="{fill}"/>'
                    )
        cur_x += step_x
    return f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'


def scanline_defs(pattern_id: str = "scanlines", opacity: float = 0.16) -> str:
    """Return subtle CRT scanline pattern + optional phosphor glow filter."""
    return f"""
  <pattern id="{pattern_id}" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#000000" opacity="{opacity}"/>
  </pattern>
  <linearGradient id="crt-bezel-grad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{PALETTE['border_bright']}" stop-opacity="0.55"/>
    <stop offset="50%" stop-color="{PALETTE['border']}" stop-opacity="0.8"/>
    <stop offset="100%" stop-color="{PALETTE['blue']}" stop-opacity="0.35"/>
  </linearGradient>"""


def pixel_corners(w: int, h: int, color: str = PALETTE["green"], size: int = 8) -> str:
    """Crisp pixel corner brackets for hardware bezels."""
    t = 2
    parts = [
        # Top-left
        f'<rect x="4" y="4" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="4" y="4" width="{t}" height="{size}" fill="{color}"/>',
        # Top-right
        f'<rect x="{w - 4 - size}" y="4" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="{w - 4 - t}" y="4" width="{t}" height="{size}" fill="{color}"/>',
        # Bottom-left
        f'<rect x="4" y="{h - 4 - t}" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="4" y="{h - 4 - size}" width="{t}" height="{size}" fill="{color}"/>',
        # Bottom-right
        f'<rect x="{w - 4 - size}" y="{h - 4 - t}" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="{w - 4 - t}" y="{h - 4 - size}" width="{t}" height="{size}" fill="{color}"/>',
    ]
    return f'<g shape-rendering="crispEdges">{"".join(parts)}</g>'


def write_svg(filename: str, content: str) -> None:
    path = ASSETS_DIR / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"  wrote {path.relative_to(BASE_DIR)}")


# ---------------------------------------------------------------------------
# 1. Top Telemetry Bar
# ---------------------------------------------------------------------------

def build_crt_topbar() -> None:
    w, h = 880, 38
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Workstation Telemetry Status Bar">
  <defs>
    {scanline_defs("scan-top", 0.14)}
    <style>
      .t-mono {{ font-family: {MONO_FONT}; font-size: 11px; letter-spacing: 0.8px; }}
      @keyframes pulseLed {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.25; }} }}
      .led-blink {{ animation: pulseLed 2.2s steps(2, start) infinite; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="4" fill="none" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-top)"/>
  <!-- Left pixel accent -->
  <rect x="0" y="6" width="3" height="26" fill="{PALETTE['cyan']}"/>
  <!-- Online phosphor LED -->
  <rect class="led-blink" x="16" y="15" width="8" height="8" fill="{PALETTE['cyan']}" shape-rendering="crispEdges"/>
  <text x="34" y="23" class="t-mono" fill="{PALETTE['cyan_bright']}" font-weight="700">SYS.NODE // HARSH4885-SVG</text>
  <text x="242" y="23" class="t-mono" fill="{PALETTE['border_bright']}">|</text>
  <text x="260" y="23" class="t-mono" fill="{PALETTE['muted']}">IIIT ALLAHABAD · B.TECH IT</text>
  <!-- Right signal bars + session time -->
  <g shape-rendering="crispEdges">
    <rect x="652" y="21" width="4" height="4" fill="{PALETTE['green']}"/>
    <rect x="658" y="18" width="4" height="7" fill="{PALETTE['green']}"/>
    <rect x="664" y="15" width="4" height="10" fill="{PALETTE['cyan']}"/>
    <rect x="670" y="12" width="4" height="13" fill="{PALETTE['blue']}"/>
  </g>
  <text x="686" y="23" class="t-mono" fill="{PALETTE['text']}">02:14 LOCAL</text>
  <rect x="782" y="15" width="6" height="8" fill="{PALETTE['red']}" shape-rendering="crispEdges"/>
  <text x="796" y="23" class="t-mono" fill="{PALETTE['muted']}">CRT-16</text>
</svg>"""
    write_svg("crt-topbar.svg", svg)


# ---------------------------------------------------------------------------
# 2. Hero Identity Plate (Right column beside workstation.gif)
# ---------------------------------------------------------------------------

def build_hero_plate() -> None:
    w, h = 420, 224
    name_pixels = render_pixel_text(
        "HARSHVARDHAN",
        x=24,
        y=34,
        px=4,
        gap=1,
        fill=PALETTE["cyan_bright"],
        shadow_fill=PALETTE["blue"],
    )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Harshvardhan — Workstation Identity">
  <defs>
    {scanline_defs("scan-hero", 0.15)}
    <style>
      .h-sub {{ font-family: {MONO_FONT}; font-size: 12px; fill: {PALETTE['text']}; }}
      .h-muted {{ font-family: {MONO_FONT}; font-size: 11px; fill: {PALETTE['muted']}; }}
      .h-cmd {{ font-family: {MONO_FONT}; font-size: 11.5px; fill: {PALETTE['cyan']}; }}
      .h-tag {{ font-family: {MONO_FONT}; font-size: 10px; font-weight: 700; letter-spacing: 0.7px; }}
      @keyframes cursorBlink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .cur {{ animation: cursorBlink 1.1s steps(2, start) infinite; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg']}"/>
  <rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="2" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-hero)"/>
  {pixel_corners(w, h, PALETTE['green'], 10)}

  <!-- Top monitor status line -->
  <rect x="24" y="18" width="6" height="6" fill="{PALETTE['blue']}" shape-rendering="crispEdges"/>
  <text x="37" y="24" class="h-muted">TERMINAL SESSION · ACTIVE</text>

  <!-- Pixel display wordmark -->
  {name_pixels}

  <!-- Electric blue CRT phosphor rule -->
  <rect x="24" y="74" width="372" height="2" fill="{PALETTE['blue']}"/>
  <rect x="24" y="74" width="96" height="2" fill="{PALETTE['cyan']}"/>

  <!-- Concise identity lines -->
  <text x="24" y="102" class="h-sub" font-weight="700">B.Tech IT @ IIIT Allahabad</text>
  <text x="24" y="122" class="h-muted">Frontend &amp; UI Architecture · Full-Stack AI · DSA</text>

  <!-- Terminal tagline -->
  <rect x="24" y="138" width="372" height="32" rx="2" fill="{PALETTE['bg_deep']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <text x="34" y="158" class="h-cmd">&gt; thinking a few moves ahead.</text>
  <rect class="cur" x="248" y="148" width="7" height="12" fill="{PALETTE['cyan']}" shape-rendering="crispEdges"/>

  <!-- Bottom discipline tags -->
  <g transform="translate(24, 184)">
    <rect x="0" y="0" width="84" height="22" rx="2" fill="{PALETTE['bg']}" stroke="{PALETTE['cyan']}" stroke-opacity="0.55" stroke-width="1"/>
    <text x="42" y="14" text-anchor="middle" class="h-tag" fill="{PALETTE['cyan']}">FRONTEND</text>

    <rect x="92" y="0" width="94" height="22" rx="2" fill="{PALETTE['bg']}" stroke="{PALETTE['green']}" stroke-opacity="0.65" stroke-width="1"/>
    <text x="139" y="14" text-anchor="middle" class="h-tag" fill="{PALETTE['text']}">FULL-STACK</text>

    <rect x="194" y="0" width="90" height="22" rx="2" fill="{PALETTE['bg']}" stroke="{PALETTE['blue']}" stroke-opacity="0.7" stroke-width="1"/>
    <text x="239" y="14" text-anchor="middle" class="h-tag" fill="{PALETTE['cyan_bright']}">AI AGENTS</text>

    <rect x="292" y="0" width="80" height="22" rx="2" fill="{PALETTE['bg']}" stroke="{PALETTE['red']}" stroke-opacity="0.7" stroke-width="1"/>
    <text x="332" y="14" text-anchor="middle" class="h-tag" fill="{PALETTE['text']}">CHESS</text>
  </g>
</svg>"""
    write_svg("hero-plate.svg", svg)


# ---------------------------------------------------------------------------
# 3. Mechanical Keycap Action Buttons
# ---------------------------------------------------------------------------

def build_action_buttons() -> None:
    buttons = [
        (
            "btn-github.svg",
            "GITHUB",
            PALETTE["cyan"],
            '<path d="M8 1.5a6.5 6.5 0 0 0-2.05 12.67c.32.06.44-.14.44-.31v-1.1c-1.8.39-2.18-.87-2.18-.87-.3-.75-.72-.95-.72-.95-.59-.4.04-.39.04-.39.65.05 1 .67 1 .67.58 1 1.52.71 1.89.54.06-.42.23-.71.41-.87-1.44-.16-2.95-.72-2.95-3.2 0-.71.25-1.29.67-1.74-.07-.17-.29-.83.06-1.73 0 0 .55-.18 1.8.67a6.2 6.2 0 0 1 3.28 0c1.25-.85 1.8-.67 1.8-.67.35.9.13 1.56.06 1.73.42.45.67 1.03.67 1.74 0 2.49-1.51 3.04-2.96 3.2.23.2.44.6.44 1.21v1.79c0 .17.12.37.45.31A6.5 6.5 0 0 0 8 1.5z"/>',
        ),
        (
            "btn-linkedin.svg",
            "LINKEDIN",
            PALETTE["blue"],
            '<rect x="2" y="2" width="12" height="12" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="5" cy="5.2" r="0.9"/><line x1="5" y1="7.2" x2="5" y2="11.5" stroke="currentColor" stroke-width="1.4"/><path d="M7.8 11.5V7.2m0 1.4c.3-.9 1.1-1.4 2-1.4 1.1 0 1.7.7 1.7 2v2.3" fill="none" stroke="currentColor" stroke-width="1.4"/>',
        ),
        (
            "btn-email.svg",
            "EMAIL",
            PALETTE["red"],
            '<rect x="1.8" y="3.2" width="12.4" height="9.6" rx="1" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M2.2 4l5.8 4.4L13.8 4" fill="none" stroke="currentColor" stroke-width="1.4"/>',
        ),
    ]
    w, h = 112, 30
    for fname, label, accent, icon_svg in buttons:
        themed_icon = icon_svg.replace("currentColor", accent)
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
  <rect width="{w}" height="{h}" rx="3" fill="{PALETTE['bg_deep']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="3" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <!-- Top mechanical keycap highlight -->
  <rect x="2" y="1" width="{w - 4}" height="2" fill="{accent}" opacity="0.75"/>
  <g transform="translate(10, 7)" fill="{accent}" color="{accent}">
    {themed_icon}
  </g>
  <text x="32" y="19" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{PALETTE['cyan_bright']}">{label}</text>
</svg>"""
        write_svg(fname, svg)


# ---------------------------------------------------------------------------
# 4. Venetian Blinds Signal Divider
# ---------------------------------------------------------------------------

def build_divider_blinds() -> None:
    w, h = 880, 18
    slats: list[str] = []
    colors = [
        PALETTE["border"],
        PALETTE["border"],
        PALETTE["green"],
        PALETTE["green"],
        PALETTE["cyan"],
        PALETTE["blue"],
        PALETTE["cyan"],
        PALETTE["green"],
        PALETTE["green"],
        PALETTE["border"],
        PALETTE["border"],
    ]
    seg_w = 72
    start_x = (w - len(colors) * seg_w) // 2
    for idx, col in enumerate(colors):
        x = start_x + idx * seg_w
        slats.append(f'<rect x="{x}" y="5" width="{seg_w - 4}" height="3" fill="{col}"/>')
        slats.append(f'<rect x="{x + 6}" y="10" width="{seg_w - 10}" height="2" fill="{col}" opacity="0.55"/>')
    # Center crimson indicator
    slats.append(f'<rect x="{w // 2 - 6}" y="4" width="12" height="4" fill="{PALETTE["red"]}"/>')

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Venetian Blind Signal Divider">
  <g shape-rendering="crispEdges">
    {"".join(slats)}
  </g>
</svg>"""
    write_svg("divider-blinds.svg", svg)


# ---------------------------------------------------------------------------
# 5. About Workstation Dossier SVG
# ---------------------------------------------------------------------------

def build_about_dossier() -> None:
    w, h = 880, 174
    header_px = render_pixel_text("SYS.PROFILE", x=24, y=16, px=2, gap=1, fill=PALETTE["cyan"])
    rows = [
        ("USER", "Harshvardhan  (@HARSH4885-svg)"),
        ("INSTITUTE", "IIIT Allahabad — B.Tech Information Technology"),
        ("FOCUS", "Frontend & UI Architecture · Full-Stack AI Apps · DSA / CP"),
        ("DESIGN", "GeekHaven · Aparoksha · Effervescence · TEDx IIITA · AMS"),
        ("MINDSET", "Chess & systems thinking — deliberate structure over noise"),
    ]
    row_svg: list[str] = []
    for idx, (k, v) in enumerate(rows):
        ry = 48 + idx * 24
        row_svg.append(
            f'<text x="276" y="{ry}" font-family="{MONO_FONT}" font-size="11" font-weight="700" fill="{PALETTE["cyan"]}">{escape(k)}</text>'
        )
        row_svg.append(
            f'<text x="380" y="{ry}" font-family="{MONO_FONT}" font-size="11.5" fill="{PALETTE["text"]}">{escape(v)}</text>'
        )
        if idx < len(rows) - 1:
            row_svg.append(
                f'<line x1="276" y1="{ry + 8}" x2="854" y2="{ry + 8}" stroke="{PALETTE["border"]}" stroke-width="1" stroke-dasharray="2,4"/>'
            )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Workstation Hardware Dossier">
  <defs>
    {scanline_defs("scan-about", 0.14)}
    <style>
      @keyframes waveShift {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-24px); }} }}
      .wave {{ animation: waveShift 3.2s linear infinite; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="4" fill="none" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-about)"/>
  {pixel_corners(w, h, PALETTE['green'], 8)}

  {header_px}
  <line x1="24" y1="34" x2="236" y2="34" stroke="{PALETTE['border']}" stroke-width="1"/>

  <!-- Left mini pixel CRT oscilloscope widget -->
  <rect x="24" y="46" width="212" height="106" rx="3" fill="{PALETTE['surface']}" stroke="{PALETTE['border_bright']}" stroke-width="1"/>
  <rect x="34" y="56" width="192" height="68" rx="2" fill="{PALETTE['bg_deep']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <!-- Oscilloscope grid -->
  <g stroke="{PALETTE['border']}" stroke-width="0.6" opacity="0.55">
    <line x1="34" y1="90" x2="226" y2="90"/>
    <line x1="82" y1="56" x2="82" y2="124"/>
    <line x1="130" y1="56" x2="130" y2="124"/>
    <line x1="178" y1="56" x2="178" y2="124"/>
  </g>
  <clipPath id="scope-clip"><rect x="35" y="57" width="190" height="66"/></clipPath>
  <g clip-path="url(#scope-clip)">
    <polyline class="wave" fill="none" stroke="{PALETTE['cyan']}" stroke-width="1.8"
      points="20,90 32,90 38,74 44,106 50,90 68,90 74,78 80,102 86,90 104,90 110,70 116,110 122,90 140,90 146,74 152,106 158,90 176,90 182,78 188,102 194,90 212,90 218,70 224,110 230,90 248,90"/>
  </g>
  <rect x="34" y="132" width="8" height="8" fill="{PALETTE['blue']}" shape-rendering="crispEdges"/>
  <rect x="46" y="132" width="8" height="8" fill="{PALETTE['green']}" shape-rendering="crispEdges"/>
  <rect x="58" y="132" width="8" height="8" fill="{PALETTE['red']}" shape-rendering="crispEdges"/>
  <text x="150" y="140" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">CRT // 60Hz</text>

  <!-- Vertical separator -->
  <line x1="254" y1="20" x2="254" y2="154" stroke="{PALETTE['border']}" stroke-width="1"/>

  <!-- Dossier key/value rows -->
  {"".join(row_svg)}
</svg>"""
    write_svg("about-dossier.svg", svg)


# ---------------------------------------------------------------------------
# 6. Tech Matrix SVG (Monochrome-Cyan Unified Vector Icons)
# ---------------------------------------------------------------------------

TECH_ICONS: dict[str, str] = {
    "HTML5": '<path d="M3 2h12l-1.1 12.2L9 16l-4.9-1.8L3 2zm2.6 3.2l.2 2h6.4l-.2 2.2-3 .9-3-.9-.2-1.8H4.1l.3 3.2L9 12.2l4.6-1.4.6-5.6H5.6z"/>',
    "CSS3": '<path d="M3 2h12l-1.1 12.2L9 16l-4.9-1.8L3 2zm2.5 3.1l.2 1.8h5l-.2 1.9H6.2l.2 1.7h4l-.3 2.1-1.1.3-1.1-.3-.1-.9H6l.2 2.2 2.8.9 2.8-.9.5-5.7.2-3.1h-7z"/>',
    "React": '<circle cx="9" cy="9" r="1.5"/><ellipse cx="9" cy="9" rx="7" ry="2.7" fill="none" stroke="currentColor" stroke-width="1.2"/><ellipse cx="9" cy="9" rx="7" ry="2.7" transform="rotate(60 9 9)" fill="none" stroke="currentColor" stroke-width="1.2"/><ellipse cx="9" cy="9" rx="7" ry="2.7" transform="rotate(120 9 9)" fill="none" stroke="currentColor" stroke-width="1.2"/>',
    "Next.js": '<circle cx="9" cy="9" r="6.8" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M6.2 12.5V5.6l6.7 8.4" fill="none" stroke="currentColor" stroke-width="1.4"/><line x1="11.8" y1="5.6" x2="11.8" y2="10" stroke="currentColor" stroke-width="1.4"/>',
    "Tailwind": '<path d="M9 4.5c-2.2 0-3.6 1.1-4.2 3.2.8-1.1 1.8-1.5 2.9-1.2.6.2 1.1.6 1.6 1.1.8.8 1.8 1.7 3.7 1.7 2.2 0 3.6-1.1 4.2-3.2-.8 1.1-1.8 1.5-2.9 1.2-.6-.2-1.1-.6-1.6-1.1-.8-.8-1.8-1.7-3.7-1.7zm-4.2 5c-2.2 0-3.6 1.1-4.2 3.2.8-1.1 1.8-1.5 2.9-1.2.6.2 1.1.6 1.6 1.1.8.8 1.8 1.7 3.7 1.7 2.2 0 3.6-1.1 4.2-3.2-.8 1.1-1.8 1.5-2.9 1.2-.6-.2-1.1-.6-1.6-1.1-.8-.8-1.8-1.7-3.7-1.7z"/>',
    "Vite": '<path d="M15.5 3.2L9.3 15.6a.4.4 0 0 1-.7 0L2.5 3.2a.4.4 0 0 1 .4-.6l6.1 1.1 6.1-1.1a.4.4 0 0 1 .4.6z" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M9 5.5L7.6 9.5h2L8.4 13" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "TypeScript": '<rect x="2.2" y="2.2" width="13.6" height="13.6" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M5 7.5h4.2M7.1 7.5v5.8M11.2 12.6c.4.4 1 .7 1.7.7.9 0 1.5-.4 1.5-1.1 0-.7-.5-1-1.4-1.3-.9-.3-1.5-.6-1.5-1.4 0-.8.7-1.4 1.6-1.4.6 0 1.2.2 1.6.5" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "JavaScript": '<rect x="2.2" y="2.2" width="13.6" height="13.6" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M7.6 7.5v4.3c0 1-.5 1.5-1.4 1.5-.5 0-.9-.2-1.2-.5M10.8 12.6c.4.4 1 .7 1.7.7.9 0 1.5-.4 1.5-1.1 0-.7-.5-1-1.4-1.3-.9-.3-1.5-.6-1.5-1.4 0-.8.7-1.4 1.6-1.4.6 0 1.2.2 1.6.5" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Python": '<path d="M9 2.5c-2.5 0-2.4 1.1-2.4 1.1v1.2h2.5v.5H5.5S3.5 5 3.5 7.6s1.7 2.5 1.7 2.5h1V8.8s0-1.6 1.6-1.6h2.7s1.5 0 1.5-1.5V4c0 0 .2-1.5-3-1.5zm-1.4.9a.5.5 0 1 1 0 1 .5.5 0 0 1 0-1z" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M9 15.5c2.5 0 2.4-1.1 2.4-1.1v-1.2H8.9v-.5h3.6s2 .3 2-2.3-1.7-2.5-1.7-2.5h-1v1.3s0 1.6-1.6 1.6H7.5s-1.5 0-1.5 1.5V14c0 0-.2 1.5 3 1.5zm1.4-.9a.5.5 0 1 1 0-1 .5.5 0 0 1 0 1z" fill="none" stroke="currentColor" stroke-width="1.2"/>',
    "Java": '<path d="M6.8 12.2c2.2.5 4.4.4 5.8-.1M5.5 14c2.8.8 5.8.7 7.5-.1M12.5 8.5c1.3 0 2 .6 2 1.4 0 .9-.8 1.5-2.1 1.5M6.2 7.5c-.4.9.9 1.5.5 2.4M9.5 6.8c-.5 1 1 1.7.4 2.7" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M5.5 9.8h6.8v1.8c0 1.4-1.5 2.2-3.4 2.2s-3.4-.8-3.4-2.2V9.8z" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "C++": '<polygon points="9,2 15,5.5 15,12.5 9,16 3,12.5 3,5.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M8.5 7.2a2.4 2.4 0 1 0 0 3.6M11 9h2.6M12.3 7.7v2.6" fill="none" stroke="currentColor" stroke-width="1.2"/>',
    "C": '<polygon points="9,2 15,5.5 15,12.5 9,16 3,12.5 3,5.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M11 7.2a2.6 2.6 0 1 0 0 3.6" fill="none" stroke="currentColor" stroke-width="1.4"/>',
    "Node.js": '<polygon points="9,2 15,5.5 15,12.5 9,16 3,12.5 3,5.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M6.8 11.4V6.6l4.4 4.8V6.6" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Express": '<path d="M3 11.5L7.5 6.5M3 6.5l4.5 5M10 9h5M10 9a2.5 2.5 0 0 1 5 0M10 9a2.5 2.5 0 0 0 4.5 1.5" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Firebase": '<path d="M4.2 13.5L5.6 3.5l3 5.2 2-3.5 3.2 8.3-4.8 2.5-4.8-2.5z" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Supabase": '<path d="M9.8 2.5L4.2 10h4.8l-.8 5.5L13.8 8H9l.8-5.5z" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Docker": '<rect x="3" y="9" width="12" height="4.5" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="4.5" y="6.2" width="2.2" height="2.2" fill="none" stroke="currentColor" stroke-width="1.1"/><rect x="7.5" y="6.2" width="2.2" height="2.2" fill="none" stroke="currentColor" stroke-width="1.1"/><rect x="10.5" y="6.2" width="2.2" height="2.2" fill="none" stroke="currentColor" stroke-width="1.1"/><rect x="7.5" y="3.4" width="2.2" height="2.2" fill="none" stroke="currentColor" stroke-width="1.1"/>',
    "SQL": '<ellipse cx="9" cy="4.5" rx="5.2" ry="2" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M3.8 4.5v9c0 1.1 2.3 2 5.2 2s5.2-.9 5.2-2v-9M3.8 9c0 1.1 2.3 2 5.2 2s5.2-.9 5.2-2" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Git": '<rect x="4.5" y="4.5" width="9" height="9" rx="1.2" transform="rotate(45 9 9)" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="9" cy="6.5" r="1"/><circle cx="9" cy="11.5" r="1"/><circle cx="11.5" cy="9" r="1"/><path d="M9 7.5v3M9 9h1.5" stroke="currentColor" stroke-width="1.2"/>',
    "GitHub": '<path d="M9 2.2a6.8 6.8 0 0 0-2.15 13.25c.34.06.46-.15.46-.33v-1.16c-1.88.41-2.28-.91-2.28-.91-.3-.78-.75-.99-.75-.99-.62-.42.05-.41.05-.41.68.05 1.04.7 1.04.7.61 1.04 1.59.74 1.98.57.06-.44.24-.74.43-.91-1.5-.17-3.08-.75-3.08-3.35 0-.74.26-1.34.7-1.82-.07-.17-.3-.87.07-1.81 0 0 .57-.18 1.87.7a6.5 6.5 0 0 1 3.4 0c1.3-.88 1.87-.7 1.87-.7.37.94.14 1.64.07 1.81.44.48.7 1.08.7 1.82 0 2.61-1.58 3.18-3.09 3.35.24.21.46.62.46 1.25v1.86c0 .18.12.39.47.33A6.8 6.8 0 0 0 9 2.2z"/>',
    "VS Code": '<path d="M12.5 2.5L6.2 8.5 3.6 6.5 2.5 7.3 5 9l-2.5 1.7 1.1.8L6.2 9.5l6.3 6 2.8-1.3V3.8l-2.8-1.3zm0 3v7L8.2 9l4.3-3.5z" fill="none" stroke="currentColor" stroke-width="1.2"/>',
    "Figma": '<path d="M7 2.5h2a2 2 0 0 1 0 4H7a2 2 0 0 1 0-4zm0 4h2v4H7a2 2 0 0 1 0-4zm0 4h2v2a2 2 0 1 1-2-2zm2-8h2a2 2 0 0 1 0 4H9v-4zm2 4a2 2 0 1 1 0 4 2 2 0 0 1 0-4z" fill="none" stroke="currentColor" stroke-width="1.25"/>',
    "Canva": '<circle cx="9" cy="9" r="6.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M11.3 6.8a3 3 0 1 0 0 4.4" fill="none" stroke="currentColor" stroke-width="1.4"/>',
}


def render_tech_tile(x: int, y: int, name: str, accent: str = PALETTE["cyan"], tile_w: int = 122) -> str:
    icon = TECH_ICONS[name].replace("currentColor", accent)
    return f"""
  <g transform="translate({x}, {y})">
    <rect width="{tile_w}" height="34" rx="2" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" stroke-width="1"/>
    <rect x="0" y="0" width="2" height="34" fill="{accent}" opacity="0.75"/>
    <g transform="translate(8, 8)" fill="{accent}" color="{accent}">
      {icon}
    </g>
    <text x="34" y="21" font-family="{MONO_FONT}" font-size="11" font-weight="600" fill="{PALETTE['text']}">{escape(name)}</text>
  </g>"""


def build_tech_matrix() -> None:
    w, h = 880, 396
    zones = [
        {
            "title": "FRONTEND & UI ARCHITECTURE",
            "tag": "PRIMARY",
            "x": 18,
            "y": 18,
            "w": 420,
            "h": 154,
            "accent": PALETTE["blue"],
            "icon_color": PALETTE["cyan"],
            "items": ["HTML5", "CSS3", "React", "Next.js", "Tailwind", "Vite"],
            "cols": 3,
            "tile_w": 122,
        },
        {
            "title": "LANGUAGES",
            "tag": "SYSTEMS & WEB",
            "x": 452,
            "y": 18,
            "w": 410,
            "h": 154,
            "accent": PALETTE["cyan"],
            "icon_color": PALETTE["cyan_bright"],
            "items": ["TypeScript", "JavaScript", "Python", "Java", "C++", "C"],
            "cols": 3,
            "tile_w": 120,
        },
        {
            "title": "BACKEND, CLOUD & SQL",
            "tag": "SERVICES",
            "x": 18,
            "y": 184,
            "w": 420,
            "h": 144,
            "accent": PALETTE["green"],
            "icon_color": PALETTE["green"],
            "items": ["Node.js", "Express", "Firebase", "Supabase", "Docker", "SQL"],
            "cols": 3,
            "tile_w": 122,
        },
        {
            "title": "TOOLING & DESIGN",
            "tag": "WORKFLOW",
            "x": 452,
            "y": 184,
            "w": 410,
            "h": 144,
            "accent": PALETTE["muted"],
            "icon_color": PALETTE["cyan"],
            "items": ["Git", "GitHub", "VS Code", "Figma", "Canva"],
            "cols": 3,
            "tile_w": 120,
        },
    ]

    blocks: list[str] = []
    for z in zones:
        zx, zy, zw, zh = z["x"], z["y"], z["w"], z["h"]
        blocks.append(
            f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" rx="3" fill="{PALETTE["surface"]}" stroke="{PALETTE["border"]}" stroke-width="1"/>'
        )
        blocks.append(
            f'<rect x="{zx}" y="{zy}" width="{zw}" height="3" fill="{z["accent"]}"/>'
        )
        blocks.append(
            f'<text x="{zx + 14}" y="{zy + 24}" font-family="{MONO_FONT}" font-size="11" font-weight="700" letter-spacing="0.8" fill="{PALETTE["cyan_bright"]}">{escape(z["title"])}</text>'
        )
        blocks.append(
            f'<text x="{zx + zw - 14}" y="{zy + 24}" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{z["accent"]}">[{escape(z["tag"])}]</text>'
        )
        tile_w = z["tile_w"]
        gap_x = 10
        gap_y = 10
        start_x = zx + 14
        start_y = zy + 40
        for idx, item in enumerate(z["items"]):
            r = idx // z["cols"]
            c = idx % z["cols"]
            tx = start_x + c * (tile_w + gap_x)
            ty = start_y + r * (34 + gap_y)
            blocks.append(render_tech_tile(tx, ty, item, accent=z["icon_color"], tile_w=tile_w))

    # Bottom foundations bus bar
    bx, by, bw, bh = 18, 340, 844, 38
    blocks.append(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="3" fill="{PALETTE["bg_deep"]}" stroke="{PALETTE["border"]}" stroke-width="1"/>'
    )
    blocks.append(
        f'<text x="{bx + 16}" y="{by + 23}" font-family="{MONO_FONT}" font-size="11" font-weight="700" fill="{PALETTE["red"]}">CORE.BUS</text>'
    )
    foundations = [
        "Data Structures & Algorithms",
        "Competitive Programming",
        "OOP System Design",
        "Frontend & UI Architecture",
    ]
    blocks.append(
        f'<text x="{bx + 104}" y="{by + 23}" font-family="{MONO_FONT}" font-size="11" fill="{PALETTE["text"]}">{escape("   ·   ".join(foundations))}</text>'
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech Stack Hardware Matrix">
  <defs>
    {scanline_defs("scan-tech", 0.13)}
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="4" fill="none" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-tech)"/>
  {"".join(blocks)}
</svg>"""
    write_svg("tech-matrix.svg", svg)


# ---------------------------------------------------------------------------
# 7. Project Cartridge Header SVGs (6 verified repositories)
# ---------------------------------------------------------------------------

def build_project_headers() -> None:
    projects = [
        ("proj-civicpilot.svg", "CIVIC // GEMINI", "CivicPilot", PALETTE["blue"], "AI ENGINE"),
        ("proj-saarthi.svg", "VOICE // AGENT", "Saarthi AI", PALETTE["cyan"], "DESKTOP"),
        ("proj-caliper.svg", "SYSTEMS // AST", "Caliper", PALETTE["red"], "SANDBOX"),
        ("proj-eduverse.svg", "WEB // PORTAL", "EduVerse LMS", PALETTE["green"], "LIVE"),
        ("proj-smarttrade.svg", "FINTECH // SIM", "Smart Trade", PALETTE["blue"], "LIVE"),
        ("proj-ssb.svg", "EVENT // NEXT", "Sun, Sand & Blossoms", PALETTE["cyan"], "APP"),
    ]
    w, h = 410, 44
    for fname, domain, title, accent, status in projects:
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs>
    {scanline_defs("scan-proj", 0.12)}
  </defs>
  <rect width="{w}" height="{h}" rx="3" fill="{PALETTE['bg']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="3" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="3" fill="url(#scan-proj)"/>
  <rect x="0" y="0" width="4" height="{h}" fill="{accent}"/>
  <rect x="14" y="10" width="8" height="8" fill="{accent}" shape-rendering="crispEdges"/>
  <text x="28" y="17" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="0.8" fill="{PALETTE['muted']}">{escape(domain)}</text>
  <text x="14" y="34" font-family="{MONO_FONT}" font-size="14" font-weight="700" fill="{PALETTE['cyan_bright']}">{escape(title)}</text>
  <rect x="{w - 86}" y="11" width="74" height="22" rx="2" fill="{PALETTE['bg_deep']}" stroke="{accent}" stroke-opacity="0.65" stroke-width="1"/>
  <text x="{w - 49}" y="26" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="700" fill="{accent}">{escape(status)}</text>
</svg>"""
        write_svg(fname, svg)


# ---------------------------------------------------------------------------
# 8. Terminal Stats Template (assets/terminal-stats.svg)
#    Preserves exact {{PLACEHOLDERS}} for scripts/github-stats/update_stats.py
# ---------------------------------------------------------------------------

def build_terminal_stats_template() -> None:
    w, h = 430, 276
    rows = [
        ("REPOSITORIES", "{{REPOS}}", PALETTE["cyan"]),
        ("COMMITS (1Y)", "{{COMMITS}}", PALETTE["cyan_bright"]),
        ("PULL REQUESTS", "{{PRS}}", PALETTE["green"]),
        ("STARS EARNED", "{{STARS}}", PALETTE["blue"]),
        ("ISSUES OPENED", "{{ISSUES}}", PALETTE["text"]),
        ("FOLLOWERS", "{{FOLLOWERS}}", PALETTE["text"]),
        ("TOP LANGUAGE", "{{TOP_LANG}}", PALETTE["cyan"]),
    ]
    rows_svg: list[str] = []
    for idx, (label, val, col) in enumerate(rows):
        ry = 98 + idx * 22
        rows_svg.append(
            f'<text x="22" y="{ry}" font-family="{MONO_FONT}" font-size="11.5" fill="{PALETTE["muted"]}">{label}</text>'
        )
        rows_svg.append(
            f'<line x1="142" y1="{ry - 4}" x2="298" y2="{ry - 4}" stroke="{PALETTE["border"]}" stroke-width="1" stroke-dasharray="2,4"/>'
        )
        rows_svg.append(
            f'<text x="408" y="{ry}" text-anchor="end" font-family="{MONO_FONT}" font-size="12" font-weight="700" fill="{col}">{val}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
     width="{w}" height="{h}"
     viewBox="0 0 {w} {h}"
     role="img"
     aria-label="GitHub Stats Telemetry Monitor for HARSH4885-svg">
  <!-- Template: Python replaces {{REPOS}} {{COMMITS}} {{PRS}} {{STARS}} {{ISSUES}} {{FOLLOWERS}} {{TOP_LANG}} {{UPDATED}} -->
  <defs>
    {scanline_defs("scan-stats", 0.16)}
    <style>
      @keyframes curBlink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .blink {{ animation: curBlink 1.1s steps(2, start) infinite; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg']}"/>
  <rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="2" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-stats)"/>
  {pixel_corners(w, h, PALETTE['cyan'], 8)}

  <!-- Header bar -->
  <rect x="7" y="7" width="{w - 14}" height="28" fill="{PALETTE['bg_deep']}"/>
  <rect x="18" y="17" width="8" height="8" fill="{PALETTE['red']}" shape-rendering="crispEdges"/>
  <rect x="30" y="17" width="8" height="8" fill="{PALETTE['cyan']}" shape-rendering="crispEdges"/>
  <text x="46" y="25" font-family="{MONO_FONT}" font-size="11" font-weight="700" fill="{PALETTE['cyan_bright']}">CRT-01 // GITHUB TELEMETRY</text>
  <text x="410" y="25" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">GRAPHQL</text>

  <!-- Command line -->
  <text x="22" y="56" font-family="{MONO_FONT}" font-size="11.5"><tspan fill="{PALETTE['green']}">harsh4885@workstation:~$ </tspan><tspan fill="{PALETTE['cyan_bright']}">gh status --summary</tspan></text>
  <line x1="22" y1="68" x2="408" y2="68" stroke="{PALETTE['blue']}" stroke-width="1.5"/>

  {"".join(rows_svg)}

  <!-- Footer sync line -->
  <line x1="22" y1="242" x2="408" y2="242" stroke="{PALETTE['border']}" stroke-width="1"/>
  <text x="22" y="258" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">SYNC: {{{{UPDATED}}}}</text>
  <rect class="blink" x="400" y="249" width="7" height="11" fill="{PALETTE['cyan']}" shape-rendering="crispEdges"/>
</svg>"""
    write_svg("terminal-stats.svg", svg)


# ---------------------------------------------------------------------------
# 9. Language Distribution & Contribution Heatmap CRT (assets/lang-telemetry.svg)
# ---------------------------------------------------------------------------

def fetch_live_lang_and_calendar() -> tuple[list[tuple[str, float, str]], list[list[int]], int, int]:
    """Fetch real language percentages & recent 16-week calendar via gh CLI."""
    query = """
    {
      user(login: "HARSH4885-svg") {
        repositories(first: 100, isFork: false, ownerAffiliations: OWNER) {
          nodes {
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
          }
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays { contributionCount }
            }
          }
        }
      }
    }
    """
    raw = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        text=True,
        timeout=20,
    )
    data = json.loads(raw)["data"]["user"]
    from collections import Counter

    counts: Counter[str] = Counter()
    for repo in data["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            counts[edge["node"]["name"]] += edge["size"]

    total_bytes = sum(counts.values()) or 1
    top5 = counts.most_common(5)
    rest = sum(v for _, v in counts.most_common()[5:])
    palette_bars = [PALETTE["blue"], PALETTE["cyan"], PALETTE["green"], PALETTE["cyan_bright"], PALETTE["red"]]
    langs: list[tuple[str, float, str]] = []
    for idx, (name, val) in enumerate(top5):
        langs.append((name, val * 100.0 / total_bytes, palette_bars[idx % len(palette_bars)]))
    if rest > 0:
        langs.append(("Other", rest * 100.0 / total_bytes, PALETTE["muted"]))

    cal = data["contributionsCollection"]["contributionCalendar"]
    total_contribs = cal["totalContributions"]
    all_days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    cur, best = 0, 0
    for c in all_days:
        if c > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    recent_weeks = [
        [d["contributionCount"] for d in w["contributionDays"]]
        for w in cal["weeks"][-24:]
    ]
    return langs, recent_weeks, total_contribs, best


def build_lang_telemetry() -> None:
    langs, weeks, total_contribs, best_streak = fetch_live_lang_and_calendar()
    w, h = 430, 276

    # Language bars
    bars_svg: list[str] = []
    bar_x = 128
    bar_max_w = 218
    for idx, (name, pct, col) in enumerate(langs[:6]):
        ry = 62 + idx * 21
        fill_w = max(4, round(bar_max_w * min(pct, 100.0) / 100.0))
        short_name = "Jupyter" if name == "Jupyter Notebook" else name
        bars_svg.append(
            f'<text x="22" y="{ry + 9}" font-family="{MONO_FONT}" font-size="11" fill="{PALETTE["text"]}">{escape(short_name)}</text>'
        )
        bars_svg.append(
            f'<rect x="{bar_x}" y="{ry}" width="{bar_max_w}" height="10" rx="1" fill="{PALETTE["bg_deep"]}" stroke="{PALETTE["border"]}" stroke-width="0.7"/>'
        )
        bars_svg.append(
            f'<rect x="{bar_x}" y="{ry}" width="{fill_w}" height="10" rx="1" fill="{col}"/>'
        )
        bars_svg.append(
            f'<text x="408" y="{ry + 9}" text-anchor="end" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" fill="{col}">{pct:.1f}%</text>'
        )

    # Recent 24-week contribution pixel matrix
    heat_cells: list[str] = []
    hx0, hy0 = 22, 208
    cell = 5
    step = 7
    for wi, week in enumerate(weeks):
        for di, cnt in enumerate(week):
            if cnt == 0:
                cfill = PALETTE["bg_deep"]
            elif cnt <= 2:
                cfill = PALETTE["border"]
            elif cnt <= 5:
                cfill = PALETTE["green"]
            elif cnt <= 10:
                cfill = PALETTE["cyan"]
            else:
                cfill = PALETTE["blue"]
            cx = hx0 + wi * step
            cy = hy0 + di * step
            heat_cells.append(f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="{cfill}"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
     width="{w}" height="{h}"
     viewBox="0 0 {w} {h}"
     role="img"
     aria-label="Language Distribution and Contribution Matrix">
  <defs>
    {scanline_defs("scan-lang", 0.16)}
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg']}"/>
  <rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="2" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-lang)"/>
  {pixel_corners(w, h, PALETTE['blue'], 8)}

  <!-- Header bar -->
  <rect x="7" y="7" width="{w - 14}" height="28" fill="{PALETTE['bg_deep']}"/>
  <rect x="18" y="17" width="8" height="8" fill="{PALETTE['blue']}" shape-rendering="crispEdges"/>
  <rect x="30" y="17" width="8" height="8" fill="{PALETTE['green']}" shape-rendering="crispEdges"/>
  <text x="46" y="25" font-family="{MONO_FONT}" font-size="11" font-weight="700" fill="{PALETTE['cyan_bright']}">CRT-02 // LANGUAGE MATRIX</text>
  <text x="410" y="25" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{PALETTE['muted']}">OWNED REPOS</text>

  {"".join(bars_svg)}

  <line x1="22" y1="194" x2="408" y2="194" stroke="{PALETTE['border']}" stroke-width="1"/>
  <text x="206" y="218" font-family="{MONO_FONT}" font-size="10.5" fill="{PALETTE['muted']}">24W PULSE</text>
  <text x="206" y="236" font-family="{MONO_FONT}" font-size="12" font-weight="700" fill="{PALETTE['cyan_bright']}">{total_contribs} contributions (1Y)</text>
  <text x="206" y="253" font-family="{MONO_FONT}" font-size="10.5" fill="{PALETTE['green']}">MAX STREAK: {best_streak}d</text>

  <g shape-rendering="crispEdges">
    {"".join(heat_cells)}
  </g>
</svg>"""
    write_svg("lang-telemetry.svg", svg)


# ---------------------------------------------------------------------------
# 10. Footer Shutdown SVG
# ---------------------------------------------------------------------------

def build_footer_shutdown() -> None:
    w, h = 880, 126
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Workstation Session Sign-Off">
  <defs>
    {scanline_defs("scan-foot", 0.16)}
    <style>
      @keyframes blinkStandby {{ 0%, 60% {{ opacity: 1; }} 61%, 100% {{ opacity: 0.35; }} }}
      .standby {{ animation: blinkStandby 2.6s steps(2, start) infinite; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="4" fill="{PALETTE['bg_deep']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="4" fill="none" stroke="{PALETTE['border']}" stroke-width="1"/>
  <rect width="{w}" height="{h}" rx="4" fill="url(#scan-foot)"/>
  {pixel_corners(w, h, PALETTE['red'], 8)}

  <!-- Warm red standby LED + power glyph -->
  <circle class="standby" cx="34" cy="36" r="6" fill="none" stroke="{PALETTE['red']}" stroke-width="2"/>
  <line class="standby" x1="34" y1="27" x2="34" y2="35" stroke="{PALETTE['red']}" stroke-width="2"/>

  <text x="54" y="40" font-family="{MONO_FONT}" font-size="13" font-weight="700" fill="{PALETTE['cyan_bright']}">$ session --suspend &amp;&amp; echo &quot;thinking a few moves ahead.&quot;</text>
  <text x="54" y="64" font-family="{MONO_FONT}" font-size="11.5" fill="{PALETTE['muted']}">[02:14 IST] workstation state flushed · monitors entering low-power phosphor standby</text>

  <line x1="26" y1="84" x2="854" y2="84" stroke="{PALETTE['border']}" stroke-width="1"/>
  <text x="26" y="106" font-family="{MONO_FONT}" font-size="10.5" fill="{PALETTE['green']}">HARSH4885-SVG // IIIT ALLAHABAD</text>
  <text x="854" y="106" text-anchor="end" font-family="{MONO_FONT}" font-size="10.5" fill="{PALETTE['muted']}">HERO PIXEL ART BY KIROKAZE</text>
</svg>"""
    write_svg("footer-shutdown.svg", svg)


def main() -> None:
    print("Generating Retro Workstation SVG assets...")
    build_crt_topbar()
    build_hero_plate()
    build_action_buttons()
    build_divider_blinds()
    build_about_dossier()
    build_tech_matrix()
    build_project_headers()
    build_terminal_stats_template()
    build_lang_telemetry()
    build_footer_shutdown()
    print("Done.")


if __name__ == "__main__":
    main()
