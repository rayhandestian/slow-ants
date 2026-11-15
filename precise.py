"""High-precision falloff factor at 2x10^10 steps for eight rules in three groups of equal s
(about 8 minutes on two cores; two run at a time). Writes data/precise.json.

For each rule: fit log(visits per row) against row number over rows with at least 10^7 visits,
three rows clear of the peak, separately in the four directions. The scatter between rules that
share s is the honest error bar; the spread over directions within one run understates it.
"""
import json
import math
from multiprocessing import Pool

import numpy as np

from antlib import visits
from slow import gate_ratio

GROUPS = [["RRRLL", "RRLLL", "RLLLR", "RRRRRRRLRL"], ["RRRRRLLLL", "RRRRRRLRL"], ["RRRRRLRL", "RRRLLRLL"]]
STEPS = 2 * 10**10


def precise(rule, steps=STEPS, lo=3, floor=1e7):
    arr, _, _ = visits(rule, steps, lg=10)
    est = []
    for sums in (arr.sum(1).astype(float), arr.sum(0).astype(float)):
        k = int(sums.argmax())
        for side in (sums[k:], sums[:k + 1][::-1]):
            side = side[side >= floor][lo:]
            est.append(math.exp(-np.polyfit(np.arange(len(side)), np.log(side), 1)[0]))
    return rule, est


if __name__ == "__main__":
    rules = [r for g in GROUPS for r in g]
    with Pool(2) as pool:
        res = dict(pool.imap_unordered(precise, rules))
    out = []
    for group in GROUPS:
        s = gate_ratio(group[0])
        assert all(gate_ratio(r) == s for r in group)
        means = []
        for rule in group:
            v = np.array(res[rule])
            means.append(v.mean())
            out.append(dict(rule=rule, s=str(s), steps=STEPS, directions=[float(x) for x in v], mean=float(v.mean()), spread=float(v.std())))
            print(f"{rule:11s} s = {s}: four directions {np.round(v, 5)}; mean {v.mean():.5f} +- {v.std():.5f}")
        m = np.array(means)
        print(f"   s = {s}: {len(m)} rules, mean {m.mean():.5f}, range {m.min():.5f}..{m.max():.5f};  (s - 1/s)/2 = {(s - 1 / s) / 2} = {float(s - 1 / s) / 2:.5f}\n")
    json.dump(out, open("data/precise.json", "w"), indent=1)
