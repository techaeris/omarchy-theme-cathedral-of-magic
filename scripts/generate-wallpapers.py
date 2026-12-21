#!/usr/bin/env python3
"""Generate 16 native 2880x1800 (16:10) CarbonOLED stained-glass cathedral WebP
wallpapers for "Cathedral of Magic" (`cathedral-of-magic` — A Harry Potter Theme).

- Plates 01–11 (Solo Cathedral Windows — Alternating Split Layout):
  * Clean CarbonOLED black (#050608) outer canvas with no ghosted side windows.
  * Alternating left-aligned (odd plates) and right-aligned (even plates)
    gothic pointed-arch stained-glass lancets preserving 100% of each 1024x2048
    source image's exact 1:2 portrait ratio without cropping or distortion.
  * Balanced editorial nameplate placed in the open opposite half of the canvas:
    small "CATHEDRAL OF MAGIC" header + hue-matched accent rule + large
    character/subject title + subtitle/lore line.
- Plates 12–16 (Bonus Cathedral Wall Diptychs & Triptychs):
  * 2 or 3 complementary stained-glass lancets side-by-side with >=72px top
    Waybar safe clearance, hue-matched backlight halos, and engraved sills.

Source stained-glass artwork by @ItsDone2000 (never modified).
"""

from __future__ import annotations

import argparse
import math
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 2880, 1800
CARBON_OLED = (5, 6, 8)  # #050608


@dataclass(frozen=True)
class ArtSpec:
    key: str
    filename: str
    plate_slug: str
    nameplate: str
    subtitle: str
    primary_rgb: tuple[int, int, int]
    secondary_rgb: tuple[int, int, int]
    glow_strength: float = 0.56


