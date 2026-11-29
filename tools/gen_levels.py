#!/usr/bin/env python3
"""Checks and encodes the SPROUT stages.

Run from anywhere:  python3 tools/gen_levels.py [--no-preview]

Reads tools/levels.txt, checks every stage (shape, rules, and a reachability
search that runs the engine's own player physics, ported below), writes
src/gen/levels.inc and, unless --no-preview, a picture of every stage in
tools/previews/levels/.

Python 3, standard library only, deterministic.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS, ROWS = 16, 12

# cell types (a nibble each in the level data)
EMPTY, SKY2, GROUND, LEDGE, SPRING, THORN, CRUMBLE, DECOR1, DECOR2, BERRY, GEM, ICE = range(12)
CHARS = {".": EMPTY, "#": GROUND, "=": LEDGE, "^": SPRING, "x": THORN, "%": CRUMBLE, "f": DECOR1,
         "v": DECOR2, "o": BERRY, "*": GEM, "-": ICE}
ENEMIES = {"b": 0, "h": 1, "e": 2, "t": 3, "T": 4}
ENEMY_NAMES = ["beetle", "hopper", "bee", "thistle", "thorne"]
MAX_ENEMIES = 7
TOP = {GROUND, LEDGE, SPRING, CRUMBLE, ICE}          # can stand on
SOLID = {GROUND, CRUMBLE, ICE}                       # blocks sides and heads

# ---------------------------------------------------------------------------
# Physics: the engine's numbers (units of 1/16 pixel per frame)
# ---------------------------------------------------------------------------
WALK_MAX = 24
ACCEL = 2
DECEL = 3
AIR_DECEL = 1
TURN = 4
GRAVITY = 4
FALL_MAX = 80
JUMP_V = -84
JUMP_CUT = -24
SPRING_HI = -124
SPRING_LO = -100
X_MAX = 243
COYOTE = 6


def parse():
    levels = []
    cur = None
    for raw in open(os.path.join(ROOT, "tools/levels.txt")):
        line = raw.rstrip("\n")
        if line.startswith("== ") and line[3:4].isdigit():
            # == W-S NAME | time=NNN
            head, _, opts = line[2:].partition("|")
            ident, _, name = head.strip().partition(" ")
            w, s = ident.split("-")
            cur = dict(world=int(w) - 1, stage=int(s), name=name.strip(), rows=[], time=150)
            for o in opts.split():
                k, v = o.split("=")
                cur[k] = int(v)
            levels.append(cur)
        elif cur is not None and line.strip() and not line.startswith(";"):
            cur["rows"].append(line.strip())
    return levels


def build(lv):
    rows = lv["rows"]
    ident = "%d-%d" % (lv["world"] + 1, lv["stage"])
    assert len(rows) == ROWS, (ident, "rows", len(rows))
    grid = [[EMPTY] * COLS for _ in range(ROWS)]
    enemies, player, door = [], None, None
    for r, row in enumerate(rows):
        assert len(row) == COLS, (ident, r, row)
        for c, ch in enumerate(row):
            if ch in CHARS:
                grid[r][c] = CHARS[ch]
            elif ch in ENEMIES:
                enemies.append((ENEMIES[ch], c, r))
            elif ch == "P":
                assert player is None, ident
                player = (c, r)
            elif ch == "D":
                assert door is None, ident
                door = (c, r)
            else:
                raise ValueError("%s: bad char %r" % (ident, ch))
    assert player and door, ident
    assert door[1] >= 1 and grid[door[1] - 1][door[0]] == EMPTY, (ident, "door top must be empty")
    assert len(enemies) <= MAX_ENEMIES, (ident, "too many enemies")
    if lv["world"] != 4:
        assert not any(ICE in r for r in grid), (ident, "ice only in FROST")
    berries = sum(r.count(BERRY) for r in grid)
    assert 1 <= berries <= 40, (ident, berries)
    lv.update(grid=grid, enemies=enemies, player=player, door=door, berries=berries, ident=ident)
    # sky2 decoration on some open cells (clouds, roots, stars, snow)
    for r in range(ROWS - 2):
        for c in range(COLS):
            h = (c * 7 + r * 13 + lv["world"] * 5 + lv["stage"] * 3) % 23
            if grid[r][c] == EMPTY and h == 0 and (c, r) != player and (c, r) not in (door, (door[0], door[1] - 1)) \
                    and all((c, r) != (ec, er) for _, ec, er in enemies):
                grid[r][c] = SKY2
    return lv


class CrumbleView:
    """The grid with the crumbling blocks that have gone (28 frames after
    they started to crack) read as open."""
    def __init__(self, grid, crumbs, frame):
        self.grid, self.crumbs, self.frame = grid, crumbs, frame

    def __getitem__(self, r):
        row = self.grid[r]
        if not any(k[0] == r for k in self.crumbs):
            return row
        row = row[:]
        for (rr, c), f0 in self.crumbs.items():
            if rr == r and self.frame >= f0 + 28:
                row[c] = EMPTY
        return row


def cell(grid, x, y):
    if x < 0 or x > 255 or y < 0:
        return EMPTY
    r, c = y >> 4, x >> 4
    if r >= ROWS:
        return EMPTY
    return grid[r][c]


class Body:
    def __init__(self, x, y):
        self.x, self.y, self.xf, self.yf = x, y, 0, 0
        self.vx = self.vy = 0
        self.ground = True
        self.coyote = 0
        self.dead = False
        self.landed_on = None
        self.cut = False                  # a jump in progress: letting go cuts it


def step(grid, b, dirn, a_held, a_new, frame=0, crumbs=None):
    """One frame of the player's physics. Mirrors src/engine/player.s.
    crumbs, when given, maps a crumbling cell to the frame it started to
    crack (it is gone 28 frames later); frame is the current frame."""
    if crumbs is not None:
        grid = CrumbleView(grid, crumbs, frame)
    ice = b.ground and ICE in (cell(grid, b.x + 3, b.y + 16), cell(grid, b.x + 12, b.y + 16))
    # horizontal speed
    target = dirn * WALK_MAX
    if dirn:
        if b.vx * dirn < 0:
            acc = (1 if ice else TURN) if b.ground else (1 if ice else ACCEL)
        else:
            acc = 1 if ice else ACCEL
        if b.vx < target:
            b.vx = min(target, b.vx + acc)
        elif b.vx > target:
            b.vx = max(target, b.vx - acc)
    else:
        d = DECEL if b.ground else AIR_DECEL
        if ice:
            d = 1
        if b.vx > 0:
            b.vx = max(0, b.vx - d)
        elif b.vx < 0:
            b.vx = min(0, b.vx + d)
    # jump
    if a_new and (b.ground or b.coyote):
        b.vy = JUMP_V
        b.yf = 0
        b.ground = False
        b.coyote = 0
        b.cut = True
    if b.coyote:
        b.coyote -= 1
    # move x
    t = b.xf + b.vx
    n, b.xf = t >> 4, t & 15
    while n > 0:
        if b.x >= X_MAX or (((b.x + 13) & 15) == 0 and
                            (cell(grid, b.x + 13, b.y + 2) in SOLID or cell(grid, b.x + 13, b.y + 15) in SOLID)):
            b.vx = 0
            b.xf = 0
            break
        b.x += 1
        n -= 1
    while n < 0:
        if b.x == 0 or (((b.x + 3) & 15) == 0 and
                        (cell(grid, b.x + 2, b.y + 2) in SOLID or cell(grid, b.x + 2, b.y + 15) in SOLID)):
            b.vx = 0
            b.xf = 0
            break
        b.x -= 1
        n += 1
    # vertical
    if b.ground:
        if cell(grid, b.x + 3, b.y + 16) not in TOP and cell(grid, b.x + 12, b.y + 16) not in TOP:
            b.ground = False
            b.coyote = COYOTE
            b.vy = 0
    if not b.ground:
        if b.cut and b.vy < 0 and not a_held and b.vy < JUMP_CUT:
            b.vy = JUMP_CUT
        b.vy = min(FALL_MAX, b.vy + GRAVITY)
        t = b.yf + b.vy
        n, b.yf = t >> 4, t & 15
        while n > 0:
            if ((b.y + 16) & 15) == 0 and (b.y + 16) < ROWS * 16:
                l, r = cell(grid, b.x + 3, b.y + 16), cell(grid, b.x + 12, b.y + 16)
                if l in TOP or r in TOP:
                    if SPRING in (l, r):
                        b.vy = SPRING_HI if a_held else SPRING_LO
                        b.cut = False
                        b.yf = 0
                        b.landed_on = SPRING
                        n = 0
                        break
                    b.vy = 0
                    b.yf = 0
                    b.ground = True
                    b.cut = False
                    b.landed_on = l if l in TOP else r
                    break
            b.y += 1
            n -= 1
            if b.y >= ROWS * 16:
                b.dead = True
                return
        while n < 0:
            if b.y == 0 or (((b.y + 2) & 15) == 0 and
                            (cell(grid, b.x + 3, b.y + 1) in SOLID or cell(grid, b.x + 12, b.y + 1) in SOLID)):
                b.vy = 0
                b.yf = 0
                break
            b.y -= 1
            n += 1
    # crumbling blocks start to crack under the feet
    if crumbs is not None and b.ground:
        for fx in (b.x + 3, b.x + 12):
            if cell(grid, fx, b.y + 16) == CRUMBLE:
                k = ((b.y + 16) >> 4, fx >> 4)
                if k not in crumbs:
                    crumbs[k] = frame
    # thorns
    for (px, py) in ((b.x + 4, b.y + 14), (b.x + 11, b.y + 14), (b.x + 8, b.y + 8)):
        if cell(grid, px, py) == THORN and (py & 15) >= 6:
            b.dead = True


def touched(b):
    return [((b.x + 8) >> 4, (b.y + 5) >> 4), ((b.x + 8) >> 4, (b.y + 12) >> 4)]


# Actions: (direction held before the switch, jump?, frames A is held,
#           frame of the switch, direction after it, running start?)
ACTIONS = []
for d0 in (-1, 0, 1):
    for jump, hold in ((False, 0), (True, 99), (True, 5)):
        for sw, d1 in ((None, None), (14, 0), (10, -1), (10, 1), (24, -1), (24, 1)):
            if sw is not None and d1 == d0:
                continue
            for run in ((False, True) if d0 else (False,)):
                ACTIONS.append((d0, jump, hold, sw, d1, run))


def reach(lv):
    grid = lv["grid"]
    px, py = lv["player"]
    start = (px * 16, py * 16)
    seen = {start}
    todo = [start]
    got = set()
    while todo:
        sx, sy = todo.pop()
        for (d0, jump, hold, sw, d1, run) in ACTIONS:
            b = Body(sx, sy)
            if run:
                b.vx = d0 * WALK_MAX
            airborne = False
            moved = 0
            for f in range(150):
                dirn = d0 if (sw is None or f < sw) else d1
                a_new = jump and f == 0
                a_held = jump and f < hold
                ox = b.x
                b.landed_on = None
                step(grid, b, dirn, a_held, a_new)
                if b.dead:
                    break
                moved += abs(b.x - ox)
                for t in touched(b):
                    got.add(t)
                if not b.ground:
                    airborne = True
                if b.ground and (airborne or moved >= 8):
                    key = (b.x & ~3, b.y)
                    if key not in seen:
                        seen.add(key)
                        todo.append((b.x & ~3, b.y))
                    if airborne or moved >= 16:
                        break
    return got


def check(lv):
    got = reach(lv)
    grid = lv["grid"]
    problems = []
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] in (BERRY, GEM) and (c, r) not in got:
                problems.append("%s at (%d,%d) unreachable" % ("berry" if grid[r][c] == BERRY else "gem", c, r))
    dc, dr = lv["door"]
    if (dc, dr) not in got and (dc, dr - 1) not in got:
        problems.append("door unreachable")
    return problems


def encode(lv):
    out = [lv["world"], lv["time"], lv["player"][1] * 16 + lv["player"][0], lv["door"][1] * 16 + lv["door"][0],
           lv["berries"], len(lv["enemies"])]
    for (t, c, r) in lv["enemies"]:
        out += [t, r * 16 + c]
    flat = [v for row in lv["grid"] for v in row]
    for i in range(0, len(flat), 2):
        out.append(flat[i] << 4 | flat[i + 1])
    return out


def write_inc(levels):
    L = ["; Generated by tools/gen_levels.py from tools/levels.txt. Do not edit.", "",
         "NUM_LEVELS = %d" % len(levels), "",
         "; per stage: world, time (seconds), player cell, door cell (its bottom), berries,",
         "; enemy count, (kind, cell) per enemy, then 16 x 12 cells, two per byte (first high).",
         "; A cell index is row * 16 + column.", "",
         "level_lo: .lobytes " + ", ".join("LV%d" % i for i in range(len(levels))),
         "level_hi: .hibytes " + ", ".join("LV%d" % i for i in range(len(levels))), ""]
    for i, lv in enumerate(levels):
        b = encode(lv)
        L.append("LV%d: ; %s %s" % (i, lv["ident"], lv["name"]))
        for k in range(0, len(b), 16):
            L.append("  .byte " + ",".join("$%02X" % v for v in b[k:k + 16]))
    L.append("")
    L.append("; stage names")
    L.append("level_name_lo: .lobytes " + ", ".join("LN%d" % i for i in range(len(levels))))
    L.append("level_name_hi: .hibytes " + ", ".join("LN%d" % i for i in range(len(levels))))
    for i, lv in enumerate(levels):
        L.append('LN%d: .byte "%s", 0' % (i, lv["name"]))
    full = os.path.join(ROOT, "src/gen/levels.inc")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write("\n".join(L) + "\n")
    return sum(len(encode(lv)) for lv in levels)


def previews(levels):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gen_art as A
    out = os.path.join(ROOT, "tools/previews/levels")
    os.makedirs(out, exist_ok=True)
    worlds = [A.decode_chr(A.build_terrain(w).chr()) for w in range(5)]
    sprites, _ = A.build_sprites()
    sp = A.decode_chr(sprites.chr())
    base = {EMPTY: (A.T_SKY, A.PAL_SKY), SKY2: (A.T_SKY2, A.PAL_SKY), LEDGE: (A.T_LEDGE, A.PAL_LEDGE),
            SPRING: (A.T_SPRING, A.PAL_LEDGE), THORN: (A.T_THORN, A.PAL_THORN),
            CRUMBLE: (A.T_CRUMBLE, A.PAL_GROUND), DECOR1: (A.T_DECOR1, A.PAL_SKY),
            DECOR2: (A.T_DECOR2, A.PAL_SKY), BERRY: (A.T_BERRY, A.PAL_ITEM), GEM: (A.T_GEM, A.PAL_DOOR),
            ICE: (A.T_ICE, A.PAL_GROUND)}
    en_sp = [(A.SP_BEETLE, A.PAL_CRITTER), (A.SP_HOPPER, A.PAL_CRITTER), (A.SP_BEE, A.PAL_CRITTER),
             (A.SP_THISTLE, A.PAL_SPIKY), (A.SP_THORNE, A.PAL_THORNE)]
    sheet = A.Canvas(6 * 260 + 4, 5 * 196 + 4, (30, 30, 36))
    for lv in levels:
        w = lv["world"]
        tiles = worlds[w]
        cv = A.Canvas(256, 192)
        g = lv["grid"]
        for r in range(ROWS):
            for c in range(COLS):
                t = g[r][c]
                if t == GROUND:
                    def open_(cc, rr):
                        if cc < 0 or cc >= COLS:
                            return False
                        if rr < 0:
                            return False
                        return g[rr][cc] not in SOLID
                    v = (1 if open_(c, r - 1) else 0) | (2 if open_(c - 1, r) else 0) | (4 if open_(c + 1, r) else 0)
                    tb, pb = A.T_GROUND + v * 4, A.PAL_GROUND
                else:
                    tb, pb = base[t]
                pal = A.pal888(pb, w)
                for i in range(4):
                    cv.tile(tiles, tb + i, pal, c * 16 + (i & 1) * 8, r * 16 + (i >> 1) * 8)
        dc, dr = lv["door"]
        for k, rr in ((0, dr - 1), (4, dr)):
            for i in range(4):
                cv.tile(tiles, A.T_DOOR + k + i, A.pal888(A.PAL_DOOR, w), dc * 16 + (i & 1) * 8, rr * 16 + (i >> 1) * 8)
        pc, pr = lv["player"]
        A.draw_meta(cv, sp, A.SP_PLAYER, A.PAL_PLAYER, pc * 16, pr * 16, world=w)
        for (t, c, r) in lv["enemies"]:
            A.draw_meta(cv, sp, en_sp[t][0], en_sp[t][1], c * 16, r * 16, fx=True, world=w)
        cv.save(os.path.join(out, "stage_%s.png" % lv["ident"]), 2)
        i = w * 6 + lv["stage"] - 1
        ox, oy = 4 + (i % 6) * 260, 4 + (i // 6) * 196
        for y in range(192):
            sheet.p[oy + y][ox:ox + 256] = cv.p[y]
    sheet.save(os.path.join(out, "all.png"), 1)


def main():
    levels = [build(lv) for lv in parse()]
    bad = 0
    for lv in levels:
        probs = check(lv)
        names = ",".join(ENEMY_NAMES[t] for t, _, _ in lv["enemies"])
        print("%-4s %-22s berries %2d enemies %d (%s) time %d %s" % (
            lv["ident"], lv["name"], lv["berries"], len(lv["enemies"]), names, lv["time"],
            "OK" if not probs else "PROBLEMS"))
        for p in probs:
            print("     ", p)
            bad += 1
    size = write_inc(levels)
    print("%d stages, %d bytes of stage data" % (len(levels), size))
    if "--no-preview" not in sys.argv:
        previews(levels)
    if bad and "--force" not in sys.argv:
        sys.exit(1)


if __name__ == "__main__":
    main()
