"""Two direct checks of the gate picture.

1. Laps per corner: solve N(cell) = A(u) + A(w) for the laps A on the lattice of corners the ant
   circles, report how well the cell equations close, and measure the lattice constant
   kappa = (sum of the four neighbouring corners' laps) / (own laps) away from home.
2. Balance: count, for every cell, how many left-turn ("open") visits arrived from each of the two
   possible sides. Strict out-and-back excursions would make the two counts equal to within one.

About a minute. Writes data/gate_checks.json.
"""
import collections
import json
import sys

import numpy as np

from antlib import visits
from slow import gate_ratio, vertex_laps

sys.path.insert(0, "tests")
from reference import DX, DY  # noqa: E402


def lattice_constant(rule, steps=2 * 10**9):
    arr, x0, y0 = visits(rule, steps, lg=9)
    A, misfit, _ = vertex_laps(arr, x0, y0)
    top = max(A.values())
    ks = []
    for (vy, vx), a in A.items():
        if a < 5000 or a == top:
            continue
        nb = [A.get((vy + dy, vx + dx), 0.0) for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
        if max(nb) == top:
            continue
        ks.append(sum(nb) / a)
    ks = np.array(ks)
    rng = np.random.default_rng(0)
    boot = [np.median(rng.choice(ks, len(ks))) for _ in range(2000)]
    return float(np.median(ks)), float(np.std(boot)), float(ks.min()), float(ks.max()), len(ks), misfit


def gate_balance(rule, steps=4_000_000):
    n = len(rule)
    colour = {}
    x = y = d = 0
    opens = collections.defaultdict(lambda: [0, 0])
    for _ in range(steps):
        c = colour.get((x, y), 0)
        if rule[c] == "L":
            opens[(x, y)][0 if d in (0, 1) else 1] += 1
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        colour[(x, y)] = (c + 1) % n
        x += DX[d]
        y += DY[d]
    a, b = max(opens.values(), key=lambda ab: abs(ab[0] - ab[1]))
    return abs(a - b), a + b, sum(x + y for x, y in opens.values())


if __name__ == "__main__":
    out = dict(lattice_constant=[], gate_balance=[])
    for rule in ("RRRLL", "RRRRRLL", "RRRRRRRLL"):
        s = gate_ratio(rule)
        k, se, lo, hi, nv, misfit = lattice_constant(rule)
        ising, tree = float((s * s + 1) ** 2 / (s * (s * s - 1))), float(s + 3 / s)
        out["lattice_constant"].append(dict(rule=rule, s=str(s), kappa=k, bootstrap_se=se, lowest_corner=lo, highest_corner=hi, corners=nv,
                                            cell_misfit=float(misfit), ising=ising, tree=tree))
        print(f"{rule:10s} s = {s}: cell equations close to {misfit:.1e}; kappa = {k:.4f} +- {se:.4f} (median over {nv} corners, single corners {lo:.2f}..{hi:.2f}); "
              f"(s^2+1)^2/(s(s^2-1)) = {ising:.4f}; tree value s + 3/s = {tree:.4f}", flush=True)
    for rule in ("RRRLL", "RRRRRLL", "RRRRRRLRL", "RRRRLL", "RRRRRRLL"):
        worst, at_gate, total = gate_balance(rule)
        out["gate_balance"].append(dict(rule=rule, steps=4_000_000, worst_imbalance=worst, crossings_at_that_gate=at_gate, left_turns=total))
        print(f"{rule:10s} worst gate: {worst} more crossings one way than the other, out of {at_gate} at that gate ({total} left turns in all)", flush=True)
    json.dump(out, open("data/gate_checks.json", "w"), indent=1)