ARTS: dict[str, ArtSpec] = {
    "patronus": ArtSpec(
        key="patronus",
        filename="HZ_6VIsXUAAIvSY.jpg",
        plate_slug="01-harry-potter-patronus",
        nameplate="HARRY POTTER",
        subtitle="EXPECTO PATRONUM",
        primary_rgb=(56, 189, 248),     # Patronus Sapphire #38BDF8
        secondary_rgb=(14, 165, 233),   # Deep Moonlight #0EA5E9
        glow_strength=0.60,
    ),
    "hogwarts": ArtSpec(
        key="hogwarts",
        filename="HZ_6VJUXwAAmn-S.jpg",
        plate_slug="02-hogwarts-and-hedwig",
        nameplate="HOGWARTS & HEDWIG",
        subtitle="THE GREAT LAKE",
        primary_rgb=(56, 189, 248),     # Moonlight Sapphire
        secondary_rgb=(251, 191, 36),   # Harvest Moon Gold #FBBF24
        glow_strength=0.58,
    ),
    "dumbledore": ArtSpec(
        key="dumbledore",
        filename="HZ_6VJWXMAAVquN.jpg",
        plate_slug="03-dumbledore-and-fawkes",
        nameplate="DUMBLEDORE & FAWKES",
        subtitle="ORDER OF THE PHOENIX",
        primary_rgb=(220, 38, 38),      # Fawkes Crimson #DC2626
        secondary_rgb=(251, 191, 36),   # Phoenix Gold #FBBF24
        glow_strength=0.60,
    ),
    "hermione": ArtSpec(
        key="hermione",
        filename="HZ_6WNIWsAA7SbP.jpg",
        plate_slug="04-hermione-granger-time-turner",
        nameplate="HERMIONE GRANGER",
        subtitle="THE TIME-TURNER",
        primary_rgb=(251, 191, 36),     # Time-Turner Gold #FBBF24
        secondary_rgb=(217, 119, 6),    # Warm Gryffindor Amber
        glow_strength=0.56,
    ),
    "quidditch": ArtSpec(
        key="quidditch",
        filename="HZ_6Vv9XcAAWkgQ.jpg",
        plate_slug="05-harry-potter-golden-snitch",
        nameplate="HARRY POTTER",
        subtitle="THE GOLDEN SNITCH",
        primary_rgb=(239, 68, 68),      # Quidditch Crimson #EF4444
        secondary_rgb=(251, 191, 36),   # Snitch Gold #FBBF24
        glow_strength=0.58,
    ),
    "hagrid": ArtSpec(
        key="hagrid",
        filename="HZ_6Vo2WAAEQ3zV.jpg",
        plate_slug="06-rubeus-hagrid",
        nameplate="RUBEUS HAGRID",
        subtitle="KEEPER OF KEYS & GROUNDS",
        primary_rgb=(245, 158, 11),     # Lantern Amber #F59E0B
        secondary_rgb=(251, 191, 36),   # Warm Candlelight Gold
        glow_strength=0.56,
    ),
    "express": ArtSpec(
        key="express",
        filename="HZ_6WFKXwAIPknz.jpg",
        plate_slug="07-hogwarts-express",
        nameplate="HOGWARTS EXPRESS",
        subtitle="PLATFORM NINE & THREE-QUARTERS",
        primary_rgb=(245, 158, 11),     # Autumn Highland Amber
        secondary_rgb=(220, 38, 38),    # Scarlet Steam Crimson
        glow_strength=0.58,
    ),
    "luna": ArtSpec(
        key="luna",
        filename="HZ_6VreW4AAvYF8.jpg",
        plate_slug="08-luna-lovegood-thestral",
        nameplate="LUNA LOVEGOOD",
        subtitle="THE THESTRAL",
        primary_rgb=(56, 189, 248),     # Starlight Sapphire
        secondary_rgb=(167, 139, 250),  # Astral Lavender #A78BFA
        glow_strength=0.60,
    ),
    "sirius": ArtSpec(
        key="sirius",
        filename="HZ_6VqEXIAAC9j-.jpg",
        plate_slug="09-sirius-black-padfoot",
        nameplate="SIRIUS BLACK",
        subtitle="PADFOOT • AZKABAN",
        primary_rgb=(56, 189, 248),     # Azkaban Moonlight Blue
        secondary_rgb=(148, 163, 184),  # Shattered Silver Slate
        glow_strength=0.55,
    ),
    "basilisk": ArtSpec(
        key="basilisk",
        filename="HZ_6VIrXsAAKMdl.jpg",
        plate_slug="10-the-basilisk-chamber-of-secrets",
        nameplate="THE BASILISK",
        subtitle="CHAMBER OF SECRETS",
        primary_rgb=(16, 185, 129),     # Basilisk Emerald #10B981
        secondary_rgb=(220, 38, 38),    # Sword & Fawkes Crimson
        glow_strength=0.60,
    ),
    "voldemort": ArtSpec(
        key="voldemort",
        filename="HZ_6WMAXwAA_5wB.jpg",
        plate_slug="11-lord-voldemort-dark-mark",
        nameplate="LORD VOLDEMORT",
        subtitle="THE DARK MARK",
        primary_rgb=(16, 185, 129),     # Slytherin Emerald #10B981
        secondary_rgb=(34, 197, 94),    # Venom Green #22C55E
        glow_strength=0.62,
    ),
    # ── New Expansion Plates (17–23) from Potter/new images/ ─────────────────
    "hedwig_letter": ArtSpec(
        key="hedwig_letter",
        filename="new images/HaAqWymXEAAZ_2T.jpg",
        plate_slug="17-hedwig-hogwarts-letter",
        nameplate="HEDWIG",
        subtitle="THE HOGWARTS LETTER",
        primary_rgb=(56, 189, 248),     # Starlight Sapphire #38BDF8
        secondary_rgb=(251, 191, 36),   # Crescent Moon Gold #FBBF24
        glow_strength=0.60,
    ),
    "dobby": ArtSpec(
        key="dobby",
        filename="new images/HaAqXaOWQAE4BQF.jpg",
        plate_slug="18-dobby-the-free-elf",
        nameplate="DOBBY",
        subtitle="A FREE ELF",
        primary_rgb=(251, 191, 36),     # Warm Key & Parchment Gold #FBBF24
        secondary_rgb=(16, 185, 129),   # Emerald Eyes #10B981
        glow_strength=0.58,
    ),
    "luna_hare": ArtSpec(
        key="luna_hare",
        filename="new images/HaAqYa9X0AAaoqy.jpg",
        plate_slug="19-luna-lovegood-hare-patronus",
        nameplate="LUNA LOVEGOOD",
        subtitle="SPECTRESPECS & HARE PATRONUS",
        primary_rgb=(56, 189, 248),     # Hare Patronus Blue #38BDF8
        secondary_rgb=(244, 114, 182),  # Spectrespecs Rose #F472B6
        glow_strength=0.58,
    ),
    "burrow": ArtSpec(
        key="burrow",
        filename="new images/HaAqYbpWMAANQ9E.jpg",
        plate_slug="20-the-burrow",
        nameplate="THE BURROW",
        subtitle="HOME OF THE WEASLEYS",
        primary_rgb=(245, 158, 11),     # Golden Wheat & Sunset Amber #F59E0B
        secondary_rgb=(239, 68, 68),    # Sunset Hearth Crimson #EF4444
        glow_strength=0.58,
    ),
    "hogsmeade": ArtSpec(
        key="hogsmeade",
        filename="new images/HaAqYW3XcAA5AAw.jpg",
        plate_slug="21-winter-in-hogsmeade",
        nameplate="HOGSMEADE",
        subtitle="WINTER WITH THE GOLDEN TRIO",
        primary_rgb=(56, 189, 248),     # Winter Night Sapphire #38BDF8
        secondary_rgb=(251, 191, 36),   # Shopfront Lantern Gold #FBBF24
        glow_strength=0.58,
    ),
    "ford_anglia": ArtSpec(
        key="ford_anglia",
        filename="new images/HaAqYZpXAAAub-L.jpg",
        plate_slug="22-flying-ford-anglia",
        nameplate="THE FORD ANGLIA",
        subtitle="ABOVE THE HOGWARTS EXPRESS",
        primary_rgb=(56, 189, 248),     # Midnight Starlight Blue #38BDF8
        secondary_rgb=(251, 191, 36),   # Crescent Moon Gold #FBBF24
        glow_strength=0.60,
    ),
    "yule_ball": ArtSpec(
        key="yule_ball",
        filename="new images/HaAqZHoXgAAsZ-T.jpg",
        plate_slug="23-hermione-yule-ball",
        nameplate="HERMIONE GRANGER",
        subtitle="THE YULE BALL",
        primary_rgb=(236, 72, 153),     # Yule Ball Rose #EC4899
        secondary_rgb=(56, 189, 248),   # Crystal Snowflake Ice Blue #38BDF8
        glow_strength=0.58,
    ),
}

SOLO_PLATES: list[tuple[int, str]] = [
    (1, "patronus"),
    (2, "hogwarts"),
    (3, "dumbledore"),
    (4, "hermione"),
    (5, "quidditch"),
    (6, "hagrid"),
    (7, "express"),
    (8, "luna"),
    (9, "sirius"),
    (10, "basilisk"),
    (11, "voldemort"),
    (17, "hedwig_letter"),
    (18, "dobby"),
    (19, "luna_hare"),
    (20, "burrow"),
    (21, "hogsmeade"),
    (22, "ford_anglia"),
    (23, "yule_ball"),
]

ROMAN_MAP: dict[int, str] = {
    1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII",
    9: "IX", 10: "X", 11: "XI", 17: "XVII", 18: "XVIII", 19: "XIX", 20: "XX",
    21: "XXI", 22: "XXII", 23: "XXIII",
}

