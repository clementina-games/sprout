#!/usr/bin/env python3
"""Plans a route through every SPROUT stage with the engine's own physics
(the port in tools/gen_levels.py) and writes it as frame-by-frame input for
tools/playplan.mjs, which plays it in the emulator (a god-mode build) and
checks the player's position against the plan every frame.

  python3 tools/plan.py [stage ...]      e.g. 1-1 2-3; default all
Writes tools/plans.json: {"1-1": {"inputs": "...", "xy": [[x, y], ...]}, ...}
An input is one character a frame: '.' none, 'r' / 'l' right / left, and
the same in upper case (R, L, J for jump alone) with the jump button held.
"""
import heapq
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_levels as G  # noqa: E402

ROOT = G.ROOT


def clone(b):
    c = G.Body(b.x, b.y)
    c.__dict__.update(b.__dict__)
    c.spring = False
    return c


ACTIONS = []
for d0 in (-1, 0, 1):
    for jump, hold in ((False, 0), (True, 99), (True, 8)):
        if d0 == 0 and not jump:
            continue
        sws = [(None, None), (8, 0), (16, 0), (8, -d0), (16, -d0), (28, -d0)] if d0 else \
              [(None, None), (6, -1), (6, 1), (14, -1), (14, 1), (24, -1), (24, 1)]
        for sw, d1 in sws:
            if not jump and sw is not None and sw > 8:
                continue
            ACTIONS.append((d0, jump, hold, sw, d1))
SPRING_ACTIONS = []
for d0 in (-1, 0, 1):
    for hold in (False, True):
        for sw, d1 in ((None, None), (10, 0), (20, 0), (30, 0), (10, 1), (10, -1), (20, 1), (20, -1),
                       (30, 1), (30, -1), (40, 1), (40, -1)):
            if d1 == d0:
                continue
            SPRING_ACTIONS.append((d0, hold, sw, d1))


def spring_inputs(a):
    d0, hold, sw, d1 = a
    return [(d0 if (sw is None or f < sw) else d1, hold, False) for f in range(160)]


WALKS = [(d, n) for d in (-1, 1) for n in (3, 6, 10, 16)]


def code(dirn, a):
    if a:
        return {1: "R", -1: "L", 0: "J"}[dirn]
    return {1: "r", -1: "l", 0: "."}[dirn]


def run(grid, body, crumbs, t0, inputs, goal, stop=True):
    """Plays inputs (list of (dir, a_held, a_new)) from body; then settles
    (no input) until on the ground at rest. Returns (body, crumbs, codes,
    xy, touched cells in order, reached) or None when Sprout dies."""
    b = clone(body)
    cr = dict(crumbs)
    codes, xy, touched = [], [], []
    t = t0
    seq = list(inputs)
    settle = 0
    i = 0
    reached = False
    while True:
        if i < len(seq):
            d, ah, an = seq[i]
        else:
            if b.ground and b.vx == 0:
                break
            settle += 1
            if settle > 90:
                return None
            d, ah, an = 0, False, False
        i += 1
        was_air = not b.ground
        b.landed_on = None
        G.step(grid, b, d, ah, an, t, cr)
        if was_air and b.ground and i < len(seq):
            i = len(seq)                  # landed: the action is over
        t += 1
        codes.append(code(d, ah))
        xy.append((b.x, b.y))
        if b.dead:
            return None
        for c in G.touched(b):
            touched.append(c)
        if not reached and goal(b, touched):
            reached = True
            if stop:
                return b, cr, codes, xy, touched, True
        if b.landed_on == G.SPRING and i > 2:
            b.spring = True               # a node in the air: steer from here
            return b, cr, codes, xy, touched, reached
        if len(codes) > 400:
            return None
    return b, cr, codes, xy, touched, reached


def action_inputs(a):
    d0, jump, hold, sw, d1 = a
    out = []
    for f in range(160):
        d = d0 if (sw is None or f < sw) else d1
        out.append((d, jump and f < hold, jump and f == 0))
    return out


