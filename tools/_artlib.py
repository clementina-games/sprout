"""Shared image, tileset and PNG helpers for tools/gen_art.py (standard library only)."""
import json
import math
import os
import random
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SDK = os.environ.get("CLEMENTINA_SDK") or os.path.join(os.path.dirname(os.path.dirname(ROOT)), "clementina-sdk")
TAU = 2 * math.pi


def write_json(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
        f.write("\n")


def rgb(hexstr):
    v = int(hexstr.lstrip("#"), 16)
    r, g, b = (v >> 16) & 255, (v >> 8) & 255, v & 255
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def rgb888(c565):
    r, g, b = (c565 >> 11) & 31, (c565 >> 5) & 63, c565 & 31
    return ((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2))


# ===========================================================================
# Image helpers (images are lists of rows of colour indexes)
# ===========================================================================
def new(w=16, h=16, v=0):
    return [[v] * w for _ in range(h)]


def copy(img):
    return [row[:] for row in img]


def mirror(img):
    return [row[::-1] for row in img]


def flipv(img):
    return [row[:] for row in img[::-1]]


def rotate_cw(img):
    return [list(r) for r in zip(*img[::-1])]


def outline(img, col, diag=False, wrap=False):
    h, w = len(img), len(img[0])
    out = copy(img)
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    if diag:
        nb += [(1, 1), (-1, -1), (1, -1), (-1, 1)]
    for y in range(h):
        for x in range(w):
            if img[y][x]:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if wrap:
                    xx, yy = xx % w, yy % h
                if 0 <= xx < w and 0 <= yy < h and img[yy][xx] and img[yy][xx] != col:
                    out[y][x] = col
                    break
    return out


def from_ascii(rows, cmap):
    return [[cmap[ch] for ch in r] for r in rows]


def line(img, x0, y0, x1, y1, c, wrap=False):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = int(round(x0 + (x1 - x0) * i / n))
        y = int(round(y0 + (y1 - y0) * i / n))
        put(img, x, y, c, wrap)


def put(img, x, y, c, wrap=False):
    h, w = len(img), len(img[0])
    if wrap:
        img[y % h][x % w] = c
    elif 0 <= x < w and 0 <= y < h:
        img[y][x] = c


def quads(img16):
    return [[row[ox:ox + 8] for row in img16[oy:oy + 8]] for (ox, oy) in ((0, 0), (8, 0), (0, 8), (8, 8))]


# ===========================================================================
# Tilesets
# ===========================================================================
class Tileset:
    def __init__(self, ident, name):
        self.ident, self.name = ident, name
        self.tiles = [new(8, 8) for _ in range(256)]
        self.banks = [0] * 256
        self.used = [False] * 256

    def put(self, t, img8, bank):
        assert not self.used[t], (self.ident, t)
        assert len(img8) == 8 and all(len(r) == 8 for r in img8)
        assert all(0 <= v < 8 for r in img8 for v in r)
        self.tiles[t] = copy(img8)
        self.banks[t] = bank
        self.used[t] = True

    def put_meta(self, base, img16, bank):
        for i, q in enumerate(quads(img16)):
            self.put(base + i, q, bank)

    def put_big(self, base, img, bank):
        """Any w x h image (multiples of 8) as row-major tiles."""
        tw, th = len(img[0]) // 8, len(img) // 8
        for ty in range(th):
            for tx in range(tw):
                self.put(base + ty * tw + tx, [row[tx * 8:tx * 8 + 8] for row in img[ty * 8:ty * 8 + 8]], bank)

    def chr(self):
        out = [0] * 6144
        for t in range(256):
            for y in range(8):
                for p in range(3):
                    v = 0
                    for x in range(8):
                        if (self.tiles[t][y][x] >> p) & 1:
                            v |= 1 << x
                    out[p * 2048 + t * 8 + y] = v
        return out

    def asset(self):
        return {"format": "clementina-tileset", "version": 1, "id": self.ident, "name": self.name,
                "bpp": 3, "chr": self.chr(),
                "authoring": {"tilePaletteBanks": self.banks, "compositions": []}}


def decode_chr(chr_bytes):
    tiles = []
    for t in range(256):
        tile = []
        for y in range(8):
            row = []
            for x in range(8):
                v = 0
                for p in range(3):
                    if (chr_bytes[p * 2048 + t * 8 + y] >> x) & 1:
                        v |= 1 << p
                row.append(v)
            tile.append(row)
        tiles.append(tile)
    return tiles


def hash01(*a):
    h = 2166136261
    for v in a:
        h = ((h ^ (v & 0xffffffff)) * 16777619) & 0xffffffff
    h ^= h >> 13
    h = (h * 1274126177) & 0xffffffff
    return (h & 0xffff) / 65536.0

def write_png(path, w, h, pixels):
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in pixels)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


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


