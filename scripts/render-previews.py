#!/usr/bin/env python3
"""Render all PII-free showcase artwork & screenshots for "Cathedral of Magic":
  - assets/hero.png (1920x1080 hero banner matching recent Omarchy themes)
  - preview.png (1920x1200 PII-free Omarchy desktop + Ghostty Fastfetch + Palette Matrix)
  - assets/launcher-menu-preview.webp (Application Launcher, Omarchy Menu & Mako Toast)
  - assets/lockscreen-patronus-arch.webp (PatronusArch.qml preview — PII-free)
  - assets/lockscreen-great-hall-amber.webp (GreatHallAmber.qml preview — PII-free)
  - assets/fastfetch-preview.webp (Ghostty Fastfetch terminal preview — user@omarchy)
  - assets/screensaver-preview.webp (Custom Gothic ASCII Screensaver preview)

Usage:
  uv run --with pillow python3 scripts/render-previews.py
"""

from __future__ import annotations

import io
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "assets"
BGS = REPO / "backgrounds"

# Exact Cathedral of Magic Theme Palette (10 Swatches)
OLED_BLACK = (0, 0, 0)
BG = (5, 6, 8)                  # #050608 CarbonOLED Black
PANEL = (13, 15, 20)            # #0D0F14 Lead Came Shadow
RAISED = (21, 25, 35)           # #151923 Raised Obsidian Stone
SEL_BLUE = (17, 40, 59)         # #11283B Selection
BLUE = (56, 189, 248)           # #38BDF8 Patronus Blue
DEEP_BLUE = (14, 165, 233)      # #0EA5E9 Deep Patronus Blue
BRIGHT_BLUE = (125, 211, 252)   # #7DD3FC Bright Moonlight Blue
AMBER = (251, 191, 36)          # #FBBF24 Golden Snitch Amber
CANDLE = (245, 158, 11)         # #F59E0B Candlelight Amber
CRIMSON = (220, 38, 38)         # #DC2626 Gryffindor / Fawkes Crimson
BRIGHT_CRIMSON = (239, 68, 68)  # #EF4444 Bright Fawkes Crimson
EMERALD = (16, 185, 129)        # #10B981 Slytherin / Basilisk Emerald
BRIGHT_EMERALD = (34, 197, 94)  # #22C55E Venom Emerald
LAVENDER = (167, 139, 250)      # #A78BFA Astral Lavender
INK = (232, 236, 242)           # #E8ECF2 Frosted Parchment
BRIGHT = (245, 247, 251)        # #F5F7FB Pure Parchment
SLATE = (122, 132, 153)         # #7A8499 Lead Slate