def search(grid, start, crumbs, t0, goal, limit=6000, stop=False):
    """Dijkstra over rest states by frames. Returns (body, crumbs, codes, xy,
    touched) of the cheapest route to the goal."""
    pq = [(0, 0, start, crumbs, [], [], [])]
    seen = set()
    n = 0
    tick = 0
    while pq:
        cost, _, b, cr, codes, xy, touched = heapq.heappop(pq)
        key = (b.x, b.y, getattr(b, "spring", False), b.vy, frozenset(cr))
        if key in seen:
            continue
        seen.add(key)
        n += 1
        if n > limit:
            return None
        cands = []
        if getattr(b, "spring", False):
            for a in SPRING_ACTIONS:
                cands.append(spring_inputs(a))
        else:
            for a in ACTIONS:
                # one idle frame first, so the jump button is a new press
                cands.append([(0, False, False)] + action_inputs(a))
            for (d, k) in WALKS:
                cands.append([(d, False, False)] * k)
            # running jumps: a run-up, then the jump
            for d0 in (-1, 1):
                for n in (6, 12):
                    for a in ((d0, True, 99, None, None), (d0, True, 99, 16, 0), (d0, True, 99, 10, -d0),
                              (d0, True, 8, None, None)):
                        cands.append([(0, False, False)] + [(d0, False, False)] * n + action_inputs(a))
        for ins in cands:
            r = run(grid, b, cr, t0 + cost, ins, goal, stop)
            if r is None:
                continue
            nb, ncr, ncodes, nxy, ntouch, reached = r
            if reached:
                return nb, ncr, codes + ncodes, xy + nxy, touched + ntouch
            if not nb.ground and not getattr(nb, "spring", False):
                continue
            tick += 1
            heapq.heappush(pq, (cost + len(ncodes), tick, nb, ncr, codes + ncodes, xy + nxy, touched + ntouch))
    return None


def trim(ins):
    """Cuts an action's inputs once it has landed: run() stops at the goal
    or settles anyway, so this only bounds the work."""
    return ins


def plan(lv):
    grid = [row[:] for row in lv["grid"]]
    px, py = lv["player"]
    body = G.Body(px * 16, py * 16)
    crumbs = {}
    codes, xy = [], []
    # the engine's first play frame sees no new press: start with one idle
    G.step(grid, body, 0, False, False, 0, crumbs)
    codes.append(".")
    xy.append((body.x, body.y))
    t = 1
    berries = {(c, r) for r in range(G.ROWS) for c in range(G.COLS) if grid[r][c] in (G.BERRY, G.GEM)}
    while any(grid[r][c] == G.BERRY for (c, r) in berries):
        def goal(b, touched):
            return any(grid[r][c] == G.BERRY for (c, r) in touched if 0 <= r < G.ROWS and 0 <= c < G.COLS)
        res = search(grid, body, crumbs, t, goal)
        if res is None:
            return None, "no route to the next berry"
        body, crumbs, ncodes, nxy, touched = res
        codes += ncodes
        xy += nxy
        t += len(ncodes)
        for (c, r) in touched:
            if 0 <= r < G.ROWS and 0 <= c < G.COLS and grid[r][c] in (G.BERRY, G.GEM):
                grid[r][c] = G.EMPTY
    dc, dr = lv["door"]

    def at_door(b, touched):
        return ((b.x + 8) >> 4) == dc and ((b.y + 10) >> 4) in (dr, dr - 1)
    res = search(grid, body, crumbs, t, at_door, stop=True)
    if res is None:
        return None, "no route to the door"
    body, crumbs, ncodes, nxy, touched = res
    codes += ncodes
    xy += nxy
    return {"inputs": "".join(codes), "xy": xy}, None


def main():
    levels = [G.build(lv) for lv in G.parse()]
    want = sys.argv[1:]
    path = os.path.join(ROOT, "tools/plans.json")
    plans = json.load(open(path)) if os.path.exists(path) else {}
    for lv in levels:
        if want and lv["ident"] not in want:
            continue
        p, err = plan(lv)
        if err:
            print("%s %s: %s" % (lv["ident"], lv["name"], err))
            continue
        plans[lv["ident"]] = p
        print("%s %-22s %5d frames (%.1f s of %d)" % (lv["ident"], lv["name"], len(p["inputs"]),
                                                     len(p["inputs"]) / 60.0, lv["time"]))
        json.dump(plans, open(path, "w"))


if __name__ == "__main__":
    main()
