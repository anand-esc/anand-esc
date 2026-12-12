#!/usr/bin/env python3
"""Generate assets/monster.svg: a Johan Liebert (Monster) ASCII banner.

Synthesizes Naoki Urasawa's "Monster" motifs into a looping ASCII SVG:
  - Johan Liebert's chiaroscuro portrait with parted hair, calm gaze,
    upturned trenchcoat collar, tie, and the iconic "Shoot me" gesture
    pointing to a crimson target point on his forehead.
  - A 2-frame Ruhenheim lightning flash revealing his moonlit rim and
    sharpened eyes in cold silver-white before sinking back into shadow.
  - Multi-layer diagonal rain, rolling bottom fog, drifting crimson rose
    petals, and a thorny Red Rose Mansion rose emerging from the mist.

Usage: uv run --with pillow python3 scripts/make_monster.py [NAME] [SEED]
"""
from html import escape
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

NAME = sys.argv[1].upper() if len(sys.argv) > 1 else "SURYANSH"
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7
FONT = "/usr/share/fonts/noto/NotoSerifDisplay-CondensedBlack.ttf"

ROWS, COLS = 30, 112
FRAMES, FPS = 24, 10
CW, RH, FS = 8.4, 16, 14
NAME_ROW = 18
FLASH_PEAK_FRAME = 14
FLASH_DECAY_FRAME = 15

# Slots:
# 0: deep shadow / distant rain
# 1: mid mist / shadow contour
# 2: moonlit fog / hair & lapel highlight
# 3: pale bone highlight
# 4: blood crimson (forehead point, rose bloom, drifting petals)
# 5: cold lightning flash highlight (Ruhenheim storm peak)
DARK = ["#323a48", "#5a6475", "#949eae", "#c6cdd8", "#d6303d", "#eef5ff"]
LIGHT = ["#b5afa6", "#7a746c", "#403c37", "#181615", "#b01e2b", "#0d1f3c"]
NAME_DARK, NAME_LIGHT = "#f2ede4", "#161414"
GLOW_DARK, GLOW_LIGHT = "#b81d2a", "#b81d2a"

rng = random.Random(SEED)