COLLAGES = [
    {
        "num": 12,
        "slug": "12-light-and-dark",
        "title": "LIGHT & DARK",
        "subtitle": "PATRONUS SAPPHIRE  •  DARK MARK EMERALD",
        "keys": ["patronus", "voldemort"],
    },
    {
        "num": 13,
        "slug": "13-wizards-and-legends",
        "title": "WIZARDS & LEGENDS",
        "subtitle": "THE BOY WHO LIVED  •  THE HEADMASTER  •  THE BRIGHTEST WITCH",
        "keys": ["quidditch", "dumbledore", "hermione"],
    },
    {
        "num": 14,
        "slug": "14-guardians-and-creatures",
        "title": "GUARDIANS & CREATURES",
        "subtitle": "THE THESTRAL  •  PADFOOT OF AZKABAN  •  THE BASILISK",
        "keys": ["luna", "sirius", "basilisk"],
    },
    {
        "num": 15,
        "slug": "15-the-journey-to-hogwarts",
        "title": "THE JOURNEY TO HOGWARTS",
        "subtitle": "HOGWARTS EXPRESS  •  THE GREAT LAKE  •  KEEPER OF KEYS",
        "keys": ["express", "hogwarts", "hagrid"],
    },
    {
        "num": 16,
        "slug": "16-phoenix-and-serpent",
        "title": "PHOENIX & SERPENT",
        "subtitle": "ORDER OF THE PHOENIX  •  CHAMBER OF SECRETS",
        "keys": ["dumbledore", "basilisk"],
    },
    {
        "num": 24,
        "slug": "24-winter-at-hogwarts",
        "title": "WINTER AT HOGWARTS",
        "subtitle": "HOGSMEADE VILLAGE  •  THE HOGWARTS LETTER  •  THE YULE BALL",
        "keys": ["hogsmeade", "hedwig_letter", "yule_ball"],
    },
    {
        "num": 25,
        "slug": "25-flights-of-magic",
        "title": "FLIGHTS OF MAGIC",
        "subtitle": "THE BURROW  •  THE FORD ANGLIA  •  HOGWARTS EXPRESS",
        "keys": ["burrow", "ford_anglia", "express"],
    },
    {
        "num": 26,
        "slug": "26-wonder-and-freedom",
        "title": "WONDER & FREEDOM",
        "subtitle": "DOBBY THE FREE ELF  •  LUNA & HARE PATRONUS",
        "keys": ["dobby", "luna_hare"],
    },
]


