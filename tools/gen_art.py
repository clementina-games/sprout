#!/usr/bin/env python3
"""Generates every graphic asset of SPROUT from code.

Run from anywhere:  python3 tools/gen_art.py [--no-preview]

Writes (DESIGN.md is the contract):
  assets/palettes/*.palette.json                 16 palette banks
  assets/palette-configs/main.palette-config.json
  assets/tilesets/sprites|ui|world1..5.tileset.json   (3bpp)
  assets/backgrounds/title|panel.background.json
  src/gen/art.inc                                constants and tables for the engine
and, unless --no-preview, PNG previews in tools/previews/ rendered back from
the encoded CHR bytes.

Every graphic is original. Python 3, standard library only, deterministic.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _artlib import *  # noqa: E402,F401,F403

# ===========================================================================
# Palettes
# ===========================================================================
PAL_UI, PAL_HI, PAL_HUD, PAL_LOGO = 0, 1, 2, 3
PAL_SKY, PAL_GROUND, PAL_LEDGE, PAL_THORN, PAL_ITEM, PAL_DOOR = 4, 5, 6, 7, 8, 9
PAL_PLAYER, PAL_CRITTER, PAL_SPIKY, PAL_THORNE, PAL_FX, PAL_SPARK = 10, 11, 12, 13, 14, 15

UI_DARK = "#0c1222"
FONT = ["#ffffff", "#d8e2f4", "#98a8cc"]
FONT_HI = ["#fff8c8", "#ffd860", "#f09c30"]

FIXED = {
    PAL_UI: [UI_DARK, "#000000", "#24344e", "#4e6c96", "#9cbce4"] + FONT,
    PAL_HI: [UI_DARK, "#000000", "#24344e", "#4e6c96", "#9cbce4"] + FONT_HI,
    PAL_HUD: [UI_DARK, "#000000", "#e8384a", "#48b848", "#f8d040"] + FONT,
    # the logo sits on the meadow sky of the title screen
    PAL_LOGO: ["#88d0f8", "#0e2410", "#1d4a1a", "#2f7e2a", "#5cbc42", "#a8ea72", "#eaffc4", "#ff6c84"],
    PAL_PLAYER: ["#000000", "#142014", "#2e7a2a", "#58b840", "#a6e870", "#ffffff", "#ff7aa0", "#d07028"],
    PAL_CRITTER: ["#000000", "#141018", "#ffffff", "#a01828", "#ec4c3a", "#2058a8", "#50a8ec", "#f8d038"],
    PAL_SPIKY: ["#000000", "#180c20", "#4a2070", "#8444b4", "#cc94ec", "#ffffff", "#3a8a30", "#f8e048"],
    PAL_THORNE: ["#000000", "#180808", "#5a1418", "#a42a30", "#e46458", "#ffffff", "#6c8c1c", "#f8d838"],
    PAL_FX: ["#000000", "#202030", "#6a6a80", "#a8a8c0", "#e8e8f8", "#ffffff", "#ffd040", "#ff8030"],
    PAL_SPARK: ["#000000", "#000000", "#ff4060", "#ff9040", "#ffe040", "#ffffff", "#60e0ff", "#a0ff80"],
}

# Worlds: banks 4..9 (SKY GROUND LEDGE THORN ITEM DOOR); colour 0 of all six
# is the world's sky.
WORLDS = [
    dict(name="MEADOW", ground="dirt", sky="#88d0f8",
         SKY=["#b4e4fc", "#dcf4ff", "#ffffff", "#2a6a20", "#58b030", "#ff5a78", "#ffe050"],
         GROUND=["#2a1608", "#6a3a18", "#9a5a28", "#c88a48", "#2a7a20", "#50b030", "#98e060"],
         LEDGE=["#2a1608", "#7a4a20", "#b07838", "#e0b070", "#5a6272", "#b8c0d0", "#e83838"],
         THORN=["#201008", "#5a3a20", "#8a6a40", "#e0d0a8", "#2a5a20", "#4a8a30", "#a8d070"],
         ITEM=["#300810", "#a01830", "#e83848", "#ff9090", "#ffffff", "#2a7a20", "#70c040"],
         DOOR=["#201008", "#5a3418", "#8a5a30", "#c08848", "#f8d040", "#2040c0", "#80d0ff"]),
    dict(name="ORCHARD", ground="dirt", sky="#f6a86c",
         SKY=["#f8bc84", "#ffd6a4", "#fff0d4", "#5a3018", "#3a8a30", "#e43030", "#f8e060"],
         GROUND=["#2a1008", "#7a2a18", "#b04a28", "#d87848", "#4a7a18", "#7aa828", "#c4dc54"],
         LEDGE=["#2a1008", "#5a3018", "#8a5028", "#c08048", "#5a6272", "#b8c0d0", "#3080e0"],
         THORN=["#201008", "#4a2a18", "#7a5030", "#d0b088", "#3a5a18", "#5a8a28", "#a8c860"],
         ITEM=["#200818", "#501060", "#9030a0", "#d478e4", "#ffffff", "#3a7a20", "#80c040"],
         DOOR=["#201008", "#4a2a14", "#7a4a28", "#b07840", "#f8d040", "#108040", "#70f0a0"]),
    dict(name="BURROW", ground="stone", sky="#2a1a14",
         SKY=["#3a2418", "#4c3222", "#5e402c", "#e8d8b8", "#c03028", "#ffffff", "#ffd860"],
         GROUND=["#0c0808", "#4a4450", "#6a6478", "#9a94a8", "#2a5a3a", "#4a8a50", "#8ac080"],
         LEDGE=["#100808", "#5a3a20", "#8a5a30", "#b88850", "#5a6272", "#b8c0d0", "#e8a020"],
         THORN=["#080818", "#204a8a", "#3a80d0", "#a8e4ff", "#3a2a40", "#5a4a68", "#8a7aa0"],
         ITEM=["#080818", "#182a80", "#3050d0", "#88a8ff", "#ffffff", "#2a6a20", "#70b040"],
         DOOR=["#080404", "#4a2a14", "#7a4a28", "#b07840", "#f8d040", "#a02060", "#ff80c0"]),
    dict(name="CANOPY", ground="bark", sky="#101838",
         SKY=["#283868", "#6878b8", "#e8e8ff", "#2a6a6a", "#40c0b0", "#a8fff0", "#f8f080"],
         GROUND=["#060404", "#3a2418", "#5a3a20", "#7e5832", "#1a4a28", "#2a7a38", "#5ab050"],
         LEDGE=["#06100a", "#1a5a28", "#2a8a38", "#68c860", "#5a6272", "#b8c0d0", "#e83878"],
         THORN=["#080404", "#3a2a18", "#6a5030", "#b8a070", "#1a3a20", "#2a6a30", "#60a050"],
         ITEM=["#200818", "#801860", "#d03898", "#ff98d8", "#ffffff", "#1a6a30", "#50b050"],
         DOOR=["#060404", "#3a2414", "#6a4224", "#9e6c3c", "#f8d040", "#c06010", "#ffc040"]),
    dict(name="FROST", ground="ice", sky="#c4d6f0",
         SKY=["#d6e2f8", "#ecf2ff", "#ffffff", "#1a4a3a", "#2a7a5a", "#ffffff", "#8ab4dc"],
         GROUND=["#1a2a48", "#4a6a98", "#7aa0d0", "#b0d0f0", "#c4d4ec", "#e6eefc", "#ffffff"],
         LEDGE=["#2a2028", "#5a4a50", "#8a7a80", "#c4b8bc", "#5a6272", "#b8c0d0", "#e83838"],
         THORN=["#1a2a48", "#4a7ab0", "#8ac0f0", "#eef8ff", "#3a4a68", "#5a6a88", "#9aaac8"],
         ITEM=["#300810", "#a01830", "#e83848", "#ff9090", "#ffffff", "#1a5a30", "#4a9a50"],
         DOOR=["#101828", "#4a2a14", "#7a4a28", "#b07840", "#f8d040", "#2040c0", "#80d0ff"]),
]
WORLD_NAMES = [w["name"] for w in WORLDS]


def world_banks(w):
    W = WORLDS[w]
    out = {}
    for b, key in ((PAL_SKY, "SKY"), (PAL_GROUND, "GROUND"), (PAL_LEDGE, "LEDGE"), (PAL_THORN, "THORN"),
                   (PAL_ITEM, "ITEM"), (PAL_DOOR, "DOOR")):
        out[b] = [W["sky"]] + W[key]
    return out


def bank_colors(bank, world=0):
    if bank in FIXED:
        return FIXED[bank]
    return world_banks(world)[bank]


PALETTE_NAMES = {0: "ui", 1: "ui-hi", 2: "hud", 3: "logo", 4: "sky", 5: "ground", 6: "ledge", 7: "thorn",
                 8: "item", 9: "door", 10: "player", 11: "critter", 12: "spiky", 13: "thorne", 14: "fx", 15: "spark"}


# ===========================================================================
# Drawing helpers
# ===========================================================================
def ellipse(img, cx, cy, rx, ry, colour_fn):
    """colour_fn(dx, dy, d) with dx, dy normalised and d = dx^2 + dy^2 <= 1."""
    h, w = len(img), len(img[0])
    for y in range(h):
        for x in range(w):
            dx, dy = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1:
                c = colour_fn(dx, dy, d)
                if c:
                    img[y][x] = c


def lit(dark, mid, light, hl=None):
    """Light from the upper left."""
    def f(dx, dy, d):
        l = -0.6 * dx - 0.8 * dy
        if hl and l > 0.55 and d < 0.5:
            return hl
        if l > 0.2:
            return light
        if l > -0.45 and d < 0.85:
            return mid
        return dark
    return f


def solid(c):
    return lambda dx, dy, d: c


def rect(img, x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(len(img), y1 + 1)):
        for x in range(max(0, x0), min(len(img[0]), x1 + 1)):
            img[y][x] = c


def tri_up(img, cx, top, bottom, half, cols):
    """A spike: apex at (cx, top), base half-width `half` at `bottom`.
    cols = (left face, right face, tip)."""
    for y in range(top, bottom + 1):
        t = (y - top) / max(1, bottom - top)
        hw = half * t
        for x in range(16):
            dx = x + .5 - cx
            if abs(dx) <= hw + 0.35:
                c = cols[0] if dx < 0 else cols[1]
                if y - top < 2:
                    c = cols[2]
                put(img, x, y, c)


def overlay(dst, src):
    for y in range(len(dst)):
        for x in range(len(dst[0])):
            if src[y][x]:
                dst[y][x] = src[y][x]


# ===========================================================================
# Terrain tileset (bank 4), one per world, identical index layout
# ===========================================================================
T_SKY, T_SKY2 = 0, 4
T_GROUND = 8              # 8 variants x 4: v = above-open | left-open << 1 | right-open << 2
T_LEDGE, T_SPRING, T_SPRING_DN, T_THORN = 40, 44, 48, 52
T_CRUMBLE, T_CRACK, T_DECOR1, T_DECOR2 = 56, 60, 64, 68
T_BERRY, T_GEM = 72, 76
T_DOOR, T_DOOR_OPEN = 80, 88    # 16 x 32: top block 4 tiles, then bottom block 4 tiles
T_ICE = 96                # slippery ground (frost), 4 tiles, flat
T_FREE = 100


def tex(w, x, y, salt=0):
    return hash01(w * 977 + salt, x & 15, y & 15)


def ground_block(w, v):
    style = WORLDS[w]["ground"]
    top, left, right = v & 1, v & 2, v & 4
    img = new()
    # body
    for y in range(16):
        for x in range(16):
            n = tex(w, x, y)
            if style == "dirt":
                c = 3
                if n < 0.10:
                    c = 2
                elif n > 0.93:
                    c = 4
                if w == 1 and (y + (x // 5)) % 7 == 0:      # orchard: strata
                    c = 2 if n < 0.6 else 3
            elif style == "stone":
                row = y // 8
                bx = (x + (4 if row & 1 else 0)) % 8
                by = y % 8
                if by == 7 or bx == 7:
                    c = 1
                elif by == 0 or bx == 0:
                    c = 4
                elif by == 6 or bx == 6:
                    c = 2
                else:
                    c = 3 if n > 0.12 else 2
            elif style == "bark":
                c = 3 if (x + int(2 * math.sin(y * 0.7 + x))) % 5 else 2
                if n > 0.94:
                    c = 4
            else:  # ice
                c = 3
                if (x + y) % 11 == 0 or (x + y) % 11 == 1:
                    c = 4
                if n < 0.05:
                    c = 2
            img[y][x] = c
    # pebbles in dirt
    if style in ("dirt", "bark"):
        for (px, py) in ((3, 9), (11, 12), (7, 4), (13, 6), (1, 14)):
            if tex(w, px, py, 7) < 0.7:
                img[py][px] = 2
                img[py][(px + 1) & 15] = 2
                img[(py - 1) & 15][px] = 4
    if top:
        # grass / moss / snow cap with a ragged lower edge
        for x in range(16):
            depth = 4 + int(1.6 * (0.5 + 0.5 * math.sin(x * 1.9 + w))) + (1 if tex(w, x, 0, 3) > 0.7 else 0)
            for y in range(depth + 1):
                if y == 0:
                    c = 1 if style != "ice" else 5
                elif y == 1:
                    c = 7
                elif y < depth - 1:
                    c = 6 if (x + y) % 5 else 7
                else:
                    c = 5
                img[y][x] = c
            if style != "ice" and tex(w, x, 2, 9) > 0.8:
                img[2][x] = 6
    if left:
        for y in range(16):
            img[y][0] = 1
            if img[y][1] not in (1, 5, 6, 7):
                img[y][1] = 2
    if right:
        for y in range(16):
            img[y][15] = 1
            if img[y][14] not in (1, 5, 6, 7):
                img[y][14] = 2
    return img


def ledge_block(w):
    img = new()
    for x in range(16):
        img[0][x] = 1
        img[1][x] = 4
        img[2][x] = 3
        img[3][x] = 3 if tex(w, x, 3, 2) > 0.2 else 2
        img[4][x] = 2
        img[5][x] = 1
    for x in (3, 11):
        img[2][x] = 1
    # the grain gaps make it read as boards
    img[3][7] = img[4][7] = 1
    if w == 1:          # orchard branch: twigs and a leaf below
        for (x, y) in ((4, 6), (5, 7), (12, 6)):
            img[y][x] = 2
        img[8][5] = 3
    if w == 3:          # canopy leaf pad: rounded ends, veins
        img[0][0] = img[0][15] = img[5][0] = img[5][15] = 0
        for x in range(2, 14, 3):
            img[2][x] = 4
    if w == 4:          # frost: snow on the board, an icicle
        for x in range(16):
            img[1][x] = 4
        img[6][10] = img[7][10] = 3
        img[6][4] = 3
    return img


def spring_block(down):
    img = new()
    top = 8 if down else 2
    # base plate
    rect(img, 2, 13, 13, 15, 5)
    rect(img, 3, 13, 12, 13, 6)
    # coil
    y = top + 3
    k = 0
    while y < 13:
        for x in range(4, 12):
            img[y][x] = 6 if (k % 2 == 0) else 5
        y += 2 if not down else 1
        k += 1
    for yy in range(top + 3, 13):
        if img[yy][4] == 0:
            img[yy][5] = 5
            img[yy][10] = 5
    # top plate
    rect(img, 1, top, 14, top + 2, 7)
    for x in range(2, 14):
        img[top][x] = 7
    img[top + 2][1] = img[top + 2][14] = 0
    img[top][1] = img[top][14] = 0
    for x in range(3, 13):
        if x % 4 == 1:
            img[top + 1][x] = 5
    return outline(img, 1)


def thorn_block(w):
    img = new()
    spikes = [(3, 5, 3.0), (8, 3, 3.2), (13, 6, 2.8)]
    if w == 2:
        spikes = [(3, 6, 2.2), (7, 2, 2.8), (12, 5, 2.4)]
    if w == 4:
        spikes = [(2, 7, 2.0), (6, 4, 2.4), (10, 5, 2.2), (14, 7, 2.0)]
    for (cx, top, half) in spikes:
        tri_up(img, cx + .5, top, 14, half, (2, 3, 4))
    # base: leaves / rubble
    for x in range(16):
        h = 13 + (1 if (x * 7 + w) % 3 == 0 else 0)
        for y in range(h, 16):
            img[y][x] = 5 if y == 15 else 6
        if (x + w) % 4 == 0:
            img[h][x] = 7
    return outline(img, 1)


def crumble_block(w, cracked):
    img = new()
    for y in range(16):
        for x in range(16):
            n = tex(w, x, y, 11)
            img[y][x] = 3 if n > 0.15 else 2
            if n > 0.94:
                img[y][x] = 4
    for x in range(16):
        img[0][x] = 4
        img[1][x] = 4 if x % 3 else 3
    lines = [((3, 0), (5, 6)), ((5, 6), (4, 15)), ((11, 0), (10, 8)), ((10, 8), (13, 15)), ((5, 6), (10, 8))]
    if cracked:
        lines += [((0, 9), (5, 11)), ((10, 8), (15, 5)), ((7, 7), (8, 15))]
    for (a, b) in lines:
        line(img, a[0], a[1], b[0], b[1], 1)
    if cracked:
        for (x, y) in ((0, 15), (1, 15), (15, 15), (14, 15), (15, 14), (0, 0), (15, 0), (8, 15), (7, 15)):
            img[y][x] = 0
    # border
    for i in range(16):
        img[i][0] = img[i][15] = img[15][i] = 1 if img[15][i] else 0
        img[0][i] = 1
    for i in range(16):
        img[i][0] = 1 if img[i][0] or not cracked else 0
        img[i][15] = 1 if img[i][15] or not cracked else 0
        img[15][i] = 1 if img[15][i] or not cracked else 0
    return img


def sky2_block(w):
    img = new()
    if w in (0, 1):     # a cloud puff
        for (cx, cy, rx, ry) in ((5.5, 9.5, 4.2, 3.0), (10, 8.5, 4.5, 3.6), (8, 7, 3.2, 3.0), (12.5, 10.5, 3, 2.2)):
            ellipse(img, cx, cy, rx, ry, lambda dx, dy, d: 3 if dy < 0.1 else 2)
        for x in range(16):
            for y in range(16):
                if img[y][x] and (y + 1 >= 16 or not img[y + 1][x]):
                    img[y][x] = 1
    elif w == 2:        # hanging roots
        for (x0, ph) in ((3, 0.0), (9, 1.3), (13, 2.1)):
            for y in range(0, 12 - (x0 % 3) * 2):
                x = int(round(x0 + 1.2 * math.sin(y * 0.6 + ph)))
                put(img, x, y, 2 if y < 6 else 1)
                if y % 4 == 2:
                    put(img, x + 1, y + 1, 1)
        img[4][5] = 3
    elif w == 3:        # stars
        for (x, y, big) in ((3, 4, True), (11, 2, False), (13, 11, False), (6, 12, False), (9, 7, False)):
            img[y][x] = 3
            if big:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    img[y + dy][x + dx] = 2
            elif (x + y) % 2:
                img[y][x] = 2
    else:               # snowflakes
        for (cx, cy) in ((4, 5), (11, 11)):
            for k in range(-2, 3):
                put(img, cx + k, cy, 2)
                put(img, cx, cy + k, 2)
                if abs(k) < 2:
                    put(img, cx + k, cy + k, 1)
                    put(img, cx + k, cy - k, 1)
            img[cy][cx] = 3
        img[13][3] = 3
        img[2][12] = 3
    return img


def decor1_block(w):
    """A ground plant (colours 4-7 of the sky bank), standing on the block below."""
    img = new()
    if w == 0:      # a daisy-like flower and a leaf pair
        for y in range(7, 16):
            img[y][7] = 4
        ellipse(img, 4.5, 12, 3, 1.4, solid(5))
        ellipse(img, 10.5, 10.5, 3, 1.4, solid(5))
        for a in range(6):
            ang = a * TAU / 6
            ellipse(img, 7.5 + 2.6 * math.cos(ang), 5 + 2.6 * math.sin(ang), 1.6, 1.6, solid(6))
        ellipse(img, 7.5, 5, 1.5, 1.5, solid(7))
    elif w == 1:    # tall wheat stalks
        for (x0, top, ph) in ((3, 4, 0), (7, 2, 1), (11, 5, 2), (13, 7, 3)):
            for y in range(top, 16):
                img[y][x0 + (1 if y < top + 3 and ph % 2 else 0)] = 5 if y > top + 4 else 7
            img[top][x0] = 7
            img[top + 1][x0 - 1] = 7
            img[top + 2][x0 + 1] = 7
        for x in range(16):
            if x % 3 != 1:
                img[15][x] = 4
    elif w == 2:    # a spotted mushroom
        rect(img, 6, 9, 9, 15, 4)
        ellipse(img, 7.5, 8.5, 6.5, 4.5, lambda dx, dy, d: 5 if dy < 0.25 else 0)
        for (x, y) in ((5, 6), (9, 5), (11, 7), (3, 7), (7, 7)):
            img[y][x] = 6
        img[15][5] = img[15][10] = 4
    elif w == 3:    # glowing mushroom cluster
        for (cx, top, r) in ((4, 8, 3.0), (10, 5, 3.6), (13.5, 10, 2.2)):
            for y in range(int(top), 16):
                img[y][int(cx)] = 4
            ellipse(img, cx + .5, top + .5, r, r * 0.65, lambda dx, dy, d: (6 if dy < -0.3 else 5) if dy < 0.3 else 0)
        img[3][2] = img[6][14] = 7
    else:           # a snowy little pine
        for y in range(2, 15):
            hw = (y - 2) * 0.55 + 0.5
            for x in range(16):
                if abs(x + .5 - 8) <= hw:
                    img[y][x] = 5 if (x + y) % 4 else 4
            if y % 4 == 1:
                for x in range(16):
                    if abs(x + .5 - 8) <= hw:
                        img[y][x] = 6
        img[15][7] = img[15][8] = 4
        img[14][7] = img[14][8] = 4
    return img


def decor2_block(w):
    """Hangs from the block above (colours 4-7 of the sky bank)."""
    img = new()
    if w == 0:      # a leafy vine
        for y in range(16):
            x = int(round(7 + 1.5 * math.sin(y * 0.5)))
            img[y][x] = 4
            if y % 4 == 1:
                ellipse(img, x - 1.5, y + .5, 2, 1.2, solid(5))
            if y % 4 == 3:
                ellipse(img, x + 2.5, y + .5, 2, 1.2, solid(5))
        img[14][8] = 6
    elif w == 1:    # a branch end with apples
        for x in range(16):
            img[1][x] = 4
            img[2][x] = 4 if x % 5 else 0
        for (cx, cy) in ((4, 5), (11, 4), (8, 9)):
            ellipse(img, cx + .5, cy + .5, 2.4, 1.4, solid(5))
        for (cx, cy) in ((5.5, 10), (11.5, 8.5)):
            ellipse(img, cx, cy, 2.2, 2.2, lambda dx, dy, d: 7 if dx < -0.2 and dy < -0.2 else 6)
    elif w == 2:    # a lantern on a chain
        for y in range(0, 5):
            img[y][7] = 4 if y % 2 else 0
            img[y][8] = 0 if y % 2 else 4
        rect(img, 5, 5, 10, 5, 4)
        rect(img, 4, 6, 11, 12, 4)
        rect(img, 5, 7, 10, 11, 7)
        img[9][7] = img[9][8] = 6
        rect(img, 5, 13, 10, 13, 4)
    elif w == 3:    # fireflies
        for (x, y) in ((3, 4), (10, 2), (12, 9), (6, 11), (8, 6)):
            img[y][x] = 7
            put(img, x + 1, y, 6)
    else:           # icicles
        for (x, ln) in ((2, 6), (6, 10), (9, 5), (13, 8)):
            for y in range(ln):
                img[y][x] = 6 if y < ln - 2 else 7
                if y < ln - 4:
                    img[y][x + 1] = 7
    return img


def berry_block(w):
    img = new()
    if w == 0:      # strawberry
        def f(dx, dy, d):
            if dy > 0.2 and abs(dx) > 1.0 - (dy - 0.2) * 0.9:
                return 0
            return lit(2, 3, 4, 5)(dx, dy, d)
        ellipse(img, 8, 9.5, 5, 5, f)
        for (x, y) in ((6, 8), (9, 9), (7, 11), (10, 7), (8, 13), (5, 10)):
            if img[y][x] in (3, 4):
                img[y][x] = 4 if img[y][x] == 3 else 2
    else:
        ellipse(img, 8, 10, 4.6, 4.6, lit(2, 3, 4, 5))
        if w in (2, 4):
            ellipse(img, 5, 12, 2.8, 2.8, lit(2, 3, 4))
    # calyx
    for (x, y) in ((6, 5), (7, 4), (8, 4), (9, 5), (10, 5), (5, 5), (8, 3)):
        img[y][x] = 6
    img[2][8] = 7
    img[4][9] = 7
    return outline(img, 1)


def gem_block():
    img = new()
    for y in range(3, 14):
        t = (y - 3)
        hw = t * 1.3 if t <= 3 else (10 - t) * 0.75
        for x in range(16):
            dx = x + .5 - 8
            if abs(dx) <= hw + 0.3:
                if y <= 6:
                    c = 7 if dx < 0 else 6
                else:
                    c = 6 if dx < 0 else 5
                img[y][x] = c
    for y in range(3, 7):
        for x in range(16):
            if img[y][x] and y == 6:
                img[y][x] = 5 if x % 2 else 6
    img[4][6] = 4
    img[5][5] = 4
    return outline(img, 1)


def door_image(opened):
    img = new(16, 32)
    for y in range(32):
        for x in range(16):
            dx, dy = x + .5 - 8, y + .5 - 8
            inside = (y >= 8 and 1 <= x <= 14) or (y < 8 and dx * dx + dy * dy <= 7.2 * 7.2)
            if not inside:
                continue
            if opened:
                c = 1
                if y > 20 and abs(dx) < 4 - (31 - y) * 0.2:
                    c = 5 if (x + y) % 3 else 4
            else:
                plank = (x - 1) // 4
                c = (2, 3, 4, 3)[plank % 4]
                if (x - 1) % 4 == 0:
                    c = 2
                if y in (11, 12, 24, 25):
                    c = 1 if y in (11, 24) else 2
            img[y][x] = c
    # frame stones
    for y in range(32):
        for x in range(16):
            dx, dy = x + .5 - 8, y + .5 - 8
            r = math.hypot(dx, dy)
            if (y < 8 and 7.2 < r <= 8.2) or (y >= 8 and x in (0, 15)):
                img[y][x] = 4 if (y // 3) % 2 else 3
    if not opened:
        img[19][11] = img[19][12] = 5
        img[20][11] = 5
        img[18][12] = 1
    else:
        # the door leaf, swung inward on the left
        for y in range(4, 32):
            if img[y][2]:
                img[y][2] = 3
                img[y][3] = 2
        for (x, y) in ((8, 14), (6, 18), (10, 17), (8, 22)):
            img[y][x] = 5
    return outline(img, 1)


def ice_block():
    img = new()
    for y in range(16):
        for x in range(16):
            c = 3
            if (x - y) % 9 in (0, 1):
                c = 4
            if y == 0:
                c = 7
            elif y == 1:
                c = 6
            img[y][x] = c
    for x in range(16):
        img[15][x] = 2
    img[8][3] = img[9][4] = 2
    return img


def build_terrain(w):
    ts = Tileset("tileset:world%d" % (w + 1), "World%d" % (w + 1))
    ts.put_meta(T_SKY, new(), PAL_SKY)
    ts.put_meta(T_SKY2, sky2_block(w), PAL_SKY)
    for v in range(8):
        ts.put_meta(T_GROUND + v * 4, ground_block(w, v), PAL_GROUND)
    ts.put_meta(T_LEDGE, ledge_block(w), PAL_LEDGE)
    ts.put_meta(T_SPRING, spring_block(False), PAL_LEDGE)
    ts.put_meta(T_SPRING_DN, spring_block(True), PAL_LEDGE)
    ts.put_meta(T_THORN, thorn_block(w), PAL_THORN)
    ts.put_meta(T_CRUMBLE, crumble_block(w, False), PAL_GROUND)
    ts.put_meta(T_CRACK, crumble_block(w, True), PAL_GROUND)
    ts.put_meta(T_DECOR1, decor1_block(w), PAL_SKY)
    ts.put_meta(T_DECOR2, decor2_block(w), PAL_SKY)
    ts.put_meta(T_BERRY, berry_block(w), PAL_ITEM)
    ts.put_meta(T_GEM, gem_block(), PAL_DOOR)
    for base, op in ((T_DOOR, False), (T_DOOR_OPEN, True)):
        d = door_image(op)
        ts.put_meta(base, [r[:] for r in d[:16]], PAL_DOOR)
        ts.put_meta(base + 4, [r[:] for r in d[16:]], PAL_DOOR)
    ts.put_meta(T_ICE, ice_block(), PAL_GROUND)
    return ts


# ===========================================================================
# Sprites (bank 2): everything faces right; the engine flips X for left
# ===========================================================================
SP_PLAYER, SP_BEETLE, SP_HOPPER, SP_BEE, SP_THISTLE, SP_THORNE = 0, 32, 48, 64, 80, 96
SP_POOF, SP_SPARK, SP_POINTS = 112, 128, 136
PLAYER_FRAMES = ["stand", "walk1", "walk2", "jump", "fall", "hurt", "cheer"]


def eye(img, x, y, h=3, look=1, white=5, pupil=1):
    for yy in range(y, y + h):
        img[yy][x] = white
        img[yy][x + 1] = white
    px = x + (1 if look > 0 else 0)
    img[y + h - 1][px] = pupil
    img[y + h - 2][px] = pupil


def sprout(frame):
    img = new()
    P = {
        "stand": (9.0, 6.0, 5.3, [(4, 6, 14), (9, 11, 14)], 0),
        "walk1": (8.5, 6.0, 5.3, [(1, 3, 13), (10, 12, 14)], -1),
        "walk2": (9.2, 6.1, 5.2, [(5, 7, 14), (8, 10, 14)], 1),
        "jump": (8.0, 5.4, 5.9, [(3, 5, 14), (8, 10, 13)], -2),
        "fall": (8.6, 6.4, 5.0, [(2, 4, 13), (11, 13, 13)], 2),
        "hurt": (9.0, 6.0, 5.3, [(3, 5, 14), (10, 12, 14)], 2),
        "cheer": (8.4, 5.8, 5.6, [(4, 6, 14), (9, 11, 14)], -2),
    }
    cy, rx, ry, feet, leaf = P[frame]
    for (x0, x1, y) in feet:
        rect(img, x0, y, x1, y + 1, 7)
        img[y + 1][x0] = 0
    ellipse(img, 7.5, cy, rx, ry, lit(2, 3, 4, 5))
    top = int(cy - ry)
    # sprout: stem and two leaves
    for y in range(max(0, top - 2), top + 1):
        img[y][7] = 2
    lc = 4.5 + (0.5 if leaf > 0 else 0)
    ellipse(img, lc, top - 1.2 + leaf * 0.25, 3.0, 1.5, lambda dx, dy, d: 4 if dy < 0 else 3)
    ellipse(img, 10.3, top - 1.6 - leaf * 0.25, 2.2, 1.2, lambda dx, dy, d: 4 if dy < 0 else 3)
    ey = int(cy - 2.5)
    if frame == "hurt":
        for (x, y) in ((8, ey), (10, ey + 2), (9, ey + 1), (10, ey), (8, ey + 2)):
            img[y][x] = 1
        for (x, y) in ((11, ey), (13, ey + 2), (12, ey + 1), (13, ey), (11, ey + 2)):
            img[y][x] = 1
        img[ey + 4][10] = img[ey + 4][11] = 1
        img[ey + 5][10] = img[ey + 5][11] = 6
    elif frame == "cheer":
        for x in (8, 9, 11, 12):
            img[ey + 1][x] = 1
        img[ey][8 + 0] = 0 if False else img[ey][8]
        img[ey + 0][9] = 1
        img[ey + 0][12] = 1
        img[ey + 3][9] = img[ey + 3][12] = 1
        img[ey + 4][10] = img[ey + 4][11] = 1
        img[ey + 2][13] = 6
        img[ey + 2][7] = 6
    else:
        eye(img, 8, ey, 3)
        eye(img, 11, ey, 3)
        img[ey + 3][13] = 6
        img[ey + 4][10] = 1
        img[ey + 4][11] = 1
    return outline(img, 1)


def beetle(frame):
    img = new()
    if frame < 2:
        legs = [(3, 13), (7, 13), (11, 13)]
        for i, (x, y) in enumerate(legs):
            off = (1 if (i + frame) % 2 else -1)
            line(img, x, y, x + off, 15, 1)
        ellipse(img, 13, 10.5, 2.7, 2.4, solid(1))
        img[9][14] = 2
        img[10][14] = 2
        line(img, 13, 8, 15, 6, 1)

        def shell(dx, dy, d):
            if dy > 0.45:
                return 0
            return lit(3, 3, 4, 2)(dx, dy, d)
        ellipse(img, 7.5, 11.5, 6.5, 8, shell)
        for (x, y) in ((4, 9), (9, 7), (10, 11), (5, 6)):
            img[y][x] = 1
        for y in range(5, 15):
            if img[y][7] in (3, 4):
                img[y][7] = 1
    else:
        ellipse(img, 8, 13.5, 7, 3, lambda dx, dy, d: 3 if dy > -0.3 else 4)
        for (x, y) in ((13, 12), (14, 13), (13, 14), (14, 12)):
            img[y][x] = 2
        for (x, y) in ((4, 13), (9, 12)):
            img[y][x] = 1
    return outline(img, 1)


def hopper(frame):
    img = new()
    if frame == 0:
        cy, rx, ry = 11, 6.5, 4.6
    elif frame == 1:
        cy, rx, ry = 12, 7.0, 3.7
    else:
        cy, rx, ry = 8.5, 6.0, 4.4
    if frame == 2:
        line(img, 5, 11, 1, 15, 5)
        line(img, 6, 11, 2, 15, 5)
        line(img, 11, 11, 13, 15, 5)
    else:
        ellipse(img, 3.5, cy + 2.5, 3.2, 2.2, lit(5, 5, 6))
        rect(img, 10, 14, 13, 15, 5)

    def body(dx, dy, d):
        if dy > 0.35 and dx > -0.3:
            return 7
        return lit(5, 5, 6, 2)(dx, dy, d)
    ellipse(img, 7.5, cy, rx, ry, body)
    ey = int(cy - ry - 1)
    for ex in (9, 12):
        ellipse(img, ex + 1, ey + 1.5, 1.9, 1.9, lit(5, 6, 6))
        img[ey + 1][ex] = 2
        img[ey + 1][ex + 1] = 2
        img[ey + 2][ex] = 2
        img[ey + 2][ex + 1] = 1
    for x in range(10, 15):
        img[int(cy) + 1][x] = 1
    return outline(img, 1)


def bee(frame):
    img = new()
    wy = 4.5 if frame == 0 else 6.5
    wr = 2.6 if frame == 0 else 1.6
    ellipse(img, 6.5, wy, 3.4, wr, solid(2))
    ellipse(img, 9.5, wy + 0.5, 2.4, wr * 0.8, solid(2))
    body = new()

    def f(dx, dy, d):
        return 7 if dy < 0.4 else 4
    ellipse(body, 6.5, 10.5, 5.5, 3.8, f)
    for x in (4, 7):
        for y in range(16):
            if body[y][x]:
                body[y][x] = 1
    for y in range(16):
        if body[y][1] or body[y][2]:
            pass
    body[10][0] = 1
    body[11][0] = 1
    overlay(img, body)
    ellipse(img, 12.5, 9.5, 2.8, 2.8, solid(1))
    img[8][13] = img[9][13] = 2
    img[9][14] = 2
    line(img, 13, 6, 14, 4, 1)
    return outline(img, 1)


def thistle(frame):
    img = new()
    for a in range(10):
        ang = (a + frame * 0.5) * TAU / 10
        for r in (5.6, 6.6, 7.4):
            x = int(round(7.5 + r * math.cos(ang) - .5))
            y = int(round(8.5 + r * math.sin(ang) - .5))
            if 0 <= y <= 13:
                put(img, x, y, 4 if r < 7 else 5)
    ellipse(img, 7.5, 8.5, 5.2, 5.2, lit(2, 3, 4))
    ellipse(img, 4, 14.5, 3.4, 1.5, solid(6))
    ellipse(img, 11, 14.5, 3.4, 1.5, solid(6))
    for ex in (8, 11):
        img[8][ex] = 5
        img[9][ex] = 5
        img[8][ex + 1] = 5
        img[9][ex + 1] = 1
    img[7][8] = img[6][7] = 1
    img[7][12] = img[6][13] = 1
    img[11][10] = img[11][11] = 1
    return outline(img, 1)


def thorne(frame):
    img = new()
    cy, rx, ry = 9.5, 6.0, 5.4
    if frame == 2:
        cy, rx, ry = 8.5, 5.4, 6.0
    if frame == 3:
        cy, rx, ry = 12.0, 7.0, 3.8
    if frame < 3:
        fx = [(3, 5), (10, 12)] if frame != 1 else [(5, 7), (8, 10)]
        for (x0, x1) in fx:
            rect(img, x0, 14 if frame != 2 else 13, x1, 15 if frame != 2 else 14, 1)
    # thorns on the back and the crown
    for deg in (-160, -130, -100, -70, -40, 170, 140):
        a = math.radians(deg)
        for r, c in ((ry + 0.3, 6), (ry + 1.4, 6)):
            x = int(round(7.5 + (rx + (r - ry)) * math.cos(a) - .5))
            y = int(round(cy + r * math.sin(a) - .5))
            put(img, x, y, c)
    ellipse(img, 7.5, cy, rx, ry, lit(2, 3, 4))
    ey = int(cy - 2)
    if frame == 3:
        for ex in (8, 11):
            img[ey + 1][ex] = 5
            img[ey + 1][ex + 1] = 5
            img[ey][ex + 1] = 1
        for x in range(9, 13):
            img[ey + 3][x] = 1
    else:
        for ex in (8, 11):
            img[ey][ex] = 7
            img[ey][ex + 1] = 7
            img[ey + 1][ex] = 7
            img[ey + 1][ex + 1] = 1
        img[ey - 1][8] = img[ey - 1][12] = 1
        img[ey - 1][9] = img[ey - 1][11] = 1 if frame else img[ey - 1][9]
        for x in range(8, 14):
            img[ey + 3][x] = 1
            img[ey + 4][x] = 5 if x % 2 else 1
    return outline(img, 1)


def poof(frame):
    img = new()
    R = (2.5, 4.5, 6.0)[frame]
    pr = (3.0, 2.6, 1.6)[frame]
    for k in range(6):
        a = k * TAU / 6 + frame * 0.4
        ellipse(img, 8 + R * math.cos(a), 8 + R * math.sin(a), pr, pr,
                lambda dx, dy, d: 5 if d < 0.4 else (4 if frame < 2 else 3))
    if frame == 0:
        ellipse(img, 8, 8, 3, 3, solid(5))
    return outline(img, 2) if frame < 2 else img


def spark(frame):
    img = new()
    L = 6 if frame == 0 else 3
    for k in range(-L, L + 1):
        c = 6 if abs(k) > 1 else 5
        put(img, 7 + k, 7, c)
        put(img, 7, 7 + k, c)
        put(img, 8 + k, 8, c) if frame == 0 and abs(k) < 3 else None
    if frame == 0:
        for k in (-2, 2):
            put(img, 7 + k, 7 + k, 6)
            put(img, 7 + k, 7 - k, 6)
    return img


DIG3 = {"0": ["XXX", "X.X", "X.X", "X.X", "XXX"], "1": [".X.", "XX.", ".X.", ".X.", "XXX"],
        "2": ["XXX", "..X", "XXX", "X..", "XXX"], "5": ["XXX", "X..", "XXX", "..X", "XXX"],
        "U": ["X.X", "X.X", "X.X", "X.X", "XXX"], "P": ["XXX", "X.X", "XXX", "X..", "X.."]}
POINTS = ["100", "200", "500", "1000", "1UP"]


def points(s):
    img = new(16, 8)
    x0 = (16 - (len(s) * 4 - 1)) // 2
    for i, ch in enumerate(s):
        g = DIG3[ch]
        for y in range(5):
            for x in range(3):
                if g[y][x] == "X":
                    img[1 + y][x0 + i * 4 + x] = 5 if y < 2 else 4
    return outline(img, 1, diag=True)


def build_sprites():
    ts = Tileset("tileset:sprites", "Sprites")
    frames = []
    for i, f in enumerate(PLAYER_FRAMES):
        ts.put_meta(SP_PLAYER + i * 4, sprout(f), PAL_PLAYER)
        frames.append(("player_" + f, SP_PLAYER + i * 4, PAL_PLAYER))
    for i in range(3):
        ts.put_meta(SP_BEETLE + i * 4, beetle(i), PAL_CRITTER)
        frames.append(("beetle%d" % i, SP_BEETLE + i * 4, PAL_CRITTER))
        ts.put_meta(SP_HOPPER + i * 4, hopper(i), PAL_CRITTER)
        frames.append(("hopper%d" % i, SP_HOPPER + i * 4, PAL_CRITTER))
        ts.put_meta(SP_POOF + i * 4, poof(i), PAL_FX)
        frames.append(("poof%d" % i, SP_POOF + i * 4, PAL_FX))
    for i in range(2):
        ts.put_meta(SP_BEE + i * 4, bee(i), PAL_CRITTER)
        frames.append(("bee%d" % i, SP_BEE + i * 4, PAL_CRITTER))
        ts.put_meta(SP_THISTLE + i * 4, thistle(i), PAL_SPIKY)
        frames.append(("thistle%d" % i, SP_THISTLE + i * 4, PAL_SPIKY))
        ts.put_meta(SP_SPARK + i * 4, spark(i), PAL_FX)
        frames.append(("spark%d" % i, SP_SPARK + i * 4, PAL_FX))
    for i in range(4):
        ts.put_meta(SP_THORNE + i * 4, thorne(i), PAL_THORNE)
        frames.append(("thorne%d" % i, SP_THORNE + i * 4, PAL_THORNE))
    for i, s in enumerate(POINTS):
        ts.put_big(SP_POINTS + i * 2, points(s), PAL_SPARK)
    return ts, frames


# ===========================================================================
# UI tileset (bank 3)
# ===========================================================================
UI_BLANK, UI_PANEL, UI_BERRY, UI_LIFE, UI_CLOCK, UI_GEM = 0, 1, 2, 3, 4, 5
UI_BOX0 = 8               # 8..15: TL T TR L R BL B BR
UI_ARROW_L, UI_ARROW_R = 16, 17
UI_LEAF_L, UI_LEAF_R = 18, 19
UI_TWINKLE = 22           # 22, 23
UI_DOT = 24
BOX_NAMES = ("TL", "T", "TR", "L", "R", "BL", "B", "BR")


def ui_font(ts):
    video = json.load(open(os.path.join(SDK, "specs/video.json")))
    glyphs = video["chr"]["default"]["glyphs"]
    GRAD = [5, 5, 5, 6, 6, 7, 7, 7]
    for code in range(32, 96):
        rows = bytes.fromhex(glyphs[code])
        t = new(8, 8)
        if code != 32:
            for y in range(8):
                for x in range(8):
                    if (rows[y] >> x) & 1:
                        t[y][x] = GRAD[y]
        ts.put(code, t, PAL_UI)


def ui_tiles(ts):
    ts.put(UI_BLANK, new(8, 8), PAL_UI)
    ts.put(UI_PANEL, new(8, 8), PAL_HUD)
    # HUD icons in PAL_HUD (1 black, 2 red, 3 green, 4 gold, 5 white)
    ts.put(UI_BERRY, from_ascii(["...33...",
                                 "..3.3...",
                                 ".11211..",
                                 "1225221.",
                                 "1222221.",
                                 "1222221.",
                                 ".12221..",
                                 "..111..."], {".": 0, "1": 1, "2": 2, "3": 3, "5": 5}), PAL_HUD)
    ts.put(UI_LIFE, from_ascii(["...33...",
                                "..3..3..",
                                ".133331.",
                                "13553551",
                                "13513511",
                                "13333331",
                                ".133331.",
                                "..4..4.."], {".": 0, "1": 1, "3": 3, "4": 4, "5": 5}), PAL_HUD)
    ts.put(UI_CLOCK, from_ascii(["..1111..",
                                 ".155551.",
                                 "15551551",
                                 "15551551",
                                 "15511551",
                                 "15555551",
                                 ".155551.",
                                 "..1111.."], {".": 0, "1": 1, "5": 5}), PAL_HUD)
    ts.put(UI_GEM, from_ascii(["........",
                               ".111111.",
                               "15554451",
                               ".154451.",
                               "..1451..",
                               "...11...",
                               "........",
                               "........"], {".": 0, "1": 1, "4": 4, "5": 5}), PAL_HUD)
    # box frame: a rounded twig with leaves at the corners (PAL_UI)
    PROF = [0, 2, 3, 4, 3, 2, 0, 0]

    def corner(x, y):
        dx, dy = x - 5.5, y - 5.5
        r = math.hypot(dx, dy) if (x < 6 and y < 6) else None
        if r is not None:
            if 1.5 <= r <= 4.5:
                return PROF[int(round(r)) + 1] if int(round(r)) + 1 < 8 else 0
            return 0
        return PROF[min(x, y)]
    ts.put(UI_BOX0 + 0, [[corner(x, y) for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 1, [[PROF[y] for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 2, [[corner(7 - x, y) for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 3, [[PROF[x] for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 4, [[PROF[7 - x] for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 5, [[corner(x, 7 - y) for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 6, [[PROF[7 - y] for x in range(8)] for y in range(8)], PAL_UI)
    ts.put(UI_BOX0 + 7, [[corner(7 - x, 7 - y) for x in range(8)] for y in range(8)], PAL_UI)
    al = new(8, 8)
    for y in range(8):
        for x in range(8):
            h = abs(y - 3.5)
            if 0.5 <= y <= 6.5 and x >= 1 + h * 1.15 and x <= 6:
                al[y][x] = 5 if y < 3 else 6 if y < 5 else 7
    ts.put(UI_ARROW_L, al, PAL_UI)
    ts.put(UI_ARROW_R, mirror(al), PAL_UI)
    leaf = new(8, 8)
    ellipse(leaf, 4, 4, 3.6, 2.2, lambda dx, dy, d: 3 if dy < 0 else 2)
    for x in range(1, 7):
        leaf[4][x] = 4 if x < 5 else leaf[4][x]
    leaf[5][0] = 2
    leaf[6][0] = 2
    ts.put(UI_LEAF_L, leaf, PAL_UI)
    ts.put(UI_LEAF_R, mirror(leaf), PAL_UI)
    tw1 = new(8, 8)
    tw1[3][3] = 5
    tw1[2][3] = tw1[4][3] = tw1[3][2] = tw1[3][4] = 4
    ts.put(UI_TWINKLE, tw1, PAL_UI)
    tw2 = new(8, 8)
    tw2[5][5] = 4
    ts.put(UI_TWINKLE + 1, tw2, PAL_UI)
    dot = new(8, 8)
    dot[3][3] = dot[3][4] = dot[4][3] = dot[4][4] = 6
    ts.put(UI_DOT, dot, PAL_UI)


# ---- the SPROUT logo --------------------------------------------------------
LOGO_GLYPHS = {
    "S": [".XXXXXX.", "XXXXXXXX", "XX....XX", "XX......", "XXXXXXX.",
          ".XXXXXXX", "......XX", "XX....XX", "XXXXXXXX", ".XXXXXX."],
    "P": ["XXXXXXX.", "XXXXXXXX", "XX....XX", "XX....XX", "XXXXXXXX",
          "XXXXXXX.", "XX......", "XX......", "XX......", "XX......"],
    "R": ["XXXXXXX.", "XXXXXXXX", "XX....XX", "XX....XX", "XXXXXXX.",
          "XXXXXX..", "XX..XX..", "XX...XX.", "XX....XX", "XX....XX"],
    "O": [".XXXXXX.", "XXXXXXXX", "XX....XX", "XX....XX", "XX....XX",
          "XX....XX", "XX....XX", "XX....XX", "XXXXXXXX", ".XXXXXX."],
    "U": ["XX....XX", "XX....XX", "XX....XX", "XX....XX", "XX....XX",
          "XX....XX", "XX....XX", "XX....XX", "XXXXXXXX", ".XXXXXX."],
    "T": ["XXXXXXXX", "XXXXXXXX", "...XX...", "...XX...", "...XX...",
          "...XX...", "...XX...", "...XX...", "...XX...", "...XX..."],
}
LOGO_CELL = 4
LOGO_COLS, LOGO_ROWS = 34, 7
LOGO_COL, LOGO_ROW = 3, 1


def logo_bitmap():
    W, H = LOGO_COLS * 8, LOGO_ROWS * 8
    mask = [[0] * W for _ in range(H)]
    x0, y0 = 6, 12
    lx = x0
    for li, ch in enumerate("SPROUT"):
        g = LOGO_GLYPHS[ch]
        bob = (2, 0, 3, 1, 0, 2)[li]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "X":
                    for yy in range(LOGO_CELL):
                        for xx in range(LOGO_CELL):
                            mask[y0 + bob + r * LOGO_CELL + yy][lx + c * LOGO_CELL + xx] = 1
        lx += len(g[0]) * LOGO_CELL + 10
    # round the convex corners of every letter cell block
    rnd = [row[:] for row in mask]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if mask[y][x]:
                n = mask[y - 1][x] + mask[y + 1][x] + mask[y][x - 1] + mask[y][x + 1]
                if n <= 2 and (mask[y - 1][x] + mask[y + 1][x]) == 1 and (mask[y][x - 1] + mask[y][x + 1]) == 1:
                    rnd[y][x] = 0
    mask = rnd

    def m(x, y):
        return 0 <= x < W and 0 <= y < H and mask[y][x]
    img = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not mask[y][x]:
                for k in (1, 2, 3):
                    if m(x - k // 2, y - k):
                        img[y][x] = 2
                        break
    for y in range(H):
        for x in range(W):
            if not mask[y][x]:
                continue
            if not m(x, y - 1) or not m(x - 1, y):
                c = 6
            elif not m(x, y + 1) or not m(x + 1, y):
                c = 3
            elif not m(x, y - 2) or not m(x - 2, y):
                c = 5
            else:
                c = 4 if (y + x // 6) % 9 else 5
            img[y][x] = c
    # leaf sprouting from the O, and a berry dot on the T
    ox = x0 + 3 * (8 * LOGO_CELL + 10) + 4 * LOGO_CELL
    for y in range(3, 12):
        img[y][ox] = 3
        img[y][ox + 1] = 4
    for (cx, cy, rx, ry) in ((ox - 6, 5, 6, 2.6), (ox + 8, 3.5, 5, 2.2)):
        for y in range(H):
            for x in range(W):
                dx, dy = (x + .5 - cx) / rx, (y + .5 - cy) / ry
                if dx * dx + dy * dy <= 1:
                    img[y][x] = 5 if dy < 0 else 4
    out = [row[:] for row in img]
    for y in range(H):
        for x in range(W):
            if img[y][x] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H and img[yy][xx] and img[yy][xx] != 2:
                        out[y][x] = 1
                        break
    return out


def build_logo(ui):
    bmp = logo_bitmap()
    nxt = 96
    seen = {}
    cells = []
    for tr in range(LOGO_ROWS):
        for tc in range(LOGO_COLS):
            t = [row[tc * 8:tc * 8 + 8] for row in bmp[tr * 8:tr * 8 + 8]]
            if not any(any(r) for r in t):
                continue
            key = tuple(tuple(r) for r in t)
            if key not in seen:
                assert nxt < 256, "logo needs too many tiles"
                ui.put(nxt, t, PAL_LOGO)
                seen[key] = nxt
                nxt += 1
            cells.append((tc, tr, seen[key]))
    return cells, nxt - 96


def build_ui():
    ts = Tileset("tileset:ui", "UI")
    ui_tiles(ts)
    ui_font(ts)
    return ts


# ===========================================================================
# Backgrounds
# ===========================================================================
class Screen:
    W, H = 40, 25

    def __init__(self, fill=UI_BLANK, bank=PAL_UI, alt_id="tileset:world1"):
        self.alt_id = alt_id
        self.cells = [[dict(tile=fill, paletteBank=bank, flipX=False, flipY=False, priority=False, chrAlt=False)
                       for _ in range(self.W)] for _ in range(self.H)]

    def set(self, c, r, tile, bank=PAL_UI, alt=False, fx=False):
        if 0 <= c < self.W and 0 <= r < self.H:
            self.cells[r][c] = dict(tile=tile, paletteBank=bank, flipX=fx, flipY=False, priority=False,
                                    chrAlt=alt)

    def text(self, c, r, s, bank=PAL_UI):
        for i, ch in enumerate(s):
            self.set(c + i, r, ord(ch), bank)

    def center(self, r, s, bank=PAL_UI):
        c = (self.W - len(s)) // 2
        self.text(c, r, s, bank)
        return c

    def box(self, c0, r0, c1, r1, fill=None):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if r == r0:
                    t = 0 if c == c0 else 2 if c == c1 else 1
                elif r == r1:
                    t = 5 if c == c0 else 7 if c == c1 else 6
                elif c == c0:
                    t = 3
                elif c == c1:
                    t = 4
                else:
                    if fill is not None:
                        self.set(c, r, fill)
                    continue
                self.set(c, r, UI_BOX0 + t)

    def block(self, c, r, base, bank):
        for i, (dx, dy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
            self.set(c + dx, r + dy, base + i, bank, alt=True)

    def asset(self, ident, name):
        return {"format": "clementina-background", "version": 1, "id": ident, "name": name,
                "width": self.W, "height": self.H, "tilesetId": "tileset:ui",
                "altTilesetId": self.alt_id,
                "cells": [cell for row in self.cells for cell in row]}


def build_title(logo):
    s = Screen()
    lay = {}
    # meadow sky everywhere, a few clouds
    for r in range(0, 26, 2):
        for c in range(0, 40, 2):
            s.block(c, r, T_SKY, PAL_SKY)
    for (c, r) in ((0, 2), (34, 0), (30, 9), (2, 11), (24, 12), (12, 10)):
        s.block(c, r, T_SKY2, PAL_SKY)
    for (tc, tr, t) in logo:
        s.set(LOGO_COL + tc, LOGO_ROW + tr, t, PAL_LOGO)
    # the sign board: TOP and PUSH START
    s.box(11, 9, 28, 15, fill=UI_BLANK)
    s.text(14, 11, "TOP", PAL_HI)
    lay["TITLE_TOP_COL"], lay["TITLE_TOP_ROW"] = 19, 11
    lay["TITLE_PRESS_COL"], lay["TITLE_PRESS_ROW"], lay["TITLE_PRESS_LEN"] = 12, 13, 16
    # the parade lane (sprites) runs on the grass at rows 17-18; ground below
    for c in range(0, 40, 2):
        v = 1
        s.block(c, 19, T_GROUND + v * 4, PAL_GROUND)
        s.block(c, 21, T_GROUND + 0, PAL_GROUND)
    for c in (2, 9, 31, 37):
        s.block(c, 17, T_DECOR1, PAL_SKY)
    lay["TITLE_LANE_Y"] = 17 * 8
    # credit strip
    for c in range(40):
        s.set(c, 23, UI_BLANK)
        s.set(c, 24, UI_BLANK)
    s.center(23, "AN ORIGINAL GAME FOR CLEMENTINA", PAL_UI)
    s.center(24, "Z JUMP   ENTER START", PAL_UI)
    return s, lay


def build_panel():
    s = Screen()
    s.box(2, 2, 37, 22)
    for (c, r) in ((2, 2), (37, 2), (2, 22), (37, 22)):
        pass
    for c in range(6, 35, 7):
        s.set(c, 2, UI_LEAF_L)
        s.set(c + 1, 2, UI_LEAF_R)
        s.set(c, 22, UI_LEAF_L)
        s.set(c + 1, 22, UI_LEAF_R)
    for (c, r, k) in ((5, 5, 0), (34, 6, 1), (6, 19, 1), (33, 18, 0), (19, 4, 1), (21, 20, 1)):
        s.set(c, r, UI_TWINKLE + k)
    return s


# ===========================================================================
# Output: art.inc
# ===========================================================================
def le_bytes(cols):
    out = []
    for c in cols:
        v = rgb(c)
        out += [v & 255, v >> 8]
    return out


def write_inc(lay):
    L = ["; Generated by tools/gen_art.py. Do not edit.", ""]

    def eq(n, v, cmt=None):
        L.append("%s = %d%s" % (n, v, ("  ; " + cmt) if cmt else ""))
    L.append("; World tiles (bank 4 CHR); a 16 x 16 block is 4 tiles TL TR BL BR")
    for n in ("T_SKY", "T_SKY2", "T_GROUND", "T_LEDGE", "T_SPRING", "T_SPRING_DN", "T_THORN", "T_CRUMBLE",
              "T_CRACK", "T_DECOR1", "T_DECOR2", "T_BERRY", "T_GEM", "T_DOOR", "T_DOOR_OPEN", "T_ICE"):
        eq(n, globals()[n])
    L.append("")
    L.append("; Palette banks")
    for n in ("PAL_UI", "PAL_HI", "PAL_HUD", "PAL_LOGO", "PAL_SKY", "PAL_GROUND", "PAL_LEDGE", "PAL_THORN",
              "PAL_ITEM", "PAL_DOOR", "PAL_PLAYER", "PAL_CRITTER", "PAL_SPIKY", "PAL_THORNE", "PAL_FX",
              "PAL_SPARK"):
        eq(n, globals()[n])
    L.append("")
    L.append("; Sprite tiles (bank 2 CHR); frame f of a 16 x 16 at BASE + f*4")
    for n in ("SP_PLAYER", "SP_BEETLE", "SP_HOPPER", "SP_BEE", "SP_THISTLE", "SP_THORNE", "SP_POOF", "SP_SPARK",
              "SP_POINTS"):
        eq(n, globals()[n])
    for i, f in enumerate(PLAYER_FRAMES):
        eq("PF_" + f.upper(), i)
    L.append("")
    L.append("; UI tiles (bank 3 CHR); the font sits at its ASCII codes 32-95")
    for n in ("UI_BLANK", "UI_PANEL", "UI_BERRY", "UI_LIFE", "UI_CLOCK", "UI_GEM", "UI_ARROW_L", "UI_ARROW_R",
              "UI_LEAF_L", "UI_LEAF_R", "UI_DOT"):
        eq(n, globals()[n])
    for i, n in enumerate(BOX_NAMES):
        eq("UI_BOX_" + n, UI_BOX0 + i)
    L.append("")
    L.append("; Title screen layout (scroll 0, 0)")
    for k in ("TITLE_PRESS_COL", "TITLE_PRESS_ROW", "TITLE_PRESS_LEN", "TITLE_TOP_COL", "TITLE_TOP_ROW",
              "TITLE_LANE_Y"):
        eq(k, lay[k])
    L.append("")
    tp = []
    for w in range(5):
        banks = world_banks(w)
        for b in range(4, 10):
            tp += le_bytes(banks[b])
    assert len(tp) == 480
    L.append("; 5 worlds x banks 4..9 x 8 colours, RGB565 little-endian (96 bytes a world)")
    L.append("theme_pal:")
    for i in range(0, len(tp), 16):
        L.append("  .byte " + ",".join("$%02X" % v for v in tp[i:i + 16]))
    L.append("")
    L.append("; berry shine: colour 5 of PAL_ITEM per world, 4 phases (RGB565 LE)")
    sh = []
    for w in range(5):
        base = WORLDS[w]["ITEM"]
        for c in (base[4], base[3], base[2], base[3]):
            sh += le_bytes([c])
    L.append("shine_pal:")
    L.append("  .byte " + ",".join("$%02X" % v for v in sh))
    L.append("")
    full = os.path.join(ROOT, "src/gen/art.inc")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write("\n".join(L) + "\n")


# ===========================================================================
# Previews (rendered back from the encoded CHR bytes)
# ===========================================================================
class Canvas:
    def __init__(self, w, h, bg=(40, 40, 48)):
        self.w, self.h = w, h
        self.p = [[bg] * w for _ in range(h)]

    def tile(self, tiles, t, pal, x0, y0, transparent=False, fx=False, fy=False):
        for y in range(8):
            for x in range(8):
                v = tiles[t][7 - y if fy else y][7 - x if fx else x]
                if transparent and v == 0:
                    continue
                if 0 <= x0 + x < self.w and 0 <= y0 + y < self.h:
                    self.p[y0 + y][x0 + x] = pal[v]

    def rect(self, x0, y0, w, h, c):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.p[y][x] = c

    def save(self, path, scale=1):
        rows = []
        for row in self.p:
            r = [px for px in row for _ in range(scale)]
            rows += [r] * scale
        write_png(path, self.w * scale, self.h * scale, rows)


def pal888(bank, world=0):
    return [rgb888(rgb(c)) for c in bank_colors(bank, world)]


def sheet(ts_tiles, banks, world, path):
    cv = Canvas(16 * 9 + 1, 16 * 9 + 1, (90, 90, 100))
    for t in range(256):
        cv.tile(ts_tiles, t, pal888(banks[t], world), 1 + (t % 16) * 9, 1 + (t // 16) * 9)
    cv.save(path, 4)


def draw_meta(cv, tiles, base, bank, x, y, fx=False, world=0):
    pal = pal888(bank, world)
    for i in range(4):
        tx, ty = i & 1, i >> 1
        px = x + ((1 - tx) if fx else tx) * 8
        cv.tile(tiles, base + i, pal, px, y + ty * 8, transparent=True, fx=fx)


def draw_screen(cv, scr, ui_tiles, alt_tiles, world=0):
    for r in range(25):
        for c in range(40):
            cell = scr.cells[r][c]
            tiles = alt_tiles if cell["chrAlt"] else ui_tiles
            cv.tile(tiles, cell["tile"], pal888(cell["paletteBank"], world), c * 8, r * 8, fx=cell["flipX"])


def previews(ui, sprites, terrains, title, panel, frames):
    out = os.path.join(ROOT, "tools/previews")
    os.makedirs(out, exist_ok=True)
    ui_t = decode_chr(ui.chr())
    sp_t = decode_chr(sprites.chr())
    tt = [decode_chr(t.chr()) for t in terrains]
    sheet(ui_t, ui.banks, 0, os.path.join(out, "sheet_ui.png"))
    sheet(sp_t, sprites.banks, 0, os.path.join(out, "sheet_sprites.png"))
    for w in range(5):
        sheet(tt[w], terrains[w].banks, w, os.path.join(out, "sheet_world%d.png" % (w + 1)))
    cv = Canvas(320, 200)
    draw_screen(cv, title, ui_t, tt[0])
    for i, ch in enumerate("020000"):
        cv.tile(ui_t, ord(ch), pal888(PAL_HI), (19 + i) * 8, 11 * 8)
    for i, ch in enumerate("PUSH START"):
        cv.tile(ui_t, ord(ch), pal888(PAL_HI), (15 + i) * 8, 13 * 8)
    draw_meta(cv, sp_t, SP_PLAYER + 4, PAL_PLAYER, 200, 136)
    draw_meta(cv, sp_t, SP_THORNE, PAL_THORNE, 150, 136)
    cv.save(os.path.join(out, "title.png"), 3)
    cv = Canvas(320, 200)
    draw_screen(cv, panel, ui_t, tt[0])
    cv.save(os.path.join(out, "panel.png"), 3)
    # every sprite frame, both facings, on each world's sky
    cv = Canvas(len(frames) * 20 + 4, 5 * 40 + 4, (60, 60, 72))
    for w in range(5):
        sky = pal888(PAL_SKY, w)[0]
        cv.rect(0, 2 + w * 40, len(frames) * 20 + 4, 38, sky)
        for i, (name, base, bank) in enumerate(frames):
            draw_meta(cv, sp_t, base, bank, 4 + i * 20, 4 + w * 40)
            draw_meta(cv, sp_t, base, bank, 4 + i * 20, 22 + w * 40, fx=True)
    cv.save(os.path.join(out, "sprites.png"), 3)


# ===========================================================================
def main():
    bank_ids = []
    keep = set()
    for b in range(16):
        cols = bank_colors(b, 0)
        assert len(cols) == 8, b
        name = PALETTE_NAMES[b]
        pid = "palette:" + name
        bank_ids.append(pid)
        fn = "assets/palettes/%s.palette.json" % name
        keep.add(os.path.basename(fn))
        write_json(fn, {"format": "clementina-palette", "version": 1, "id": pid,
                        "name": "".join(p.capitalize() for p in name.split("-")),
                        "colors": [rgb(c) for c in cols]})
    pdir = os.path.join(ROOT, "assets/palettes")
    for f in os.listdir(pdir):
        if f.endswith(".palette.json") and f not in keep:
            os.remove(os.path.join(pdir, f))
    write_json("assets/palette-configs/main.palette-config.json", {
        "format": "clementina-palette-config", "version": 1, "id": "palette-config:main",
        "name": "Main", "banks": bank_ids})

    terrains = [build_terrain(w) for w in range(5)]
    sprites, frames = build_sprites()
    ui = build_ui()
    logo, nlogo = build_logo(ui)
    title, lay = build_title(logo)
    panel = build_panel()
    for ts in terrains + [sprites, ui]:
        fname = ts.ident.split(":")[1]
        write_json("assets/tilesets/%s.tileset.json" % fname, ts.asset())
    write_json("assets/backgrounds/title.background.json", title.asset("background:title", "Title"))
    write_json("assets/backgrounds/panel.background.json", panel.asset("background:panel", "Panel"))
    write_inc(lay)
    print("logo tiles: %d (UI tiles 96..%d)" % (nlogo, 95 + nlogo))
    if "--no-preview" not in sys.argv:
        previews(ui, sprites, terrains, title, panel, frames)
        print("previews in tools/previews/")


if __name__ == "__main__":
    main()