# ---- name bitmap: one pixel = half a text cell (8.4 x 8 px)
font = ImageFont.truetype(FONT, 18)
l, t, r, b = font.getbbox(NAME)
img = Image.new("1", (r - l + 4, b - t + 4), 0)
ImageDraw.Draw(img).text((2 - l, 2 - t), NAME, font=font, fill=1)
img = img.crop(img.getbbox())
img = img.resize((round(img.width * 8 / 8.4), img.height), Image.NEAREST)
NW, NH = img.size
px = img.load()
x0 = (COLS - NW) // 2
y0 = NAME_ROW * 2
name_px = {(y0 + y, x0 + x) for y in range(NH) for x in range(NW) if px[x, y]}
name_cells = {(y // 2, x) for (y, x) in name_px}
name_halo = {(y, x + dx) for (y, x) in name_cells for dx in (-1, 0, 1)}

# ---- Johan silhouette + internal chiaroscuro masks (1 cell = 4 x 8 subpixels)
SW, SH = COLS * 4, ROWS * 8
scx = SW // 2
CX = COLS // 2
DY = 8  # 1-row crown headroom

sil_img = Image.new("L", (SW, SH), 0)
sd = ImageDraw.Draw(sil_img)
hair_img = Image.new("L", (SW, SH), 0)
hd = ImageDraw.Draw(hair_img)
face_img = Image.new("L", (SW, SH), 0)
fd = ImageDraw.Draw(face_img)
arm_img = Image.new("L", (SW, SH), 0)
ad = ImageDraw.Draw(arm_img)
coat_img = Image.new("L", (SW, SH), 0)
cd = ImageDraw.Draw(coat_img)
shirt_img = Image.new("L", (SW, SH), 0)
shd = ImageDraw.Draw(shirt_img)

# 1. Head / Face (Urasawa oval + narrow chin)
face_poly = [
    (scx - 27, 32 + DY), (scx - 26, 16 + DY), (scx - 13, 8 + DY), (scx + 13, 8 + DY),
    (scx + 26, 16 + DY), (scx + 27, 34 + DY), (scx + 25, 54 + DY), (scx + 19, 71 + DY),
    (scx + 7, 83 + DY), (scx, 85 + DY), (scx - 7, 83 + DY), (scx - 19, 71 + DY),
    (scx - 25, 54 + DY),
]
fd.polygon(face_poly, fill=255)
sd.polygon(face_poly, fill=255)

# 2. Slender neck
neck_poly = [(scx - 10, 80 + DY), (scx + 10, 80 + DY), (scx + 12, 102 + DY), (scx - 12, 102 + DY)]
fd.polygon(neck_poly, fill=255)
sd.polygon(neck_poly, fill=255)

# 3. Signature parted hair & curtain bangs
hair_poly = [
    (scx - 32, 42 + DY), (scx - 33, 24 + DY), (scx - 26, 10 + DY), (scx - 9, 4 + DY),
    (scx + 11, 4 + DY), (scx + 27, 10 + DY), (scx + 34, 24 + DY), (scx + 32, 46 + DY),
    (scx + 27, 62 + DY), (scx + 23, 56 + DY), (scx + 24, 38 + DY), (scx + 18, 24 + DY),
    (scx + 4, 17 + DY), (scx - 4, 13 + DY),
    (scx - 11, 18 + DY), (scx - 22, 28 + DY), (scx - 25, 42 + DY), (scx - 23, 56 + DY),
    (scx - 28, 60 + DY),
]
hd.polygon(hair_poly, fill=255)
sd.polygon(hair_poly, fill=255)

# 4. Coat, upturned collar & sloped shoulders
coat_poly = [
    (scx - 19, 92 + DY), (scx - 11, 99 + DY), (scx + 11, 99 + DY), (scx + 19, 92 + DY),
    (scx + 24, 101 + DY), (scx + 68, 118 + DY), (scx + 86, 154 + DY), (scx + 94, SH),
    (scx - 94, SH), (scx - 86, 154 + DY), (scx - 68, 118 + DY), (scx - 24, 101 + DY),
]
cd.polygon(coat_poly, fill=255)
sd.polygon(coat_poly, fill=255)

shirt_poly = [(scx - 14, 98 + DY), (scx + 14, 98 + DY), (scx, 144 + DY)]
shd.polygon(shirt_poly, fill=255)

# 5. Raised arm, curled hand & pointing index finger ("Shoot me")
forearm_poly = [
    (scx - 80, 156 + DY), (scx - 66, 106 + DY), (scx - 53, 50 + DY),
    (scx - 42, 52 + DY), (scx - 50, 106 + DY), (scx - 58, 156 + DY),
]
ad.polygon(forearm_poly, fill=255)
sd.polygon(forearm_poly, fill=255)

hand_poly = [
    (scx - 52, 52 + DY), (scx - 53, 36 + DY), (scx - 46, 26 + DY),
    (scx - 32, 28 + DY), (scx - 30, 46 + DY), (scx - 38, 56 + DY),
]
ad.polygon(hand_poly, fill=255)
sd.polygon(hand_poly, fill=255)

finger_poly = [
    (scx - 36, 31 + DY), (scx - 2, 32 + DY), (scx - 2, 39 + DY), (scx - 36, 40 + DY),
]
ad.polygon(finger_poly, fill=255)
sd.polygon(finger_poly, fill=255)

aura_img = sil_img.filter(ImageFilter.GaussianBlur(radius=14))
aura_wide = sil_img.filter(ImageFilter.GaussianBlur(radius=28))
edge_band = sil_img.filter(ImageFilter.GaussianBlur(radius=3))
coat_soft = coat_img.filter(ImageFilter.GaussianBlur(radius=12))

sil_px = sil_img.load()
hair_px = hair_img.load()
face_px = face_img.load()
arm_px = arm_img.load()
coat_px = coat_img.load()
shirt_px = shirt_img.load()
aura_px = aura_img.load()
wide_px = aura_wide.load()
edge_px = edge_band.load()
coat_soft_px = coat_soft.load()

# ---- Crimson Rose & Thorny Stem (bottom-right mist, clear of SURYANSH ending at col 99)
ROSE_ART = [
    ("  _.-._  ", 4),
    (" ({ @ }) ", 4),
    ("  `\\_/'  ", 4),
    ("   \\|/   ", 2),
    ("   <|    ", 1),
    ("    |\\~  ", 1),
    ("   ~|>   ", 1),
    ("   /|    ", 1),
    ("    |    ", 1),
]
ROSE_ORIGIN_X, ROSE_ORIGIN_Y = 101, 21
rose_cells = {}
for dy, (line, default_slot) in enumerate(ROSE_ART):
    ry = ROSE_ORIGIN_Y + dy
    for dx, ch in enumerate(line):
        if ch != " ":
            rx = ROSE_ORIGIN_X + dx
            if dy <= 2:
                slot = 4
            elif ch in ("<", ">"):
                slot = 3
            elif ch == "~":
                slot = 2
            else:
                slot = default_slot
            rose_cells[(ry, rx)] = (ch, slot)

rose_guard = {
    (ry + ddy, rx + ddx)
    for (ry, rx) in rose_cells
    for ddy in (-1, 0, 1)
    for ddx in (-1, 0, 1)
}

# ---- seamless multi-layer Ruhenheim rain (integer cycle speeds -> zero wrap jumps)
far_rain = [
    (rng.uniform(0, COLS), rng.uniform(0, 1.0), 1, rng.choice((":", ".", "'")), 0)
    for _ in range(95)
]
mid_rain = [
    (rng.uniform(0, COLS), rng.uniform(0, 1.0), rng.choice((1, 2)), rng.choice(("/", "/", "|")), rng.choice((0, 1)))
    for _ in range(85)
]
fast_rain = [
    (rng.uniform(0, COLS), rng.uniform(0, 1.0), 2, "/", 1)
    for _ in range(28)
]

# ---- seamless tumbling crimson rose petals
petals = [
    (
        rng.uniform(0, COLS),
        rng.uniform(0, 1.0),
        rng.uniform(18, 34),
        rng.uniform(0, 2 * math.pi),
        rng.choice(("~.", ",*", "*", "~", ",", "';", "`.")),
    )
    for _ in range(26)
]

WAVES = [
    (rng.uniform(0.06, 0.14), rng.uniform(0, 6.28), rng.choice((-1, 1)))
    for _ in range(5)
]

MIST_CHARS = " .:-=+*"
FOG_CHARS = " .:-=~+*#"


def sample_cell(x, y):
    sx = min(SW - 1, max(0, x * 4 + 2))
    sy = min(SH - 1, max(0, y * 8 + 4))
    return (
        sil_px[sx, sy] > 128,
        hair_px[sx, sy] > 100,
        face_px[sx, sy] > 128,
        arm_px[sx, sy] > 128,
        coat_px[sx, sy] > 128,
        shirt_px[sx, sy] > 128,
        max(0.0, (aura_px[sx, sy] * 0.56 + wide_px[sx, sy] * 0.44) / 255.0),
        edge_px[sx, sy] / 255.0,
        coat_soft_px[sx, sy] / 255.0,
        sx,
        sy,
    )


def chiaroscuro_cell(x, y, phase, flash):
    """Return (char_slot_tuple_or_None, is_void_for_rain)."""
    inside, in_hair, in_face, in_arm, in_coat, in_shirt, rim, edge_soft, coat_alpha, sx, sy = sample_cell(x, y)
    ny = y / ROWS

    ridge = sum(math.sin(x * freq + sign * phase + ph) for freq, ph, sign in WAVES) / len(WAVES)
    bottom_tide = max(0.0, (ny - (0.66 + 0.05 * ridge)) / 0.34)
    swirl = 0.5 + 0.5 * math.sin(x * 0.16 + y * 0.24 - phase + 0.55 * math.cos(y * 0.33 + phase))
    edge_fade = min(1.0, min(x, COLS - 1 - x) / 6.0)

    # Directional upper-left moonlight / lightning rim bias
    leftness = max(-0.4, min(1.0, (CX - x) / 22.0))
    side_bias = 0.72 + 0.45 * max(0.0, leftness + 0.30)
    flash_boost = 1.0 + (0.48 * flash if x <= CX + 3 else 0.12 * flash)

    if y >= 24:
        coat_occ = max(0.0, 1.0 - (ny - 0.78) / 0.18) * coat_alpha * 0.55
        mist = bottom_tide * (0.72 - coat_occ) * (0.58 + 0.42 * swirl)
        d = min(1.0, max(mist, rim * 0.45) * (0.38 + 0.62 * edge_fade))
        if d > 0.14:
            if (y, x) in name_halo:
                d *= 0.42
            idx = min(len(FOG_CHARS) - 1, int(d * (len(FOG_CHARS) - 1)))
            ch = FOG_CHARS[idx]
            if ch != " ":
                slot = 0 if d < 0.34 else (1 if d < 0.62 else 2)
                return (ch, slot), False
        return None, False

    if not inside:
        in_arm_pocket = (44 <= x <= 51 and 6 <= y <= 14)
        halo_scale = 0.22 if in_arm_pocket else 0.90
        halo = rim * halo_scale * (0.78 + 0.22 * swirl) * side_bias * flash_boost
        mist = bottom_tide * 0.72 * (0.58 + 0.42 * swirl)
        val = max(mist, halo)
        d = min(1.0, val * (0.38 + 0.62 * edge_fade))
        if d > 0.14:
            if (y, x) in name_halo:
                d *= 0.42
            idx = min(len(MIST_CHARS) - 1, int(d * (len(MIST_CHARS) - 1)))
            ch = MIST_CHARS[idx]
            if ch != " ":
                if flash > 0.7 and d > 0.72 and x <= CX - 2 and y < 18:
                    slot = 5
                else:
                    slot = 0 if d < 0.34 else (1 if d < 0.62 else 2)
                return (ch, slot), False
        return None, False

    # 1. Raised arm (moonlit outer sleeve rim flashes in storm)
    if in_arm:
        if y >= 8 and edge_soft < 0.74:
            if sx < scx - 54:
                return ("/", 5 if flash > 0.7 else 2), True
            if sx > scx - 49 and y <= 16 and x <= 46:
                return ("/", 2 if flash > 0.7 else 1), True
        if y >= 10 and (x + y) % 3 == 0:
            return (":", 0), True
        return None, True

    # 2. Parted hair & curtain bangs
    if in_hair:
        if x == 55 and 2 <= y <= 3:
            return None, True
        if edge_soft < 0.70:
            ch = "/" if x < CX else "\\"
            slot = 5 if (flash > 0.7 and x <= CX) else (3 if (flash > 0.2 and x <= CX) else 2)
            return (ch, slot), True
        if y <= 3:
            ch = "/" if x < 55 else "\\"
            return (ch, 2 if flash > 0.7 else 1), True
        if (x + y) % 2 == 0:
            ch = "/" if x < 55 else "\\"
            return (ch, 1 if flash > 0.7 else 0), True
        return (":", 0), True

    # 3. Face & neck chiaroscuro
    if in_face:
        if y >= 11:
            if x == CX - 3:
                return ("|", 3 if flash > 0.7 else 1), True
            if x == CX + 3:
                return ("|", 2), True
            return None, True
        if y in (9, 10) and edge_soft < 0.76:
            if x < CX:
                return ("\\", 5 if flash > 0.7 else 2), True
            return ("/", 2), True
        if x >= CX + 3 and edge_soft < 0.86 and y <= 9:
            return (":", 1), True
        if x >= CX + 1 and 4 <= y <= 9:
            return (".", 0), True
        return None, True

    # 4. Inner shirt V & tie
    if in_shirt:
        if x == CX and 13 <= y <= 17:
            return ("|", 5 if flash > 0.7 else 2), True
        if abs(x - CX) == 1 and y == 14:
            return ("v", 2 if flash > 0.7 else 1), True
        if y <= 16:
            return (".", 1), True
        return None, True

    # 5. Coat collar, lapels & sloped shoulders
    if in_coat:
        if 13 <= y <= 17:
            lapel_dx = max(1, 4 - (y - 13) // 2)
            if x == CX - lapel_dx - 1:
                return ("\\", 5 if flash > 0.7 else 2), True
            if x == CX + lapel_dx + 1:
                return ("/", 2), True
        if y in (12, 13) and abs(x - CX) in (4, 5):
            if x < CX:
                return ("/", 5 if flash > 0.7 else 2), True
            return ("\\", 2), True
        if edge_soft < 0.68 and y <= 17 and x >= CX + 6:
            return ("_" if y == 13 else "\\", 2 if flash > 0.7 else 1), True
        if abs(x - CX) in (9, 15) and 15 <= y <= 23 and (y % 2 == 0):
            return ("|", 0), True
        return None, True

    return None, True


def hand_and_face_overlay(grid, phase, flash):
    """Draw pointing hand, calm Johan gaze, and crimson forehead target."""
    for x, ch, slot in [(45, ".", 1), (46, "-", 2), (47, "-", 2), (48, ".", 1)]:
        grid[4][x] = (ch, 3 if (flash > 0.7 and slot == 2) else slot)

    finger_row = [
        (44, "/", 2), (45, " ", 0), (46, "~", 1), (47, "-", 2), (48, "=", 2),
        (49, "=", 3), (50, "=", 3), (51, "-", 3), (52, "-", 3), (53, "-", 3),
        (54, "-", 2), (55, ".", 2),
    ]
    for x, ch, slot in finger_row:
        if ch == " ":
            grid[5][x] = None
        else:
            s = 5 if (flash > 0.7 and slot == 3) else slot
            grid[5][x] = (ch, s)

    curled_row = [
        (43, "/", 2), (44, " ", 0), (45, "(", 1), (46, "_", 2), (47, "_", 2),
        (48, ")", 2), (49, " ", 0),
    ]
    for x, ch, slot in curled_row:
        grid[6][x] = None if ch == " " else (ch, slot)

    for x, ch, slot in [(43, "|", 2), (44, " ", 0), (45, " ", 0), (46, "/", 2), (47, " ", 0)]:
        grid[7][x] = None if ch == " " else (ch, slot)

    # Single razor-sharp crimson target point right at center of forehead
    grid[5][CX] = ("*", 4)
    grid[5][CX + 1] = None

    for x in (CX - 4, CX - 3, CX + 3, CX + 4):
        grid[6][x] = ("~", 1) if x in (CX - 4, CX + 4) else ("-", 1)

    # Cold half-lidded gaze (sharpens to slot 5 during lightning flash; blinks near end)
    blink = math.exp(-((phase - 5.2) / 0.16) ** 2)
    if blink <= 0.65 or flash > 0.2:
        eye_center = 5 if flash > 0.7 else 3
        eye_edge = 3 if flash > 0.7 else 2
        grid[7][CX - 4] = ("-", 1)
        grid[7][CX - 3] = ("=", eye_center)
        grid[7][CX - 2] = ("-", eye_edge)
        grid[7][CX + 2] = ("-", eye_edge)
        grid[7][CX + 3] = ("=", eye_center)
        grid[7][CX + 4] = ("-", 1)
    else:
        for x in (CX - 4, CX - 3, CX - 2, CX + 2, CX + 3, CX + 4):
            grid[7][x] = ("-", 1)

    grid[8][CX] = (":", 1)
    grid[9][CX] = (".", 1)
    grid[10][CX - 1] = ("-", 1)
    grid[10][CX] = ("-", 2)
    grid[10][CX + 1] = ("-", 1)


def place_rain_cell(grid, ry, rx, ch, slot, void_cells):
    if (ry, rx) in name_cells or (ry, rx) in void_cells or (ry, rx) in rose_guard:
        return
    if 1 <= ry <= 11 and 49 <= rx <= 62:
        return
    if grid[ry][rx] is None:
        grid[ry][rx] = (ch, slot)


W, H = COLS * CW, ROWS * RH + 4
frames = []
for f in range(FRAMES):
    t_norm = f / FRAMES
    phase = 2 * math.pi * t_norm
    flash = 1.0 if f == FLASH_PEAK_FRAME else (0.45 if f == FLASH_DECAY_FRAME else 0.0)

    grid = [[None] * COLS for _ in range(ROWS)]
    void_cells = set()

    for y in range(ROWS):
        for x in range(COLS):
            if (y, x) in name_cells:
                continue
            cell, is_void = chiaroscuro_cell(x, y, phase, flash)
            if is_void:
                void_cells.add((y, x))
            if cell is not None:
                grid[y][x] = cell

    hand_and_face_overlay(grid, phase, flash)

    # 3-layer seamless Ruhenheim rain
    for rx0, roff, rspeed, rch, rslot in fast_rain:
        tp = (t_norm * rspeed + roff) % 1.0
        ry = int(tp * ROWS) % ROWS
        rx = int((rx0 - tp * ROWS * 0.35) % COLS)
        s = 5 if (flash > 0.7 and (ry + rx) % 3 == 0) else (3 if flash > 0.2 else rslot)
        for step, ch_part in ((0, "/"), (-1, "'")):
            place_rain_cell(grid, (ry + step) % ROWS, (rx - step) % COLS, ch_part, s, void_cells)

    for rx0, roff, rspeed, rch, rslot in mid_rain:
        tp = (t_norm * rspeed + roff) % 1.0
        ry = int(tp * ROWS) % ROWS
        rx = int((rx0 - tp * ROWS * 0.35) % COLS)
        s = 2 if flash > 0.7 else rslot
        place_rain_cell(grid, ry, rx, rch, s, void_cells)

    for rx0, roff, rspeed, rch, rslot in far_rain:
        tp = (t_norm * rspeed + roff) % 1.0
        ry = int(tp * ROWS) % ROWS
        rx = int((rx0 - tp * ROWS * 0.35) % COLS)
        place_rain_cell(grid, ry, rx, rch, 1 if flash > 0.7 else rslot, void_cells)

    # Crimson Rose & Thorny Stem (soft radial clear in immediate rose_guard)
    for (ry, rx), (ch, slot) in rose_cells.items():
        if (ry, rx) not in name_cells:
            grid[ry][rx] = (ch, slot)

    # Seamless drifting crimson rose petals
    for px0, poff, pdx, pph, pch in petals:
        tp = (t_norm + poff) % 1.0
        py = int(tp * ROWS) % ROWS
        sway = 2.0 * math.sin(2 * math.pi * tp + pph)
        px_i = int((px0 - tp * pdx + sway) % COLS)
        for dx_c, ch_c in enumerate(pch):
            xx = (px_i + dx_c) % COLS
            if (
                (py, xx) not in name_cells
                and (py, xx) not in rose_guard
                and not (0 <= py <= 17 and 40 <= xx <= 68)
            ):
                grid[py][xx] = (ch_c, 4)

    rows_by_slot = {}
    for y in range(ROWS):
        lines = [[" "] * COLS for _ in DARK]
        for x in range(COLS):
            cell = grid[y][x]
            if cell is not None:
                ch, slot = cell
                lines[slot][x] = ch
        for slot, chars in enumerate(lines):
            text = "".join(chars).rstrip()
            lead = len(text) - len(text.lstrip())
            if text.strip():
                rows_by_slot.setdefault(slot, []).append(
                    f'<tspan x="{lead * CW:g}" y="{(y + 1) * RH - 4}">{escape(text[lead:], quote=False)}</tspan>'
                )

    flash_veil = ""
    if flash > 0.7:
        flash_veil = f'<rect class="fl" width="{W:.1f}" height="{H}" opacity="0.06"/>'
    elif flash > 0.2:
        flash_veil = f'<rect class="fl" width="{W:.1f}" height="{H}" opacity="0.02"/>'

    out = flash_veil + "".join(
        f'<text class="c{s}">{"".join(v)}</text>' for s, v in sorted(rows_by_slot.items())
    )
    delay = -(FRAMES - f) / FPS if f else 0
    frames.append(f'<g class="f" style="animation-delay:{delay:.3f}s">{out}</g>')


def name_path():
    """Horizontal runs of name pixels as one SVG path (pixel = CW x RH/2)."""
    d = []
    ph = RH / 2
    for y in range(min(p[0] for p in name_px), max(p[0] for p in name_px) + 1):
        xs = sorted(x for (yy, x) in name_px if yy == y)
        i = 0
        while i < len(xs):
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
                j += 1
            d.append(f"M{xs[i] * CW:.1f} {y * ph:.0f}h{(j - i + 1) * CW:.1f}v{ph:.0f}h-{(j - i + 1) * CW:.1f}z")
            i = j + 1
    return "".join(d)


def css(colors, name, glow):
    c = "".join(f".c{i}{{fill:{v}}}" for i, v in enumerate(colors))
    return c + f".nm{{fill:{name}}}.gl{{fill:{glow}}}"


dur = FRAMES / FPS
NP = name_path()
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H}" width="{W:.0f}" height="{H}" role="img" aria-label="{NAME.title()}, Johan Liebert from Monster in Ruhenheim rain">
<style>
{css(DARK, NAME_DARK, GLOW_DARK)}.fl{{fill:#dce6f5}}
@media (prefers-color-scheme:light){{{css(LIGHT, NAME_LIGHT, GLOW_LIGHT)}.fl{{fill:none}}}}
text{{font:{FS}px ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono","Liberation Mono",monospace;white-space:pre}}
.f{{opacity:0;animation:k {dur}s steps(1) infinite}}
@keyframes k{{0%{{opacity:1}}{100 / FRAMES:.4f}%{{opacity:0}}100%{{opacity:0}}}}
.gl{{opacity:.40;animation:g 2.4s ease-in-out infinite alternate}}
@keyframes g{{from{{opacity:.18}}to{{opacity:.58}}}}
@media (prefers-reduced-motion:reduce){{.f,.gl{{animation:none}}.f:first-of-type{{opacity:1}}}}
</style>
<defs><filter id="blur" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="7"/></filter></defs>
<g xml:space="preserve">
{chr(10).join(frames)}
</g>
<path class="gl" filter="url(#blur)" d="{NP}"/>
<path class="nm" d="{NP}"/>
</svg>
'''
dest = Path(__file__).resolve().parent.parent / "assets" / "monster.svg"
dest.write_text(svg)
print(f"{dest}  {len(svg) / 1024:.0f} KB  {COLS}x{ROWS}  name {NW}x{NH}px  {FRAMES} frames")
