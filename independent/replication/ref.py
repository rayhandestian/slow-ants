#!/usr/bin/env python3
"""Slow, obvious reference simulator for generalised Langton's ants.

Written straight from the definition:
  1. c = colour of current cell
  2. turn clockwise if w[c]=='R', anticlockwise if 'L'
  3. cell colour := (c+1) mod n
  4. move forward one cell
Heading: 0=up(0,+1), 1=right(+1,0), 2=down(0,-1), 3=left(-1,0); clockwise = +1.

Usage: ref.py RULE STEPS [--trace]
Prints a summary line; with --trace prints s_t for each step.
"""
import sys

DX = (0, 1, 0, -1)
DY = (1, 0, -1, 0)


def simulate(rule, steps, want_trace=False):
    n = len(rule)
    grid = {}
    visited = set()
    x = y = 0
    d = 0
    trace = []
    for t in range(steps):
        c = grid.get((x, y), 0)
        if rule[c] == 'R':
            d = (d + 1) % 4
        else:
            d = (d - 1) % 4
        grid[(x, y)] = (c + 1) % n
        visited.add((x, y))
        if want_trace:
            trace.append((c, d))
        x += DX[d]
        y += DY[d]
    return grid, visited, x, y, d, trace


def summary(rule, steps):
    grid, visited, x, y, d, trace = simulate(rule, steps, True)
    # hash of trace: simple polynomial hash mod 2^64
    h = 1469598103934665603
    for (c, dd) in trace:
        h ^= (c | (dd << 4))
        h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    xs = [p[0] for p in visited] or [0]
    ys = [p[1] for p in visited] or [0]
    # colour-weighted checksum of the grid
    gs = 0
    nz = 0
    for (px, py), c in grid.items():
        if c:
            nz += 1
            gs = (gs + c * ((px * 1000003 + py * 998244353 + 12345) & 0xFFFFFFFFFFFFFFFF)) & 0xFFFFFFFFFFFFFFFF
    return dict(rule=rule, steps=steps, x=x, y=y, d=d, tracehash=h, nvis=len(visited),
                minx=min(xs), maxx=max(xs), miny=min(ys), maxy=max(ys), nonzero=nz, gridsum=gs)


if __name__ == '__main__':
    rule = sys.argv[1]
    steps = int(sys.argv[2])
    if '--trace' in sys.argv:
        _, _, x, y, d, trace = simulate(rule, steps, True)
        for t, (c, dd) in enumerate(trace):
            print(t, c, dd)
    else:
        s = summary(rule, steps)
        print("rule=%s steps=%d pos=(%d,%d) dir=%d tracehash=%016x nvis=%d bbox_visited=[%d,%d]x[%d,%d] nonzero=%d gridsum=%016x" % (
            s['rule'], s['steps'], s['x'], s['y'], s['d'], s['tracehash'], s['nvis'],
            s['minx'], s['maxx'], s['miny'], s['maxy'], s['nonzero'], s['gridsum']))