def font_path(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def render_svg(svg_text: str, w: int, h: int) -> Image.Image:
    proc = subprocess.run(
        ["rsvg-convert", "-w", str(w), "-h", str(h), "--format=png"],
        input=svg_text.encode("utf-8"),
        capture_output=True,
        check=True,
    )
    return Image.open(io.BytesIO(proc.stdout)).convert("RGBA")


def load_fonts() -> tuple[str, str, str, str]:
    gothic = font_path("Copperplate Gothic Bold")
    serif = font_path("Garamond:style=Bold")
    mono_b = font_path("JetBrainsMono Nerd Font:style=Bold")
    mono_r = font_path("JetBrainsMono Nerd Font:style=Regular")
    return gothic, serif, mono_b, mono_r


def draw_gradient_bar(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c_start: tuple[int, int, int],
    c_mid: tuple[int, int, int],
    c_end: tuple[int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    w = max(1, x1 - x0)
    for dx in range(w):
        t = dx / max(1, w - 1)
        if t < 0.55:
            u = t / 0.55
            col = tuple(int(c_start[k] * (1 - u) + c_mid[k] * u) for k in range(3))
        else:
            u = (t - 0.55) / 0.45
            col = tuple(int(c_mid[k] * (1 - u) + c_end[k] * u) for k in range(3))
        draw.line([(x0 + dx, y0), (x0 + dx, y1)], fill=(*col, 255))


def extract_lancet_crop(plate_name: str, align_left: bool) -> Image.Image:
    """Extract the full stained-glass lancet art region cleanly from a solo 2880x1800 plate
    (without ever reading or committing raw originals from ~/Pictures/Potter/)."""
    with Image.open(BGS / plate_name) as im:
        rgb = im.convert("RGB")
        # Solo layout in generate-wallpapers.py: art_w=660, art_h=1320, y_art=336, side_margin=310
        x0 = 310 if align_left else (2880 - 310 - 660)
        return rgb.crop((x0, 336, x0 + 660, 336 + 1320))


def pointed_arch_mask(w: int, h: int, arch_h: int) -> Image.Image:
    """Create a 2x supersampled anti-aliased pointed gothic lancet mask."""
    sw, sh, sah = w * 2, h * 2, arch_h * 2
    mask_2x = Image.new("L", (sw, sh), 0)
    # Render crisp SVG path as white silhouette for smooth quadratic pointed arch
    cx = sw / 2.0
    ctrl_y = sah * 0.34
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}">'
        f'<path d="M 2,{sh - 2} L 2,{sah} Q 2,{ctrl_y:.1f} {cx:.1f},2 Q {sw - 2},{ctrl_y:.1f} {sw - 2},{sah} L {sw - 2},{sh - 2} Z" fill="#ffffff"/>'
        f'</svg>'
    )
    rendered = render_svg(svg, sw, sh).split()[-1]
    return rendered.resize((w, h), Image.Resampling.LANCZOS)


def render_hero_png() -> None:
    """Render 1920x1080 assets/hero.png matching The Manhattan Project &
    CHESTER_PUNK 2077 exact dimensions, aspect ratio, and 3-column + bottom-banner layout."""
    W, H = 1920, 1080
    base = Image.new("RGBA", (W, H), (*BG, 255))

    # Subtle CarbonOLED cathedral grid
    grid = []
    for x in range(80, W, 80):
        op = "0.055" if x % 320 == 0 else "0.022"
        col = "#38BDF8" if x % 320 == 0 else "#7A8499"
        grid.append(f'<line x1="{x}" y1="26" x2="{x}" y2="{H - 26}" stroke="{col}" stroke-width="1" stroke-opacity="{op}"/>')
    for y in range(80, H, 80):
        op = "0.055" if y % 320 == 0 else "0.022"
        col = "#FBBF24" if y % 320 == 0 else "#7A8499"
        grid.append(f'<line x1="26" y1="{y}" x2="{W - 26}" y2="{y}" stroke="{col}" stroke-width="1" stroke-opacity="{op}"/>')

    # Exact 10 Theme Palette Swatches requested
    swatch_hexes = [
        "#050608", "#0D0F14", "#38BDF8", "#0EA5E9", "#FBBF24",
        "#F59E0B", "#DC2626", "#10B981", "#E8ECF2", "#7A8499",
    ]
    pill_w, pill_h, pill_gap = 46, 14, 14
    total_sw_w = len(swatch_hexes) * pill_w + (len(swatch_hexes) - 1) * pill_gap
    sx0 = (W - total_sw_w) / 2.0
    swatches_svg = []
    for idx, hx in enumerate(swatch_hexes):
        px = sx0 + idx * (pill_w + pill_gap)
        border = "#7A8499" if hx in ("#050608", "#0D0F14") else hx
        swatches_svg.append(
            f'<rect x="{px:.1f}" y="876" width="{pill_w}" height="{pill_h}" rx="7" fill="{hx}" stroke="{border}" stroke-width="1.2"/>'
        )

    cy = 358
    # Center triptych geometry: 3 glowing gothic lancets framed in lead came between x=598..1322
    triptych_windows = [
        # (cx, y_top, w, h, arch_h, glow_hex, plate, align_left)
        (730, 152, 184, 412, 62, "#38BDF8", "01-harry-potter-patronus.webp", True),
        (960, 114, 212, 468, 72, "#FBBF24", "02-hogwarts-and-hedwig.webp", False),
        (1190, 152, 184, 412, 62, "#DC2626", "03-dumbledore-and-fawkes.webp", True),
    ]

    # Soft colored backlight halos behind the 3 centerpiece stained-glass lancets
    halo_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo_layer)
    halo_rgbs = [BLUE, AMBER, CRIMSON]
    for (wcx, wy, ww, wh, _, _, _, _), hrgb in zip(triptych_windows, halo_rgbs):
        pad = 34
        hdraw.ellipse(
            [wcx - ww // 2 - pad, wy - pad, wcx + ww // 2 + pad, wy + wh + pad],
            fill=(*hrgb, 62),
        )
    halo_layer = halo_layer.filter(ImageFilter.GaussianBlur(42))
    base.alpha_composite(halo_layer)

    svg_backdrop = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="cathedralGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="40%" stop-color="#FBBF24"/>
      <stop offset="72%" stop-color="#10B981"/>
      <stop offset="100%" stop-color="#DC2626"/>
    </linearGradient>
    <linearGradient id="leftBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#FBBF24"/>
    </linearGradient>
    <linearGradient id="rightBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FBBF24"/>
      <stop offset="55%" stop-color="#10B981"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>

  <!-- CarbonOLED Cathedral Drafting Grid -->
  <g>{"".join(grid)}</g>

  <!-- Subtle Outer Cathedral Arch Silhouette behind centerpiece -->
  <path d="M 600,602 L 600,295 Q 600,120 960,64 Q 1320,120 1320,295 L 1320,602 Z"
        fill="#07090e" fill-opacity="0.62" stroke="#1b2232" stroke-width="2"/>
  <path d="M 614,592 L 614,300 Q 614,136 960,82 Q 1306,136 1306,300 L 1306,592 Z"
        fill="none" stroke="#38BDF8" stroke-opacity="0.18" stroke-width="1.2" stroke-dasharray="8 8"/>

  <!-- Outer Frame & Corner Accents (exact format match to recent themes) -->
  <rect x="24" y="24" width="{W - 48}" height="{H - 48}" fill="none" stroke="#1b2232" stroke-width="1.5"/>
  <!-- Top-left diagonal jewel stripes -->
  <g stroke-width="6" stroke-linecap="butt">
    <line x1="24" y1="88" x2="88" y2="24" stroke="#38BDF8"/>
    <line x1="24" y1="112" x2="112" y2="24" stroke="#FBBF24"/>
    <line x1="24" y1="136" x2="136" y2="24" stroke="#10B981"/>
    <line x1="24" y1="160" x2="160" y2="24" stroke="#DC2626"/>
  </g>
  <!-- Bottom-right diagonal jewel stripes -->
  <g stroke-width="7" stroke-linecap="butt">
    <line x1="{W - 190}" y1="{H - 24}" x2="{W - 24}" y2="{H - 190}" stroke="#38BDF8"/>
    <line x1="{W - 160}" y1="{H - 24}" x2="{W - 24}" y2="{H - 160}" stroke="#FBBF24"/>
    <line x1="{W - 130}" y1="{H - 24}" x2="{W - 24}" y2="{H - 130}" stroke="#10B981"/>
    <line x1="{W - 100}" y1="{H - 24}" x2="{W - 24}" y2="{H - 100}" stroke="#DC2626"/>
  </g>
  <!-- Top-right & Bottom-left corner ticks -->
  <path d="M {W - 72},24 L {W - 24},24 L {W - 24},72 M 24,{H - 72} L 24,{H - 24} L 72,{H - 24}" fill="none" stroke="#FBBF24" stroke-width="3"/>

  <!-- Top Center Accent Rule -->
  <rect x="780" y="46" width="360" height="3" rx="1.5" fill="url(#cathedralGrad)"/>

  <!-- Horizontal Dashed Connectors + Diamond Nodes -->
  <line x1="506" y1="{cy}" x2="600" y2="{cy}" stroke="#7A8499" stroke-width="1.2" stroke-dasharray="4 6" stroke-opacity="0.55"/>
  <polygon points="553,{cy - 8} 561,{cy} 553,{cy + 8} 545,{cy}" fill="#38BDF8"/>
  <line x1="1320" y1="{cy}" x2="1414" y2="{cy}" stroke="#7A8499" stroke-width="1.2" stroke-dasharray="4 6" stroke-opacity="0.55"/>
  <polygon points="1367,{cy - 8} 1375,{cy} 1367,{cy + 8} 1359,{cy}" fill="#FBBF24"/>

  <!-- LEFT SIDE CARD: THE GREAT HALL -->
  <g>
    <rect x="176" y="138" width="330" height="444" rx="8" fill="#0D0F14" stroke="#1E2533" stroke-width="1.5"/>
    <rect x="206" y="138" width="270" height="3.5" rx="1.5" fill="url(#leftBar)"/>
    <text x="341" y="182" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.5" font-weight="700" letter-spacing="2.8" fill="#E8ECF2">CARBON OLED // 9¾</text>
    <line x1="230" y1="202" x2="452" y2="202" stroke="#38BDF8" stroke-width="1" stroke-opacity="0.35"/>

    <!-- Minimal Great Hall Gothic Lancet & Candlelight Icon -->
    <circle cx="341" cy="322" r="84" fill="#050608" stroke="#1E2533" stroke-width="1.4"/>
    <path d="M 303,372 L 303,314 Q 303,276 341,256 Q 379,276 379,314 L 379,372 Z" fill="none" stroke="#38BDF8" stroke-width="2.8"/>
    <line x1="303" y1="316" x2="379" y2="316" stroke="#38BDF8" stroke-width="1.6" stroke-opacity="0.7"/>
    <line x1="341" y1="316" x2="341" y2="372" stroke="#7A8499" stroke-width="1.4" stroke-opacity="0.55"/>
    <circle cx="341" cy="292" r="14" fill="none" stroke="#FBBF24" stroke-width="2.2"/>
    <circle cx="341" cy="292" r="4.5" fill="#FBBF24"/>
    <!-- Floating Candle Sparks -->
    <polygon points="322,334 326,342 322,346 318,342" fill="#FBBF24"/>
    <polygon points="360,334 364,342 360,346 356,342" fill="#FBBF24"/>
    <rect x="320" y="348" width="4" height="14" rx="1" fill="#E8ECF2" fill-opacity="0.82"/>
    <rect x="358" y="348" width="4" height="14" rx="1" fill="#E8ECF2" fill-opacity="0.82"/>

    <text x="341" y="476" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="21" font-weight="800" letter-spacing="2.4" fill="#F5F7FB">THE GREAT HALL</text>
    <text x="341" y="516" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.5" font-weight="700" letter-spacing="2.2" fill="#FBBF24">STAINED GLASS PLATES</text>
    <text x="341" y="544" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13" letter-spacing="2.5" fill="#7A8499">2880 × 1800 WEBP</text>
  </g>

  <!-- RIGHT SIDE CARD: HOGWARTS CATHEDRAL -->
  <g>
    <rect x="1414" y="138" width="330" height="444" rx="8" fill="#0D0F14" stroke="#1E2533" stroke-width="1.5"/>
    <rect x="1444" y="138" width="270" height="3.5" rx="1.5" fill="url(#rightBar)"/>
    <text x="1579" y="182" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.5" font-weight="700" letter-spacing="2.6" fill="#E8ECF2">ELDERWAND // LUMOS</text>
    <line x1="1468" y1="202" x2="1690" y2="202" stroke="#FBBF24" stroke-width="1" stroke-opacity="0.35"/>

    <!-- Minimal Hogwarts Cathedral Rose & Deathly Hallows Icon -->
    <circle cx="1579" cy="322" r="84" fill="#050608" stroke="#1E2533" stroke-width="1.4"/>
    <circle cx="1579" cy="322" r="62" fill="none" stroke="#10B981" stroke-width="1.4" stroke-opacity="0.45" stroke-dasharray="6 5"/>
    <polygon points="1579,268 1630,358 1528,358" fill="none" stroke="#FBBF24" stroke-width="2.8" stroke-linejoin="round"/>
    <circle cx="1579" cy="328" r="24" fill="none" stroke="#38BDF8" stroke-width="2.6"/>
    <line x1="1579" y1="268" x2="1579" y2="358" stroke="#E8ECF2" stroke-width="2.4" stroke-linecap="round"/>
    <circle cx="1579" cy="328" r="4.5" fill="#DC2626"/>

    <text x="1579" y="476" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="19.5" font-weight="800" letter-spacing="1.6" fill="#F5F7FB">HOGWARTS CATHEDRAL</text>
    <text x="1579" y="516" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13.2" font-weight="700" letter-spacing="1.9" fill="#38BDF8">CUSTOM DUAL CURSORS</text>
    <text x="1579" y="544" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="13" letter-spacing="2.4" fill="#7A8499">QML LOCK • FASTFETCH</text>
  </g>

  <!-- BOTTOM BANNER CARD -->
  <g>
    <rect x="276" y="676" width="1368" height="296" rx="10" fill="#0D0F14" stroke="#1E2533" stroke-width="1.6"/>
    <rect x="336" y="676" width="1248" height="4" rx="2" fill="url(#cathedralGrad)"/>

    <!-- Title with subtle Patronus Blue glow shadow -->
    <text x="963" y="775" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="74" font-weight="800" letter-spacing="9" fill="#38BDF8" fill-opacity="0.38">CATHEDRAL OF MAGIC</text>
    <text x="960" y="772" text-anchor="middle" font-family="Copperplate Gothic Bold, Garamond, serif" font-size="74" font-weight="800" letter-spacing="9" fill="#FBBF24">CATHEDRAL OF MAGIC</text>

    <!-- Subtitle -->
    <text x="960" y="832" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="21" font-weight="500" letter-spacing="6.8" fill="#E8ECF2">A HARRY POTTER THEME  •  OMARCHY 4.6+</text>

    <!-- Exact 10-Swatch Palette Row -->
    {"".join(swatches_svg)}

    <!-- Footer Line -->
    <text x="960" y="936" text-anchor="middle" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="14.5" font-weight="500" letter-spacing="4.8" fill="#7A8499">ARTWORK BY @ITSDONE2000  •  BUILT BY TECHAERIS</text>
  </g>

  <!-- Bottom-right Colophon -->
  <text x="1720" y="1032" text-anchor="end" font-family="JetBrainsMono Nerd Font, DejaVu Sans Mono, monospace" font-size="16" letter-spacing="3.2" fill="#7A8499">built by TECHAERIS</text>
</svg>"""

    base.alpha_composite(render_svg(svg_backdrop, W, H))

    # Composite the 3 stained-glass lancets into the centerpiece + crisp lead-came pointed-arch frames
    frame_svg_parts = []
    for wcx, wy, ww, wh, arch_h, glow_hex, plate, align_left in triptych_windows:
        wx0 = wcx - ww // 2
        art = extract_lancet_crop(plate, align_left)
        art_resized = art.resize((ww, wh), Image.Resampling.LANCZOS).convert("RGBA")
        mask = pointed_arch_mask(ww, wh, arch_h)
        clipped = Image.new("RGBA", (ww, wh), (0, 0, 0, 0))
        clipped.paste(art_resized, (0, 0), mask)
        base.alpha_composite(clipped, (wx0, wy))

        # Vector lead-came frame & stone bevel around each lancet
        wx1 = wx0 + ww
        wy_bot = wy + wh
        spring = wy + arch_h
        ctrl_y = wy + arch_h * 0.34
        outer_d = (
            f"M {wx0 - 6},{wy_bot + 4} L {wx0 - 6},{spring} "
            f"Q {wx0 - 6},{ctrl_y - 4:.1f} {wcx},{wy - 8} "
            f"Q {wx1 + 6},{ctrl_y - 4:.1f} {wx1 + 6},{spring} "
            f"L {wx1 + 6},{wy_bot + 4} Z"
        )
        inner_d = (
            f"M {wx0},{wy_bot} L {wx0},{spring} "
            f"Q {wx0},{ctrl_y:.1f} {wcx},{wy} "
            f"Q {wx1},{ctrl_y:.1f} {wx1},{spring} "
            f"L {wx1},{wy_bot} Z"
        )
        frame_svg_parts.append(
            f'<path d="{outer_d}" fill="none" stroke="#182030" stroke-width="7"/>'
            f'<path d="{outer_d}" fill="none" stroke="{glow_hex}" stroke-opacity="0.65" stroke-width="1.6"/>'
            f'<path d="{inner_d}" fill="none" stroke="#050608" stroke-width="5.5"/>'
            f'<path d="{inner_d}" fill="none" stroke="{glow_hex}" stroke-opacity="0.42" stroke-width="1.2"/>'
            f'<rect x="{wx0 - 12}" y="{wy_bot + 2}" width="{ww + 24}" height="8" rx="1.5" fill="#111622" stroke="{glow_hex}" stroke-opacity="0.55" stroke-width="1.1"/>'
            f'<polygon points="{wcx},{wy - 22} {wcx + 6},{wy - 14} {wcx},{wy - 6} {wcx - 6},{wy - 14}" fill="{glow_hex}" stroke="#050608" stroke-width="1"/>'
        )

    triptych_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        + "".join(frame_svg_parts)
        + "</svg>"
    )
    base.alpha_composite(render_svg(triptych_svg, W, H))

    out_png = ASSETS / "hero.png"
    base.convert("RGB").save(out_png, format="PNG", optimize=True)
    print(f"Rendered {out_png} ({W}x{H}, {out_png.stat().st_size // 1024} KiB)")


def render_desktop_preview_png(mono_b: str, mono_r: str) -> None:
    """Render 1920x1200 100% PII-free Omarchy desktop showcase (`preview.png`):
    clean Waybar (no calendar/location/accounts), Ghostty Fastfetch (user@omarchy),
    and floating Palette Matrix positioned in the open right half beside Plate 01."""
    W, H = 1920, 1200
    with Image.open(BGS / "01-harry-potter-patronus.webp") as bg:
        img = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    draw = ImageDraw.Draw(img)
    f_bar_b = ImageFont.truetype(mono_b, 15)
    f_bar_r = ImageFont.truetype(mono_r, 15)
    f_art = ImageFont.truetype(mono_r, 16)
    f_key = ImageFont.truetype(mono_b, 15)
    f_val = ImageFont.truetype(mono_r, 15)
    f_sm_b = ImageFont.truetype(mono_b, 14)
    f_sm_r = ImageFont.truetype(mono_r, 14)

    # 1. Clean PII-Free Omarchy Top Bar (zero calendar events, weather/location, or accounts)
    draw.rectangle([0, 0, W, 38], fill=(*BG, 246))
    draw.line([(0, 38), (W, 38)], fill=(*RAISED, 255), width=1)
    wx = 18
    for ws in range(1, 6):
        active = (ws == 1)
        fill_c = BLUE if active else PANEL
        txt_c = OLED_BLACK if active else SLATE
        draw.rounded_rectangle([wx, 7, wx + 26, 31], radius=3, fill=(*fill_c, 255), outline=(*BLUE, 180) if active else (*RAISED, 255), width=1)
        draw.text((wx + 8, 10), str(ws), font=f_bar_b, fill=(*txt_c, 255))
        wx += 34
    draw.text((wx + 12, 10), "◆  CATHEDRAL OF MAGIC", font=f_bar_b, fill=(*BLUE, 255))
    mid_txt = "09:34  //  OMARCHY 4.6+"
    draw.text((W // 2 - draw.textlength(mid_txt, font=f_bar_b) / 2, 10), mid_txt, font=f_bar_b, fill=(*AMBER, 255))
    right_txt = "CPU 5%  •  MEM 21%  •  VOL 80%"
    draw.text((W - 22 - draw.textlength(right_txt, font=f_bar_r), 10), right_txt, font=f_bar_r, fill=(*INK, 235))

    # 2. Ghostty Terminal Window (PII-free user@omarchy Fastfetch) positioned in the open right half
    gx0, gy0, gx1, gy1 = 688, 92, 1852, 680
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([gx0 + 10, gy0 + 14, gx1 + 10, gy1 + 14], radius=6, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh)

    draw = ImageDraw.Draw(img)
    draw.rectangle([gx0, gy0, gx1, gy1], fill=(*BG, 246))
    draw.rectangle([gx0, gy0, gx1, gy0 + 38], fill=(*PANEL, 255))
    draw.line([(gx0, gy0 + 38), (gx1, gy0 + 38)], fill=(*RAISED, 255), width=1)
    draw.text((gx0 + 20, gy0 + 11), "◆  ghostty  //  user@omarchy:~  —  fastfetch", font=f_sm_r, fill=(*SLATE, 255))
    draw.ellipse([gx1 - 76, gy0 + 13, gx1 - 64, gy0 + 25], fill=(*EMERALD, 255))
    draw.ellipse([gx1 - 54, gy0 + 13, gx1 - 42, gy0 + 25], fill=(*AMBER, 255))
    draw.ellipse([gx1 - 32, gy0 + 13, gx1 - 20, gy0 + 25], fill=(*CRIMSON, 255))

    # 45deg Active Hyprland Border (#38BDF8 -> #FBBF24)
    bw = 3
    draw_gradient_bar(img, gx0, gy0, gx1, gy0 + bw, BLUE, BRIGHT_BLUE, AMBER)
    draw_gradient_bar(img, gx0, gy1 - bw, gx1, gy1, BLUE, AMBER, CANDLE)
    draw = ImageDraw.Draw(img)
    draw.rectangle([gx0, gy0, gx0 + bw, gy1], fill=(*BLUE, 255))
    draw.rectangle([gx1 - bw, gy0, gx1, gy1], fill=(*AMBER, 255))

    # Render Fastfetch ASCII art inside Ghostty
    col_map = {"1": BLUE, "2": AMBER, "3": EMERALD, "4": CRIMSON, "5": INK, "6": SLATE}
    logo_lines = (REPO / "ascii" / "cathedral-of-magic.txt").read_text(encoding="utf-8").splitlines()
    y = gy0 + 54
    for line in logo_lines:
        x = gx0 + 26
        cur = INK
        i = 0
        while i < len(line):
            if line[i] == "$" and i + 1 < len(line) and line[i + 1] in col_map:
                cur = col_map[line[i + 1]]
                i += 2
                continue
            j = i
            while j < len(line) and not (line[j] == "$" and j + 1 < len(line) and line[j + 1] in col_map):
                j += 1
            seg = line[i:j]
            draw.text((x, y), seg, font=f_art, fill=(*cur, 255))
            x += draw.textlength(seg, font=f_art)
            i = j
        y += 21

    # PII-free Fastfetch telemetry column
    rx = gx0 + 486
    draw.text((rx, gy0 + 60), "CATHEDRAL OF MAGIC", font=f_key, fill=(*BLUE, 255))
    draw.text((rx + 184, gy0 + 60), "//", font=f_val, fill=(*SLATE, 255))
    draw.text((rx + 212, gy0 + 60), "A HARRY POTTER THEME", font=f_key, fill=(*AMBER, 255))
    draw.text((rx + 412, gy0 + 60), "•  LUMOS", font=f_key, fill=(*EMERALD, 255))
    draw.rectangle([rx, gy0 + 86, rx + 210, gy0 + 89], fill=(*BLUE, 255))
    draw.rectangle([rx + 210, gy0 + 86, rx + 420, gy0 + 89], fill=(*AMBER, 255))
    draw.rectangle([rx + 420, gy0 + 86, rx + 540, gy0 + 89], fill=(*EMERALD, 255))
    draw.rectangle([rx + 540, gy0 + 86, rx + 625, gy0 + 89], fill=(*CRIMSON, 255))

    ff_rows = [
        ("Wizard  ", "user@omarchy", BLUE),
        ("Realm   ", "Omarchy 4.6+ (Arch Linux x86_64)", INK),
        ("Kernel  ", "Linux 6.18-arch1-1", EMERALD),
        ("Uptime  ", "9 hours, 34 mins", AMBER),
        ("Tomes   ", "974 (pacman)", BLUE),
        ("WM      ", "Hyprland (Wayland • 45° Blue → Gold)", AMBER),
        ("Term    ", "Ghostty (CarbonOLED #050608)", EMERALD),
        ("Font    ", "JetBrainsMono Nerd Font (11pt)", INK),
        ("CPU     ", "x86_64 Multi-Core Processor", BLUE),
        ("GPU     ", "Wayland DRM / Vulkan Graphics", AMBER),
        ("Window  ", "2880×1800 @ 60 Hz (16:10 OLED)", EMERALD),
        ("Memory  ", "6.42 GiB / 32.00 GiB (20%)", AMBER),
        ("Vault   ", "71.8 GiB / 512.0 GiB (14%) — btrfs", CRIMSON),
    ]
    ry = gy0 + 104
    for k, v, kc in ff_rows:
        draw.text((rx, ry), f"◈ {k}", font=f_key, fill=(*kc, 255))
        draw.text((rx + 114, ry), v, font=f_val, fill=(*INK, 255))
        ry += 28

    draw.line([(rx, ry + 8), (rx + 625, ry + 8)], fill=(*RAISED, 255), width=1)
    row1 = [BG, BRIGHT_CRIMSON, EMERALD, AMBER, BLUE, LAVENDER, DEEP_BLUE, INK]
    row2 = [RAISED, (248, 113, 113), BRIGHT_EMERALD, (253, 224, 71), BRIGHT_BLUE, (196, 181, 253), BLUE, BRIGHT]
    for idx in range(8):
        draw.rectangle([rx + idx * 36, ry + 20, rx + idx * 36 + 26, ry + 36], fill=(*row1[idx], 255), outline=(*RAISED, 255), width=1)
        draw.rectangle([rx + idx * 36, ry + 42, rx + idx * 36 + 26, ry + 58], fill=(*row2[idx], 255), outline=(*RAISED, 255), width=1)

    # 3. Floating Palette Matrix Card on Lower-Right (cleanly positioned over right half)
    px0, py0, px1, py1 = 1090, 696, 1852, 1136
    sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rectangle([px0 + 8, py0 + 12, px1 + 8, py1 + 12], fill=(0, 0, 0, 195))
    sh2 = sh2.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(sh2)

    draw = ImageDraw.Draw(img)
    draw.rectangle([px0, py0, px1, py1], fill=(*BG, 244), outline=(*RAISED, 255), width=2)
    draw.rectangle([px0, py0, px1, py0 + 36], fill=(*PANEL, 255))
    draw.line([(px0, py0 + 36), (px1, py0 + 36)], fill=(*BLUE, 140), width=1)
    draw.text((px0 + 18, py0 + 10), "◆  CATHEDRAL OF MAGIC // JEWEL-TONE PALETTE MATRIX", font=f_sm_b, fill=(*AMBER, 255))

    matrix = [
        (BG,        "#050608", "CarbonOLED Black"),
        (PANEL,     "#0D0F14", "Lead Came Shadow"),
        (BLUE,      "#38BDF8", "Patronus Blue"),
        (DEEP_BLUE, "#0EA5E9", "Deep Moonlight"),
        (AMBER,     "#FBBF24", "Golden Snitch"),
        (CANDLE,    "#F59E0B", "Candlelight Amber"),
        (CRIMSON,   "#DC2626", "Fawkes Crimson"),
        (EMERALD,   "#10B981", "Basilisk Emerald"),
        (INK,       "#E8ECF2", "Frosted Parchment"),
        (SLATE,     "#7A8499", "Lead Slate"),
    ]
    # 2-column compact jewel-tone matrix
    for idx, (col, hx, desc) in enumerate(matrix):
        col_i = idx // 5
        row_i = idx % 5
        cx_i = px0 + 24 + col_i * 348
        cy_i = py0 + 58 + row_i * 68
        draw.rounded_rectangle([cx_i, cy_i, cx_i + 30, cy_i + 30], radius=4, fill=(*col, 255), outline=(*SLATE, 165), width=1)
        draw.text((cx_i + 44, cy_i - 2), hx, font=f_sm_b, fill=(*(BRIGHT_BLUE if col in (BG, PANEL) else col), 255))
        draw.text((cx_i + 44, cy_i + 18), desc, font=f_sm_r, fill=(*INK, 232))

    out_png = REPO / "preview.png"
    img.convert("RGB").save(out_png, format="PNG", optimize=True)
    print(f"Rendered {out_png} ({W}x{H}, {out_png.stat().st_size // 1024} KiB)")


def render_launcher_menu_preview(mono_b: str, mono_r: str) -> None:
    """Render clean PII-free Application Launcher (Walker), Context Menu & Notification Toast."""
    W, H = 1600, 1000
    with Image.open(BGS / "02-hogwarts-and-hedwig.webp") as bg:
        img = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 132)))
    draw = ImageDraw.Draw(img)
    f_hdr = ImageFont.truetype(mono_b, 15)
    f_inp = ImageFont.truetype(mono_r, 19)
    f_item_b = ImageFont.truetype(mono_b, 16)
    f_item_r = ImageFont.truetype(mono_r, 15)
    f_sub = ImageFont.truetype(mono_r, 13)

    # Left-Center: Application Launcher (Walker)
    lx0, ly0, lx1, ly1 = 156, 158, 926, 822
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([lx0 + 10, ly0 + 14, lx1 + 10, ly1 + 14], radius=8, fill=(0, 0, 0, 215))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=8, fill=(*BG, 248), outline=(*BLUE, 255), width=2)
    draw_gradient_bar(img, lx0 + 2, ly0, lx1 - 2, ly0 + 3, BLUE, BRIGHT_BLUE, AMBER)
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([lx0 + 22, ly0 + 24, lx1 - 22, ly0 + 78], radius=5, fill=(*PANEL, 255), outline=(*BLUE, 210), width=1)
    draw.text((lx0 + 42, ly0 + 40), "   Search spells, applications, files...", font=f_inp, fill=(*SLATE, 255))
    draw.text((lx1 - 160, ly0 + 44), "OMARCHY 4.6+", font=f_sub, fill=(*BLUE, 230))

    apps = [
        ("", "Ghostty Terminal",      "CarbonOLED GPU Terminal Emulator",      True),
        ("", "Neovim",                "Modal Editor • Cathedral Jewel Tones",  False),
        ("󰖟", "Chromium Browser",      "Themed Chrome Frame (#050608)",         False),
        ("󰨇", "btop++ System Monitor", "Patronus / Snitch / Emerald Telemetry", False),
        ("󰉋", "Strata File Manager",   "Omarchy Native Palette Sync",           False),
        ("󰒓", "Omarchy Theme Picker",  "16 Stained-Glass Cathedral Plates",     False),
        ("󰌾", "Lockscreen Explorer",   "PatronusArch & GreatHallAmber QML",     False),
        ("󰍹", "Screensaver Preview",   "Cathedral of Magic Gothic ASCII",       False),
    ]
    ay = ly0 + 98
    for icon, name, desc, selected in apps:
        if selected:
            draw.rounded_rectangle([lx0 + 22, ay, lx1 - 22, ay + 62], radius=5, fill=(*SEL_BLUE, 246), outline=(*BLUE, 245), width=1)
            draw.rectangle([lx0 + 22, ay + 6, lx0 + 26, ay + 56], fill=(*AMBER, 255))
            draw.text((lx0 + 44, ay + 12), f"{icon}   {name}", font=f_item_b, fill=(*AMBER, 255))
            draw.text((lx0 + 82, ay + 36), desc, font=f_sub, fill=(*BRIGHT_BLUE, 255))
        else:
            draw.text((lx0 + 44, ay + 12), f"{icon}   {name}", font=f_item_r, fill=(*INK, 240))
            draw.text((lx0 + 82, ay + 36), desc, font=f_sub, fill=(*SLATE, 240))
        ay += 67

    draw.line([(lx0 + 22, ly1 - 44), (lx1 - 22, ly1 - 44)], fill=(*RAISED, 255), width=1)
    draw.text((lx0 + 28, ly1 - 32), "Enter Launch    ↑↓ Navigate    Esc Close", font=f_sub, fill=(*SLATE, 255))
    draw.text((lx1 - 196, ly1 - 32), "CATHEDRAL OF MAGIC", font=f_sub, fill=(*AMBER, 235))

    # Right Side: Omarchy Menu + Mako Notification Toast
    mx0, my0, mx1, my1 = 988, 210, 1444, 622
    sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rounded_rectangle([mx0 + 10, my0 + 14, mx1 + 10, my1 + 14], radius=8, fill=(0, 0, 0, 215))
    sh2 = sh2.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh2)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=8, fill=(*BG, 248), outline=(*DEEP_BLUE, 240), width=2)
    draw.text((mx0 + 24, my0 + 20), "◆  OMARCHY MENU", font=f_hdr, fill=(*BLUE, 255))
    draw.line([(mx0 + 20, my0 + 48), (mx1 - 20, my0 + 48)], fill=(*RAISED, 255), width=1)

    menu_items = [
        ("󰏘", "Appearance & Themes",    True),
        ("󰸉", "Next Wallpaper (16)",    False),
        ("󰌾", "Lock Screen (QML)",      False),
        ("󰔎", "Toggle Screensaver",     False),
        ("󰃠", "Display & Night Light",  False),
        ("󰐥", "System Power",           False),
    ]
    my = my0 + 64
    for icon, label, active in menu_items:
        if active:
            draw.rounded_rectangle([mx0 + 18, my, mx1 - 18, my + 48], radius=5, fill=(*SEL_BLUE, 248), outline=(*AMBER, 235), width=1)
            draw.text((mx0 + 36, my + 14), f"{icon}   {label}", font=f_item_b, fill=(*BRIGHT, 255))
            draw.text((mx1 - 44, my + 14), "›", font=f_item_b, fill=(*AMBER, 255))
        else:
            draw.text((mx0 + 36, my + 14), f"{icon}   {label}", font=f_item_r, fill=(*INK, 235))
        my += 54

    # Notification Toast Preview
    nx0, ny0, nx1, ny1 = 988, 666, 1444, 822
    draw.rounded_rectangle([nx0, ny0, nx1, ny1], radius=8, fill=(*PANEL, 250), outline=(*BLUE, 245), width=2)
    draw.rectangle([nx0, ny0 + 10, nx0 + 4, ny1 - 10], fill=(*AMBER, 255))
    draw.text((nx0 + 24, ny0 + 22), "◆  THEME ACTIVATED", font=f_hdr, fill=(*AMBER, 255))
    draw.text((nx0 + 24, ny0 + 52), "Cathedral of Magic (Harry Potter)", font=f_item_b, fill=(*BRIGHT, 255))
    draw.text((nx0 + 24, ny0 + 80), "16 OLED plates • ElderWand dual cursors", font=f_sub, fill=(*SLATE, 255))
    draw.rounded_rectangle([nx0 + 24, ny0 + 114, nx1 - 24, ny0 + 120], radius=3, fill=(*RAISED, 255))
    draw.rounded_rectangle([nx0 + 24, ny0 + 114, nx0 + 290, ny0 + 120], radius=3, fill=(*AMBER, 255))
    draw.rounded_rectangle([nx1 - 96, ny0 + 20, nx1 - 22, ny0 + 42], radius=3, fill=(*EMERALD, 255))
    draw.text((nx1 - 80, ny0 + 24), "LUMOS", font=f_sub, fill=(*OLED_BLACK, 255))

    out_p = ASSETS / "launcher-menu-preview.webp"
    img.convert("RGB").save(out_p, format="WEBP", quality=88, method=6)
    print(f"Rendered {out_p} ({W}x{H}, {out_p.stat().st_size // 1024} KiB)")


def render_lockscreen_mockups(gothic: str, mono_b: str, mono_r: str) -> None:
    """Render 100% PII-free mockups of PatronusArch.qml and GreatHallAmber.qml."""
    W, H = 1280, 800
    f_clock = ImageFont.truetype(gothic, 112)
    f_clock_sm = ImageFont.truetype(gothic, 80)
    f_mono_b = ImageFont.truetype(mono_b, 14)
    f_mono_r = ImageFont.truetype(mono_r, 15)

    # 1. PatronusArch.qml over Plate 14 (Guardians & Creatures — zero personal PII)
    with Image.open(ASSETS / "preview-14-guardians-and-creatures.webp") as bg:
        im1 = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    im1.alpha_composite(Image.new("RGBA", (W, H), (5, 6, 8, 125)))

    # Draw SVG backlit pointed gothic arch plaque matching PatronusArch.qml
    arch_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="800" viewBox="0 0 1280 800">
      <defs>
        <radialGradient id="pHalo" cx="50%" cy="46%" r="48%">
          <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.30"/>
          <stop offset="55%" stop-color="#0EA5E9" stop-opacity="0.10"/>
          <stop offset="100%" stop-color="#050608" stop-opacity="0.0"/>
        </radialGradient>
        <linearGradient id="pRim" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#7DD3FC"/>
          <stop offset="50%" stop-color="#38BDF8"/>
          <stop offset="100%" stop-color="#0EA5E9"/>
        </linearGradient>
      </defs>
      <ellipse cx="640" cy="310" rx="340" ry="240" fill="url(#pHalo)"/>
      <path d="M 356,506 L 356,220 Q 356,120 640,74 Q 924,120 924,220 L 924,506 Z" fill="#050608" fill-opacity="0.91" stroke="#1c2434" stroke-width="6"/>
      <path d="M 366,500 L 366,222 Q 366,130 640,86 Q 914,130 914,222 L 914,500 Z" fill="none" stroke="url(#pRim)" stroke-width="2.2"/>
      <circle cx="640" cy="144" r="24" fill="none" stroke="#38BDF8" stroke-opacity="0.62" stroke-width="1.6"/>
      <polygon points="640,128 654,154 626,154" fill="none" stroke="#FBBF24" stroke-width="1.5"/>
      <circle cx="640" cy="146" r="6.5" fill="none" stroke="#7DD3FC" stroke-width="1.2"/>
      <line x1="640" y1="128" x2="640" y2="154" stroke="#FBBF24" stroke-width="1.3"/>
      <polygon points="640,64 646,74 640,84 634,74" fill="#FBBF24"/>
      <rect x="346" y="502" width="588" height="8" rx="1.5" fill="#0D0F14" stroke="#38BDF8" stroke-opacity="0.58" stroke-width="1.2"/>
    </svg>"""
    im1.alpha_composite(render_svg(arch_svg, W, H))
    d1 = ImageDraw.Draw(im1)

    ey = "◆  CATHEDRAL OF MAGIC  //  EXPECTO PATRONUM  ◆"
    d1.text((W // 2 - d1.textlength(ey, font=f_mono_b) / 2, 198), ey, font=f_mono_b, fill=(*BRIGHT_BLUE, 255))
    t_str = "09:34"
    d1.text((W // 2 - d1.textlength(t_str, font=f_clock) / 2, 240), t_str, font=f_clock, fill=(*BLUE, 255))
    d1.rectangle([W // 2 - 92, 376, W // 2 - 12, 379], fill=(*BLUE, 255))
    d1.rectangle([W // 2 - 6, 376, W // 2 + 46, 379], fill=(*AMBER, 255))
    d1.rectangle([W // 2 + 52, 376, W // 2 + 76, 379], fill=(*EMERALD, 255))
    d1.rectangle([W // 2 + 82, 376, W // 2 + 96, 379], fill=(*CRIMSON, 255))
    dt = "SATURDAY  •  SEP 1, 1991"
    d1.text((W // 2 - d1.textlength(dt, font=f_mono_r) / 2, 398), dt, font=f_mono_r, fill=(*INK, 255))
    wt = "HOGWARTS GROUNDS  •  CLEAR STARLIGHT"
    d1.text((W // 2 - d1.textlength(wt, font=f_mono_b) / 2, 430), wt, font=f_mono_b, fill=(*AMBER, 255))

    d1.rounded_rectangle([W // 2 - 190, 548, W // 2 + 190, 596], radius=4, fill=(13, 15, 20, 245), outline=(*BLUE, 255), width=2)
    ph = "ALOHOMORA // PASSCODE"
    d1.text((W // 2 - d1.textlength(ph, font=f_mono_r) / 2, 563), ph, font=f_mono_r, fill=(*SLATE, 255))
    ft = "USER  •  LUMOS MAXIMA"
    d1.text((W // 2 - d1.textlength(ft, font=f_mono_b) / 2, 616), ft, font=f_mono_b, fill=(*SLATE, 230))
    im1.convert("RGB").save(ASSETS / "lockscreen-patronus-arch.webp", format="WEBP", quality=86, method=6)

    # 2. GreatHallAmber.qml over Plate 13 (Wizards & Legends — warm candlelight triptych, zero text collision)
    with Image.open(ASSETS / "preview-13-wizards-and-legends.webp") as bg:
        im2 = bg.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    im2.alpha_composite(Image.new("RGBA", (W, H), (5, 6, 8, 62)))
    d2 = ImageDraw.Draw(im2)

    cx0, cy0, cx1, cy1 = 62, 404, 504, 744
    d2.rounded_rectangle([cx0, cy0, cx1, cy1], radius=4, fill=(5, 6, 8, 238), outline=(42, 35, 24, 255), width=2)
    d2.rectangle([cx0, cy0, cx0 + 5, cy0 + 190], fill=(*AMBER, 255))
    d2.rectangle([cx0, cy0 + 190, cx0 + 5, cy0 + 286], fill=(*CRIMSON, 255))
    d2.rectangle([cx0, cy0 + 286, cx0 + 5, cy1], fill=(*CANDLE, 255))

    # Mini gothic candlelight crest
    crest_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44">
      <path d="M 22,3 Q 38,10 38,22 L 38,33 L 22,41 L 6,33 L 6,22 Q 6,10 22,3 Z" fill="#0D0F14" stroke="#FBBF24" stroke-width="1.8"/>
      <path d="M 11,29 L 22,36 L 33,29" fill="none" stroke="#DC2626" stroke-width="1.5"/>
      <rect x="19.5" y="19" width="5" height="11" fill="#E8ECF2"/>
      <path d="M 22,9 Q 26.5,15 22,19 Q 17.5,15 22,9 Z" fill="#FBBF24"/>
    </svg>"""
    im2.alpha_composite(render_svg(crest_svg, 44, 44), (cx0 + 24, cy0 + 22))
    d2 = ImageDraw.Draw(im2)

    d2.text((cx0 + 80, cy0 + 26), "THE GREAT HALL  //  CANDLELIGHT", font=f_mono_b, fill=(*AMBER, 255))
    d2.text((cx0 + 80, cy0 + 48), "CATHEDRAL OF MAGIC  •  HOGWARTS", font=f_mono_r, fill=(*BRIGHT_CRIMSON, 255))
    d2.text((cx0 + 26, cy0 + 84), "09:34", font=f_clock_sm, fill=(*AMBER, 255))
    d2.rectangle([cx0 + 26, cy0 + 174, cx0 + 146, cy0 + 177], fill=(*AMBER, 255))
    d2.rectangle([cx0 + 152, cy0 + 174, cx0 + 194, cy0 + 177], fill=(*CRIMSON, 255))
    d2.rectangle([cx0 + 200, cy0 + 174, cx0 + 224, cy0 + 177], fill=(*CANDLE, 255))
    d2.text((cx0 + 26, cy0 + 192), "SAT  •  1 SEP 1991", font=f_mono_r, fill=(*INK, 255))
    d2.text((cx0 + 26, cy0 + 216), "GREAT HALL  •  WARM CANDLELIGHT", font=f_mono_b, fill=(*CANDLE, 255))
    d2.rounded_rectangle([cx0 + 26, cy0 + 248, cx1 - 24, cy0 + 290], radius=4, fill=(13, 15, 20, 245), outline=(*AMBER, 255), width=2)
    d2.text((cx0 + 42, cy0 + 261), "SPEAK FRIEND // PASSCODE", font=f_mono_r, fill=(*SLATE, 255))
    d2.text((cx0 + 26, cy0 + 306), "USER  •  OMARCHY LOCKSCREEN EXPLORER", font=f_mono_b, fill=(*SLATE, 230))
    im2.convert("RGB").save(ASSETS / "lockscreen-great-hall-amber.webp", format="WEBP", quality=86, method=6)
    print("Rendered PatronusArch & GreatHallAmber PII-free lockscreen previews.")


def render_fastfetch_and_screensaver(mono_b: str, mono_r: str) -> None:
    """Render 100% PII-free Ghostty Fastfetch (`user@omarchy`) and Screensaver previews."""
    W, H = 1360, 620
    im = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle([16, 16, W - 16, H - 16], radius=8, fill=BG, outline=BLUE, width=2)
    draw.rectangle([18, 18, W - 18, 52], fill=PANEL)
    draw.ellipse([34, 29, 46, 41], fill=CRIMSON)
    draw.ellipse([56, 29, 68, 41], fill=AMBER)
    draw.ellipse([78, 29, 90, 41], fill=EMERALD)
    f_bar = ImageFont.truetype(mono_b, 14)
    f_art = ImageFont.truetype(mono_r, 17)
    f_key = ImageFont.truetype(mono_b, 17)
    f_val = ImageFont.truetype(mono_r, 17)
    draw.text((110, 27), "ghostty  //  user@omarchy:~ — fastfetch", font=f_bar, fill=SLATE)

    col_map = {"1": BLUE, "2": AMBER, "3": EMERALD, "4": CRIMSON, "5": INK, "6": SLATE}
    logo_lines = (REPO / "ascii" / "cathedral-of-magic.txt").read_text(encoding="utf-8").splitlines()
    y = 74
    for line in logo_lines:
        x = 42
        cur = INK
        i = 0
        while i < len(line):
            if line[i] == "$" and i + 1 < len(line) and line[i + 1] in col_map:
                cur = col_map[line[i + 1]]
                i += 2
                continue
            j = i
            while j < len(line) and not (line[j] == "$" and j + 1 < len(line) and line[j + 1] in col_map):
                j += 1
            seg = line[i:j]
            draw.text((x, y), seg, font=f_art, fill=cur)
            x += draw.textlength(seg, font=f_art)
            i = j
        y += 22

    rx = 520
    draw.text((rx, 84), "CATHEDRAL OF MAGIC", font=f_key, fill=BLUE)
    draw.text((rx + 206, 84), "//", font=f_val, fill=SLATE)
    draw.text((rx + 238, 84), "A HARRY POTTER THEME", font=f_key, fill=AMBER)
    draw.text((rx + 462, 84), "• LUMOS", font=f_key, fill=EMERALD)
    draw.rectangle([rx, 114, rx + 230, 117], fill=BLUE)
    draw.rectangle([rx + 230, 114, rx + 460, 117], fill=AMBER)
    draw.rectangle([rx + 460, 114, rx + 600, 117], fill=EMERALD)
    draw.rectangle([rx + 600, 114, rx + 700, 117], fill=CRIMSON)

    rows = [
        ("Wizard  ", "user@omarchy", BLUE),
        ("Realm   ", "Omarchy 4.6+ (Arch Linux x86_64)", INK),
        ("Kernel  ", "Linux 6.18-arch1-1", EMERALD),
        ("Uptime  ", "9 hours, 34 mins", AMBER),
        ("WM      ", "Hyprland (Wayland)", AMBER),
        ("Term    ", "Ghostty (CarbonOLED #050608)", EMERALD),
        ("Theme   ", "Cathedral of Magic (Dark)", BLUE),
        ("Cursors ", "ElderWand (24/32/48px + .hlc)", AMBER),
        ("Window  ", "2880×1800 @ 60 Hz OLED", EMERALD),
        ("Palette ", "#050608 • #38BDF8 • #FBBF24 • #10B981", CRIMSON),
    ]
    ry = 136
    for k, v, kc in rows:
        draw.text((rx, ry), k, font=f_key, fill=kc)
        draw.text((rx + 110, ry), v, font=f_val, fill=INK)
        ry += 32

    draw.line([(rx, ry + 14), (rx + 700, ry + 14)], fill=SLATE, width=1)
    palette_dots = [BG, CRIMSON, EMERALD, AMBER, BLUE, LAVENDER, DEEP_BLUE, INK]
    for idx, c in enumerate(palette_dots):
        draw.rectangle([rx + idx * 36, ry + 32, rx + idx * 36 + 24, ry + 56], fill=c, outline=RAISED, width=1)

    im.save(ASSETS / "fastfetch-preview.webp", format="WEBP", quality=88, method=6)

    # Screensaver Preview
    SW, SH = 1280, 620
    sim = Image.new("RGB", (SW, SH), OLED_BLACK)
    sd = ImageDraw.Draw(sim)
    sd.rounded_rectangle([16, 16, SW - 16, SH - 16], radius=6, fill=BG, outline=RAISED, width=2)
    f_sc = ImageFont.truetype(mono_r, 22)
    sc_lines = (REPO / "screensaver" / "cathedral-of-magic.txt").read_text(encoding="utf-8").splitlines()
    sy = 64
    for idx, line in enumerate(sc_lines):
        col = BLUE if idx in (1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14) else (AMBER if idx in (17, 18) else SLATE)
        tw = sd.textlength(line, font=f_sc)
        x_base = (SW - tw) / 2
        sd.text((x_base, sy), line, font=f_sc, fill=col)
        for token, tcol in [
            ("LUMOS", AMBER),
            ("NOX", BRIGHT_BLUE),
            ("#38BDF8", BLUE),
            ("#FBBF24", AMBER),
            ("#10B981", EMERALD),
            ("#DC2626", CRIMSON),
            ("#E8ECF2", INK),
            ("EXPECTO PATRONUM", BLUE),
        ]:
            if token in line:
                pos = line.find(token)
                px = x_base + sd.textlength(line[:pos], font=f_sc)
                sd.text((px, sy), token, font=f_sc, fill=tcol)
        sy += 26
    sim.save(ASSETS / "screensaver-preview.webp", format="WEBP", quality=88, method=6)
    print("Rendered PII-free Fastfetch (user@omarchy) and Screensaver previews.")


def main() -> int:
    gothic, _serif, mono_b, mono_r = load_fonts()
    render_hero_png()
    render_desktop_preview_png(mono_b, mono_r)
    render_launcher_menu_preview(mono_b, mono_r)
    render_lockscreen_mockups(gothic, mono_b, mono_r)
    render_fastfetch_and_screensaver(mono_b, mono_r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