def rgb_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def mix_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(round(a[0] * (1.0 - t) + b[0] * t)),
        int(round(a[1] * (1.0 - t) + b[1] * t)),
        int(round(a[2] * (1.0 - t) + b[2] * t)),
    )


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def build_base_obsidian_wall(
    window_centers: list[tuple[float, float, float, float, ArtSpec]],
    is_solo: bool = False,
) -> Image.Image:
    """Create a clean CarbonOLED black (#050608) obsidian stone wall with soft
    hue-matched backlight halos localized around each stained-glass lancet,
    fading seamlessly into pure #050608 across the open canvas."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Pure CarbonOLED Black (#050608) base
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    canvas[:, :, 0] = CARBON_OLED[0]
    canvas[:, :, 1] = CARBON_OLED[1]
    canvas[:, :, 2] = CARBON_OLED[2]

    # Fine carved stone grain (only subtly illuminated within the backlight halo)
    rng = np.random.default_rng(1997)
    noise_small = rng.normal(0.0, 1.0, (H // 4, W // 4)).astype(np.float32)
    noise_img = Image.fromarray(np.clip((noise_small * 28 + 128), 0, 255).astype(np.uint8), mode="L")
    noise_img = noise_img.resize((W, H), Image.Resampling.BILINEAR)
    stone_tex = (np.asarray(noise_img, dtype=np.float32) - 128.0) / 128.0

    # Subtle ashlar mortar courses near illuminated stone reveal
    mortar = np.zeros((H, W), dtype=np.float32)
    course_h = 90
    mortar[(np.arange(H) % course_h) < 2, :] = -0.28
    for row_idx in range(H // course_h + 1):
        y0 = row_idx * course_h
        y1 = min(H, y0 + course_h)
        offset = 120 if (row_idx % 2 == 1) else 0
        for x_m in range(offset, W, 240):
            mortar[y0:y1, x_m : min(W, x_m + 2)] = -0.24

    total_illum = np.zeros((H, W), dtype=np.float32)

    for cx, cy, win_w, win_h, spec in window_centers:
        # Tighter horizontal falloff on solo split plates so the open text half stays clean #050608
        rx = win_w * (0.86 if is_solo else 0.90)
        ry = win_h * 0.60
        dx = (xx - cx) / rx
        dy = (yy - cy) / ry
        dist2 = dx * dx + dy * dy

        tight = np.exp(-dist2 * 2.05)
        broad = np.exp(-dist2 * 0.72)

        # Keep top & bottom outer edges clean CarbonOLED
        edge_y = np.clip(1.0 - np.maximum(0.0, np.abs(yy - H / 2.0) / (H * 0.495) - 0.72) / 0.28, 0.0, 1.0)
        if is_solo:
            # Localized radial halo around the offset window; decays smoothly to 0 in open half
            falloff = (edge_y ** 1.25) * np.exp(-np.maximum(0.0, np.abs(dx) - 0.75) ** 2 * 1.15)
        else:
            edge_x = np.clip(1.0 - np.maximum(0.0, np.abs(xx - W / 2.0) / (W * 0.495) - 0.65) / 0.35, 0.0, 1.0)
            falloff = (edge_x * edge_y) ** 1.3

        v_blend = np.clip((yy - (cy - win_h * 0.5)) / max(1.0, win_h), 0.0, 1.0)
        c1 = np.array(spec.primary_rgb, dtype=np.float32)
        c2 = np.array(spec.secondary_rgb, dtype=np.float32)

        glow = (tight * 0.34 + broad * 0.14) * spec.glow_strength * falloff
        total_illum += glow

        for ch in range(3):
            col_ch = c2[ch] * (1.0 - v_blend) * 0.45 + c1[ch] * (0.55 + 0.45 * v_blend)
            canvas[:, :, ch] += glow * col_ch

    # Subtle carved obsidian stone surface strictly where halo light lands
    stone_lift = np.array([7.5, 9.0, 13.0], dtype=np.float32)
    stone_mod = np.clip(1.0 + stone_tex * 0.20 + mortar, 0.50, 1.30)
    illum_clamped = np.clip(total_illum * 1.45, 0.0, 1.0)
    for ch in range(3):
        canvas[:, :, ch] += illum_clamped * stone_lift[ch] * stone_mod

    arr = np.clip(canvas, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def gothic_arch_svg(windows: list[dict]) -> str:
    """Build crisp vector SVG overlay for gothic pointed-arch lancet frames,
    carved stone arch bevels, stained-glass tympanum tracery, lead-came borders,
    and carved stone sills. (Clean outer background — no ghosted side outlines.)"""
    defs: list[str] = []
    layers: list[str] = []

    for idx, win in enumerate(windows):
        x0 = win["x"]
        y_art = win["y_art"]
        aw = win["art_w"]
        ah = win["art_h"]
        arch_h = win["arch_h"]
        spec: ArtSpec = win["spec"]

        x1 = x0 + aw
        cx = x0 + aw / 2.0
        y_bot = y_art + ah
        y_apex = y_art - arch_h

        c_pri = rgb_hex(spec.primary_rgb)
        c_sec = rgb_hex(spec.secondary_rgb)
        c_dark1 = rgb_hex(mix_rgb(spec.primary_rgb, CARBON_OLED, 0.70))
        c_dark2 = rgb_hex(mix_rgb(spec.secondary_rgb, CARBON_OLED, 0.64))
        c_bright = rgb_hex(mix_rgb(spec.primary_rgb, (255, 255, 255), 0.35))

        defs.append(
            f'    <radialGradient id="tympGlow{idx}" cx="50%" cy="62%" r="60%">\n'
            f'      <stop offset="0%" stop-color="{c_bright}" stop-opacity="0.92"/>\n'
            f'      <stop offset="38%" stop-color="{c_pri}" stop-opacity="0.72"/>\n'
            f'      <stop offset="76%" stop-color="{c_sec}" stop-opacity="0.48"/>\n'
            f'      <stop offset="100%" stop-color="{c_dark1}" stop-opacity="0.88"/>\n'
            f'    </radialGradient>\n'
            f'    <linearGradient id="stoneBevel{idx}" x1="0%" y1="0%" x2="100%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="#222838"/>\n'
            f'      <stop offset="45%" stop-color="#11151f"/>\n'
            f'      <stop offset="100%" stop-color="#07090e"/>\n'
            f'    </linearGradient>\n'
            f'    <linearGradient id="rimHighlight{idx}" x1="0%" y1="0%" x2="0%" y2="100%">\n'
            f'      <stop offset="0%" stop-color="{c_bright}" stop-opacity="0.78"/>\n'
            f'      <stop offset="45%" stop-color="{c_pri}" stop-opacity="0.46"/>\n'
            f'      <stop offset="100%" stop-color="{c_sec}" stop-opacity="0.34"/>\n'
            f'    </linearGradient>'
        )

        def arch_path(m: float, bot_ext: float = 0.0) -> str:
            lx = x0 - m
            rx = x1 + m
            ty = y_apex - m * 1.25
            sy = y_art + 2.0
            by = y_bot + m * 0.55 + bot_ext
            ctrl_y = ty + (sy - ty) * 0.34
            return (
                f"M {lx:.1f},{by:.1f} L {lx:.1f},{sy:.1f} "
                f"Q {lx:.1f},{ctrl_y:.1f} {cx:.1f},{ty:.1f} "
                f"Q {rx:.1f},{ctrl_y:.1f} {rx:.1f},{sy:.1f} "
                f"L {rx:.1f},{by:.1f} Z"
            )

        tymp_ctrl_y = y_apex + arch_h * 0.34
        tymp_d = (
            f"M {x0:.1f},{y_art:.1f} "
            f"Q {x0:.1f},{tymp_ctrl_y:.1f} {cx:.1f},{y_apex:.1f} "
            f"Q {x1:.1f},{tymp_ctrl_y:.1f} {x1:.1f},{y_art:.1f} Z"
        )
        defs.append(f'    <clipPath id="tympClip{idx}"><path d="{tymp_d}"/></clipPath>')

        outer_recess = arch_path(36.0, bot_ext=10.0)
        mid_stone = arch_path(24.0, bot_ext=4.0)
        inner_stone = arch_path(13.0, bot_ext=0.0)
        lead_frame = arch_path(4.0, bot_ext=0.0)

        rose_cy = y_art - arch_h * 0.43
        rose_r = min(aw * 0.145, arch_h * 0.34)
        sub_r = rose_r * 0.46
        side_cx_l = cx - aw * 0.255
        side_cx_r = cx + aw * 0.255
        side_cy = y_art - arch_h * 0.22
        side_r = rose_r * 0.52

        rays = []
        for deg in range(-75, 90, 15):
            rad = math.radians(deg - 90)
            rx2 = cx + math.cos(rad) * (aw * 0.65)
            ry2 = y_art + math.sin(rad) * (arch_h * 1.15)
            rays.append(f'<line x1="{cx:.1f}" y1="{rose_cy:.1f}" x2="{rx2:.1f}" y2="{ry2:.1f}" stroke="#080a0f" stroke-width="3.0"/>')

        petals = []
        for p_ang in (0, 90, 180, 270):
            pr = math.radians(p_ang)
            px = cx + math.cos(pr) * (rose_r * 0.52)
            py = rose_cy + math.sin(pr) * (rose_r * 0.52)
            petals.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{sub_r:.1f}" '
                f'fill="{c_sec}" fill-opacity="0.34" stroke="#090b10" stroke-width="3.4"/>'
            )

        sill_x0 = x0 - 44.0
        sill_w = aw + 88.0
        sill_y0 = y_bot + 5.0
        apex_y = y_apex - 44.0

        layers.append(
            f'  <g id="window_{idx}">\n'
            f'    <path d="{outer_recess}" fill="none" stroke="#030406" stroke-width="18"/>\n'
            f'    <path d="{outer_recess}" fill="none" stroke="url(#stoneBevel{idx})" stroke-width="10"/>\n'
            f'    <path d="{outer_recess}" fill="none" stroke="#283044" stroke-opacity="0.45" stroke-width="1.5"/>\n'
            f'    <path d="{mid_stone}" fill="none" stroke="#080a10" stroke-width="14"/>\n'
            f'    <path d="{mid_stone}" fill="none" stroke="#1b2130" stroke-width="5.5"/>\n'
            f'    <path d="{mid_stone}" fill="none" stroke="url(#rimHighlight{idx})" stroke-width="1.6"/>\n'
            f'    <path d="{inner_stone}" fill="none" stroke="#0b0e15" stroke-width="10"/>\n'
            f'    <path d="{inner_stone}" fill="none" stroke="#262e40" stroke-opacity="0.65" stroke-width="1.4"/>\n'
            f'    <g clip-path="url(#tympClip{idx})">\n'
            f'      <path d="{tymp_d}" fill="{c_dark2}"/>\n'
            f'      <path d="{tymp_d}" fill="url(#tympGlow{idx})"/>\n'
            f'      {"".join(rays)}\n'
            f'      <circle cx="{side_cx_l:.1f}" cy="{side_cy:.1f}" r="{side_r:.1f}" fill="{c_pri}" fill-opacity="0.42" stroke="#07090d" stroke-width="4.2"/>\n'
            f'      <circle cx="{side_cx_l:.1f}" cy="{side_cy:.1f}" r="{side_r * 0.45:.1f}" fill="{c_bright}" fill-opacity="0.55" stroke="#07090d" stroke-width="2.2"/>\n'
            f'      <circle cx="{side_cx_r:.1f}" cy="{side_cy:.1f}" r="{side_r:.1f}" fill="{c_pri}" fill-opacity="0.42" stroke="#07090d" stroke-width="4.2"/>\n'
            f'      <circle cx="{side_cx_r:.1f}" cy="{side_cy:.1f}" r="{side_r * 0.45:.1f}" fill="{c_bright}" fill-opacity="0.55" stroke="#07090d" stroke-width="2.2"/>\n'
            f'      <circle cx="{cx:.1f}" cy="{rose_cy:.1f}" r="{rose_r + 4:.1f}" fill="#080a0f"/>\n'
            f'      <circle cx="{cx:.1f}" cy="{rose_cy:.1f}" r="{rose_r:.1f}" fill="{c_dark1}" stroke="{c_bright}" stroke-opacity="0.62" stroke-width="1.6"/>\n'
            f'      {"".join(petals)}\n'
            f'      <circle cx="{cx:.1f}" cy="{rose_cy:.1f}" r="{rose_r * 0.25:.1f}" fill="{c_bright}" fill-opacity="0.88" stroke="#080a0f" stroke-width="2.6"/>\n'
            f'      <path d="M {x0 + 18:.1f},{y_art:.1f} Q {x0 + 18:.1f},{tymp_ctrl_y + 10:.1f} {cx:.1f},{y_apex + 22:.1f} Q {x1 - 18:.1f},{tymp_ctrl_y + 10:.1f} {x1 - 18:.1f},{y_art:.1f}" fill="none" stroke="#080a0f" stroke-width="4.5"/>\n'
            f'      <path d="M {x0 + 18:.1f},{y_art:.1f} Q {x0 + 18:.1f},{tymp_ctrl_y + 10:.1f} {cx:.1f},{y_apex + 22:.1f} Q {x1 - 18:.1f},{tymp_ctrl_y + 10:.1f} {x1 - 18:.1f},{y_art:.1f}" fill="none" stroke="{c_bright}" stroke-opacity="0.32" stroke-width="1.1"/>\n'
            f'    </g>\n'
            f'    <rect x="{x0 - 6:.1f}" y="{y_art - 5:.1f}" width="{aw + 12:.1f}" height="10" fill="#07090d" stroke="#222a3a" stroke-width="1.2"/>\n'
            f'    <line x1="{x0:.1f}" y1="{y_art:.1f}" x2="{x1:.1f}" y2="{y_art:.1f}" stroke="{c_pri}" stroke-opacity="0.45" stroke-width="1.2"/>\n'
            f'    <path d="{lead_frame}" fill="none" stroke="#07090d" stroke-width="8.5"/>\n'
            f'    <path d="{lead_frame}" fill="none" stroke="#263042" stroke-opacity="0.72" stroke-width="1.3"/>\n'
            f'    <rect x="{x0:.1f}" y="{y_art:.1f}" width="{aw:.1f}" height="{ah:.1f}" fill="none" stroke="#07090d" stroke-width="5.5"/>\n'
            f'    <rect x="{x0:.1f}" y="{y_art:.1f}" width="{aw:.1f}" height="{ah:.1f}" fill="none" stroke="{c_pri}" stroke-opacity="0.32" stroke-width="1.1"/>\n'
            f'    <polygon points="{cx:.1f},{apex_y - 15:.1f} {cx + 10:.1f},{apex_y:.1f} {cx:.1f},{apex_y + 15:.1f} {cx - 10:.1f},{apex_y:.1f}" fill="#141924" stroke="{c_pri}" stroke-opacity="0.72" stroke-width="1.5"/>\n'
            f'    <circle cx="{cx:.1f}" cy="{apex_y:.1f}" r="3.2" fill="{c_bright}" fill-opacity="0.88"/>\n'
            f'    <rect x="{sill_x0 + 10:.1f}" y="{sill_y0:.1f}" width="{sill_w - 20:.1f}" height="10" rx="1.5" fill="#131824" stroke="#273045" stroke-width="1.2"/>\n'
            f'    <rect x="{sill_x0:.1f}" y="{sill_y0 + 10:.1f}" width="{sill_w:.1f}" height="12" rx="2" fill="#0b0e15" stroke="#1e2536" stroke-width="1.3"/>\n'
            f'    <line x1="{sill_x0 + 14:.1f}" y1="{sill_y0 + 1:.1f}" x2="{sill_x0 + sill_w - 14:.1f}" y2="{sill_y0 + 1:.1f}" stroke="{c_pri}" stroke-opacity="0.52" stroke-width="1.4"/>\n'
            f'  </g>'
        )

    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
        f'  <defs>\n' + "\n".join(defs) + "\n  </defs>\n"
        + "\n".join(layers)
        + "\n</svg>\n"
    )


def render_svg_layer(svg_text: str, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "cathedral.svg"
    png_path = tmp_dir / "cathedral.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


def tracked_text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: float) -> float:
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    center_x: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 3.0,
) -> float:
    widths = [draw.textlength(ch, font=font) for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = center_x - total_w / 2.0
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking
    return total_w


def draw_solo_editorial_nameplate(
    img: Image.Image,
    cx: float,
    cy: float,
    max_width: float,
    spec: ArtSpec,
    plate_numeral: str,
    font_paths: dict[str, str],
) -> None:
    """Draw the balanced editorial nameplate block in the open opposite half of
    a solo plate:
      - Small theme header: CATHEDRAL OF MAGIC
      - Thin accent rule in the window's dominant glass hue with central diamond
      - Large character/subject title (auto-scaled cleanly to fit max_width)
      - Subtitle / lore line below
    """
    draw = ImageDraw.Draw(img)
    pri = spec.primary_rgb
    sec = spec.secondary_rgb
    bright_pri = mix_rgb(pri, (255, 255, 255), 0.35)

    f_hdr = ImageFont.truetype(font_paths["gothic"], 24)
    f_sub = ImageFont.truetype(font_paths["serif"], 34)
    f_plate = ImageFont.truetype(font_paths["mono"], 15)

    # Auto-size large character/subject title so long titles (e.g., DUMBLEDORE & FAWKES) fit luxuriously
    title_size = 76
    title_tracking = 7.5
    f_title = ImageFont.truetype(font_paths["gothic"], title_size)
    while title_size > 46 and tracked_text_width(draw, spec.nameplate, f_title, title_tracking) > max_width:
        title_size -= 2
        title_tracking = max(4.5, title_tracking - 0.35)
        f_title = ImageFont.truetype(font_paths["gothic"], title_size)

    # Subtle radial backlight breath behind the editorial typography (keeps outer area pure #050608)
    title_w = tracked_text_width(draw, spec.nameplate, f_title, title_tracking)

    # Vertical block layout centered optically around cy
    hdr_y = cy - 118
    rule_y = cy - 68
    title_y = cy - 34
    sub_y = cy + title_size * 0.92 + 12
    foot_rule_y = sub_y + 68
    plate_y = foot_rule_y + 20

    # 1. Small theme header above
    draw_tracked_text(
        draw,
        cx,
        hdr_y,
        "CATHEDRAL OF MAGIC",
        f_hdr,
        (*bright_pri, 225),
        tracking=8.0,
    )

    # 2. Thin accent rule in window's dominant glass hue with gothic diamond center
    rule_half = min(max(title_w * 0.34, 170), 340)
    # Tapered gradient-like multi-segment hairline
    draw.line([(cx - rule_half, rule_y), (cx - 18, rule_y)], fill=(*pri, 185), width=2)
    draw.line([(cx + 18, rule_y), (cx + rule_half, rule_y)], fill=(*pri, 185), width=2)
    draw.line([(cx - rule_half - 56, rule_y), (cx - rule_half, rule_y)], fill=(*pri, 65), width=1)
    draw.line([(cx + rule_half, rule_y), (cx + rule_half + 56, rule_y)], fill=(*pri, 65), width=1)
    # Central stained-glass diamond ornament
    draw.polygon(
        [(cx, rule_y - 6), (cx + 6, rule_y), (cx, rule_y + 6), (cx - 6, rule_y)],
        fill=(*sec, 230),
        outline=(*bright_pri, 240),
    )

    # 3. Large character / subject title (subtle hue-tinted drop shadow + Frosted Parchment ink)
    draw_tracked_text(
        draw,
        cx,
        title_y + 3,
        spec.nameplate,
        f_title,
        (*pri, 48),
        tracking=title_tracking,
    )
    draw_tracked_text(
        draw,
        cx,
        title_y,
        spec.nameplate,
        f_title,
        (236, 240, 246, 248),
        tracking=title_tracking,
    )

    # 4. Subtitle / lore line below
    draw_tracked_text(
        draw,
        cx,
        sub_y,
        spec.subtitle,
        f_sub,
        (170, 180, 200, 232),
        tracking=5.5,
    )

    # 5. Quiet architectural closing rule + Roman plate numeral
    bot_half = 88
    draw.line([(cx - bot_half, foot_rule_y), (cx + bot_half, foot_rule_y)], fill=(38, 46, 64, 210), width=1)
    draw_tracked_text(
        draw,
        cx,
        plate_y,
        f"PLATE {plate_numeral}  •  STAINED GLASS EDITION",
        f_plate,
        (112, 122, 144, 185),
        tracking=3.4,
    )


def draw_engraved_nameplate(
    img: Image.Image,
    cx: float,
    top_y: float,
    plate_w: float,
    title: str,
    subtitle: str,
    accent_rgb: tuple[int, int, int],
    f_title: ImageFont.FreeTypeFont,
    f_sub: ImageFont.FreeTypeFont,
) -> None:
    """Compact engraved stone nameplate beneath each window in diptych/triptych plates."""
    draw = ImageDraw.Draw(img)
    pad_h = 62
    x0 = cx - plate_w / 2.0
    x1 = cx + plate_w / 2.0
    y0 = top_y
    y1 = top_y + pad_h

    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=4,
        fill=(9, 11, 16, 224),
        outline=(28, 35, 50, 220),
        width=1,
    )
    draw.line([(x0 + 22, y0 + 1), (x1 - 22, y0 + 1)], fill=(*accent_rgb, 155), width=1)
    for rx, ry in [(x0 + 10, (y0 + y1) / 2), (x1 - 10, (y0 + y1) / 2)]:
        draw.polygon(
            [(rx, ry - 4), (rx + 4, ry), (rx, ry + 4), (rx - 4, ry)],
            fill=(*accent_rgb, 175),
        )

    draw_tracked_text(draw, cx, y0 + 11, title, f_title, (232, 236, 242, 242), tracking=2.6)
    draw_tracked_text(draw, cx, y0 + 38, subtitle, f_sub, (134, 145, 168, 225), tracking=1.8)


def compose_plate(
    source_dir: Path,
    specs: list[ArtSpec],
    out_path: Path,
    preview_path: Path | None,
    tmp_dir: Path,
    fonts: dict[str, ImageFont.FreeTypeFont],
    font_paths: dict[str, str],
    solo_index: int | None = None,
    collage_title: str | None = None,
    collage_subtitle: str | None = None,
) -> None:
    count = len(specs)
    windows: list[dict] = []
    is_solo = (count == 1)

    if is_solo:
        # Alternating split layout: odd plates (1,3,5,7,9,11) -> left-aligned,
        # even plates (2,4,6,8,10) -> right-aligned, with generous outer margin & Waybar clearance
        assert solo_index is not None
        align_left = (solo_index % 2 == 1)
        art_h = 1320
        art_w = art_h // 2  # 660 exact 1:2 portrait ratio
        arch_h = 180
        y_art = 336  # y_apex = 156, keystone top = 97px (plenty of Waybar clearance)
        side_margin = 310
        x0 = float(side_margin) if align_left else float(W - side_margin - art_w)
        windows.append({"x": x0, "y_art": y_art, "art_w": art_w, "art_h": art_h, "arch_h": arch_h, "spec": specs[0]})
    elif count == 2:
        # Diptych with >=72px top Waybar clearance for header & arches
        art_h = 1180
        art_w = art_h // 2  # 590 exact 1:2
        arch_h = 158
        gap = 224
        total_w = 2 * art_w + gap
        start_x = (W - total_w) / 2.0
        y_art = 368  # y_apex = 210, keystone top = 151px (cleanly below header at y=74..128)
        for i, sp in enumerate(specs):
            windows.append({
                "x": start_x + i * (art_w + gap),
                "y_art": y_art,
                "art_w": art_w,
                "art_h": art_h,
                "arch_h": arch_h,
                "spec": sp,
            })
    else:
        # Triptych with >=72px top Waybar clearance for header & arches
        art_h = 1136
        art_w = art_h // 2  # 568 exact 1:2
        gap = 156
        total_w = 3 * art_w + 2 * gap
        start_x = (W - total_w) / 2.0
        for i, sp in enumerate(specs):
            is_center = (i == 1)
            arch_h = 158 if is_center else 140
            y_art = 382 if is_center else 396  # center y_apex=224, keystone top=165px
            windows.append({
                "x": start_x + i * (art_w + gap),
                "y_art": y_art,
                "art_w": art_w,
                "art_h": art_h,
                "arch_h": arch_h,
                "spec": sp,
            })

    # 1. Build clean CarbonOLED (#050608) obsidian wall + localized hue-matched backlight halos
    halo_specs = [
        (
            w["x"] + w["art_w"] / 2.0,
            w["y_art"] + w["art_h"] * 0.45,
            w["art_w"],
            w["art_h"] + w["arch_h"],
            w["spec"],
        )
        for w in windows
    ]
    canvas = build_base_obsidian_wall(halo_specs, is_solo=is_solo)

    # 2. Composite intact 1:2 stained-glass artworks (ZERO cropping, ZERO distortion)
    for win in windows:
        src_path = source_dir / win["spec"].filename
        with Image.open(src_path) as raw:
            art = raw.convert("RGB")
            art_resized = art.resize((int(win["art_w"]), int(win["art_h"])), Image.Resampling.LANCZOS)

        glow_pad = 24
        glow_box = Image.new("RGBA", (int(win["art_w"]) + glow_pad * 2, int(win["art_h"]) + glow_pad * 2), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow_box)
        gdraw.rectangle(
            [glow_pad - 4, glow_pad - 4, glow_pad + int(win["art_w"]) + 4, glow_pad + int(win["art_h"]) + 4],
            fill=(*win["spec"].primary_rgb, 68),
        )
        glow_box = glow_box.filter(ImageFilter.GaussianBlur(14))
        canvas.alpha_composite(glow_box, (int(round(win["x"])) - glow_pad, int(round(win["y_art"])) - glow_pad))

        canvas.paste(art_resized, (int(round(win["x"])), int(round(win["y_art"]))))

    # 3. Composite crisp SVG gothic pointed arches, stained-glass tympanums, lead cames & stone sills
    svg_text = gothic_arch_svg(windows)
    frame_layer = render_svg_layer(svg_text, tmp_dir)
    canvas.alpha_composite(frame_layer)

    # 4. Typography & Nameplates
    draw = ImageDraw.Draw(canvas)
    if is_solo:
        assert solo_index is not None
        align_left = (solo_index % 2 == 1)
        win = windows[0]
        # Center the editorial nameplate in the open opposite half of the canvas
        if align_left:
            open_left = win["x"] + win["art_w"] + 70
            open_right = W - 120
        else:
            open_left = 120
            open_right = win["x"] - 70
        text_cx = (open_left + open_right) / 2.0
        max_text_w = (open_right - open_left) - 180
        draw_solo_editorial_nameplate(
            canvas,
            cx=text_cx,
            cy=H * 0.495,
            max_width=max_text_w,
            spec=win["spec"],
            plate_numeral=ROMAN_MAP[solo_index],
            font_paths=font_paths,
        )
    else:
        # Compact engraved stone nameplates beneath each lancet sill
        for win in windows:
            cx = win["x"] + win["art_w"] / 2.0
            sill_bot = win["y_art"] + win["art_h"] + 32
            plate_w = min(win["art_w"] + 16, 510)
            draw_engraved_nameplate(
                canvas,
                cx=cx,
                top_y=sill_bot + 10,
                plate_w=plate_w,
                title=win["spec"].nameplate,
                subtitle=win["spec"].subtitle,
                accent_rgb=win["spec"].primary_rgb,
                f_title=fonts["title_sm"],
                f_sub=fonts["sub_sm"],
            )

        # Top gallery header shifted cleanly below Waybar (>=74px safe clearance)
        if collage_title:
            draw_tracked_text(
                draw,
                W / 2.0,
                76,
                f"CATHEDRAL OF MAGIC  •  {collage_title}",
                fonts["banner"],
                (224, 230, 242, 224),
                tracking=4.2,
            )
            if collage_subtitle:
                draw_tracked_text(
                    draw,
                    W / 2.0,
                    110,
                    collage_subtitle,
                    fonts["meta"],
                    (132, 142, 164, 198),
                    tracking=2.6,
                )

    # 5. Discreet credit footer in bottom corner
    credit_text = "ART BY @ITSDONE2000  •  BUILT BY TECHAERIS"
    cw = draw.textlength(credit_text, font=fonts["credit"])
    if is_solo and solo_index is not None and (solo_index % 2 == 0):
        # Even solo plate has window on right -> tuck discreet footer in bottom-left corner
        draw.text((48, H - 34), credit_text, font=fonts["credit"], fill=(104, 114, 134, 155))
    else:
        # Odd solo plates & collages -> bottom-right corner
        draw.text((W - 48 - cw, H - 34), credit_text, font=fonts["credit"], fill=(104, 114, 134, 155))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_path, format="WEBP", quality=88, method=6)

    if preview_path is not None:
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        thumb = final_rgb.resize((960, 600), Image.Resampling.LANCZOS)
        thumb.save(preview_path, format="WEBP", quality=84, method=6)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 26 Cathedral of Magic 2880x1800 WebP wallpapers")
    parser.add_argument("--source-dir", type=Path, default=Path.home() / "Pictures" / "Potter")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--preview-dir", type=Path, default=None)
    parser.add_argument("--collages-only", action="store_true")
    parser.add_argument("--min-plate", type=int, default=1, help="Only generate plates with number >= min-plate")
    args = parser.parse_args()

    if not args.source_dir.is_dir():
        raise SystemExit(f"Source directory not found: {args.source_dir}")

    font_paths = {
        "gothic": resolve_font("Copperplate Gothic Bold"),
        "serif": resolve_font("Garamond:style=Bold"),
        "mono": resolve_font("JetBrainsMono Nerd Font:style=Regular"),
    }

    fonts = {
        "title_sm": ImageFont.truetype(font_paths["gothic"], 21),
        "sub_sm": ImageFont.truetype(font_paths["serif"], 15),
        "banner": ImageFont.truetype(font_paths["gothic"], 23),
        "meta": ImageFont.truetype(font_paths["serif"], 17),
        "credit": ImageFont.truetype(font_paths["mono"], 13),
    }

    generated = 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        # Solo Cathedral Windows (alternating left/right split layout)
        if not args.collages_only:
            for plate_num, key in SOLO_PLATES:
                if plate_num < args.min_plate:
                    continue
                sp = ARTS[key]
                out_file = args.output_dir / f"{sp.plate_slug}.webp"
                prev_file = (args.preview_dir / f"preview-{sp.plate_slug}.webp") if args.preview_dir else None
                compose_plate(
                    args.source_dir,
                    [sp],
                    out_file,
                    prev_file,
                    tmp_dir,
                    fonts,
                    font_paths,
                    solo_index=plate_num,
                )
                generated += 1
                side = "LEFT" if plate_num % 2 == 1 else "RIGHT"
                print(f"  [OK] {out_file.name} [{side}] ({out_file.stat().st_size // 1024} KiB) <- {sp.filename}")

        # Bonus Cathedral Wall Diptychs & Triptychs
        for col in COLLAGES:
            if col["num"] < args.min_plate:
                continue
            sp_list = [ARTS[k] for k in col["keys"]]
            out_file = args.output_dir / f"{col['slug']}.webp"
            prev_file = (args.preview_dir / f"preview-{col['slug']}.webp") if args.preview_dir else None
            compose_plate(
                args.source_dir,
                sp_list,
                out_file,
                prev_file,
                tmp_dir,
                fonts,
                font_paths,
                collage_title=col["title"],
                collage_subtitle=col["subtitle"],
            )
            generated += 1
            print(f"  [OK] {out_file.name} ({out_file.stat().st_size // 1024} KiB) <- {[s.filename for s in sp_list]}")

    print(f"Generated {generated} native 2880x1800 WebP cathedral wallpapers in {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
