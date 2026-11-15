"""Does the ant spend its time like the resampled ant that remembers only the conserved parities?
About 12 minutes on two cores. Writes data/parities.json.

The resampled ant (resample.c) redraws a cell's colour, before each visit, among the colours with the
same conserved parities. On a finite graph that leaves the uniform measure on colourings consistent
with those parities invariant. Keeping one parity gives an Ising model; keeping both, when both
letters occur an even number of times, gives an Ashkin-Teller model, and for rules whose runs are
all even the four-state Potts model. For each rule this compares the ordinary ant with resampled
ants from eight seeds, all at 10^9 steps:

  factor    the factor by which visits fall per row or column, fitted over rows 3 to 12 from the
            busiest one (slow.window_factor), and again over rows 8 to 17. For the ant: rows (mean of
            up and down) and the two column directions, also at 3x10^8 steps to show how settled it is.
            For a resampled ant: the mean over seeds of the mean of the four directions, with the
            standard error from the scatter between seeds; the four directions are also stored
            separately (by_side), so that rows and columns can be compared on their own.
  distance  half the summed absolute difference between the ant's and a resampled ant's visit
            fractions over the 13 x 13 cells round the start, averaged over seeds; next to it the
            same between two seeds. An ant with no noise of its own, following the resampled ant's
            law exactly, would show about 0.7 of the seed-to-seed figure.

The rules were not chosen blind: see the comments.
"""
import json
import subprocess
import sys
from itertools import combinations
from multiprocessing import Pool

import numpy as np

from antlib import resampled_visits, visits
from slow import FAR, gate_ratio, gate_ratio_of, parity_classes, parity_kind, side_factors

# (rule, parities kept by the resampled ants)
RUNS = [
    ("RRRLL", ["L"]),                                   # one parity
    ("RRRRRLLLLRRLLLR", ["R"]),                         # one parity, s = 11/4; an outlier under an earlier estimator
    ("RRRLLLLLLRL", ["R"]),                             # one parity, s = 8/3; the other one
    ("RRRRRLRL", ["LR", "L"]),                          # two parities, independent
    ("RRRRRLRLRRLL", ["LR", "L"]),                      # two parities, coupled; picked for an odd lattice constant
    ("RRRRRRRRLRRL", ["LR", "L"]),                      # coupled, from law_families.py
    ("RRLLRLLRLLRRRR", ["LR", "L"]),                    # coupled, other class sizes; picked from law_test.py
    ("RRRRLL", ["LR", "L"]),                            # all runs even; these six were picked by hand
    ("RRRRRRLL", ["LR"]),
    ("RRRRRRRRLL", ["LR"]),
    ("RRRRRRLLLL", ["LR"]),
    ("RRLLRRLLLL", ["LR"]),
    ("RRRRRRRRLLLLLL", ["LR"]),
    ("RRLL", ["LR"]),                                   # all runs even, as many L's as R's: the Potts critical point
]
SEEDS = tuple(range(1, 9))
RADIUS = 6
LG = 11


def summary(v):
    arr, x0, y0 = v
    total = float(arr.sum())
    near = np.zeros((2 * RADIUS + 1, 2 * RADIUS + 1))
    for y in range(-RADIUS, RADIUS + 1):
        for x in range(-RADIUS, RADIUS + 1):
            i, j = y - y0, x - x0
            if 0 <= i < arr.shape[0] and 0 <= j < arr.shape[1]:
                near[y + RADIUS, x + RADIUS] = arr[i, j] / total
    return dict(box=[int(arr.shape[1]), int(arr.shape[0])], sides=side_factors(arr), sides_far=side_factors(arr, *FAR), near=near)


def task(job):
    rule, keep, seed, steps = job
    try:
        v = visits(rule, steps, LG) if keep is None else resampled_visits(rule, steps, keep, seed, LG)
    except subprocess.CalledProcessError as e:          # the ant left the counting grid: report it, do not hide it
        return job, e.stderr.strip()
    return job, summary(v)


def tv(a, b):
    return float(0.5 * np.abs(a["near"] - b["near"]).sum())


def ant_numbers(a):
    if isinstance(a, str):
        return dict(left_the_grid=a)
    s, f = a["sides"], a["sides_far"]
    return dict(box=a["box"], rows=(s["up"] + s["down"]) / 2, left=s["left"], right=s["right"], rows_far=(f["up"] + f["down"]) / 2)


def main(steps=10**9):
    for rule, keeps in RUNS:
        for keep in keeps:
            assert len(keep) == 2 or gate_ratio_of(rule, keep) == gate_ratio(rule), (rule, keep)
    jobs = []
    for rule, keeps in RUNS:
        jobs += [(rule, None, 0, steps), (rule, None, 0, 3 * steps // 10)]
        jobs += [(rule, keep, seed, steps) for keep in keeps for seed in SEEDS]
    with Pool(2) as pool:
        res = dict(pool.imap_unordered(task, jobs))
    out = []
    for rule, keeps in RUNS:
        det, earlier = res[(rule, None, 0, steps)], res[(rule, None, 0, 3 * steps // 10)]
        s = gate_ratio(rule)
        row = dict(rule=rule, kind=parity_kind(rule), s=str(s), classes=parity_classes(rule), steps=steps, ising=float((s - 1 / s) / 2),
                   ant=ant_numbers(det), ant_at_three_tenths=ant_numbers(earlier), resampled={})
        a, e = row["ant"], row["ant_at_three_tenths"]
        print(f"{rule}  ({row['kind']}; s = {s}; (s - 1/s)/2 = {row['ising']:.4f})")
        print(f"  ant                    rows {a['rows']:.4f}  left {a['left']:.4f}  right {a['right']:.4f}  rows, far window {a['rows_far']:.4f}"
              f"  (at {3 * steps // 10:.0e} steps: rows {e['rows']:.4f}  left {e['left']:.4f}  right {e['right']:.4f})  box {a['box'][0]}x{a['box'][1]}")
        for keep in keeps:
            runs = [res[(rule, keep, seed, steps)] for seed in SEEDS]
            gone = [r for r in runs if isinstance(r, str)]
            runs = [r for r in runs if not isinstance(r, str)]
            entry = dict(seeds=len(SEEDS), left_the_grid=gone)
            if len(runs) >= 2:
                near = np.array([np.mean(list(r["sides"].values())) for r in runs])
                far = np.array([np.mean(list(r["sides_far"].values())) for r in runs])
                by_side = {k: float(np.mean([r["sides"][k] for r in runs])) for k in ("up", "down", "left", "right")}
                entry.update(mean=float(near.mean()), se=float(near.std(ddof=1) / np.sqrt(len(near))), by_side=by_side,
                             mean_far=float(far.mean()), se_far=float(far.std(ddof=1) / np.sqrt(len(far))),
                             distance_to_ant=float(np.mean([tv(det, r) for r in runs])),
                             distance_between_seeds=float(np.mean([tv(x, y) for x, y in combinations(runs, 2)])), box=runs[0]["box"])
                print(f"  resampled, keeping {keep:2s}  {entry['mean']:.4f} +- {entry['se']:.4f}  far window {entry['mean_far']:.4f} +- {entry['se_far']:.4f}"
                      f"  ({len(runs)} seeds; up {by_side['up']:.4f} down {by_side['down']:.4f} left {by_side['left']:.4f} right {by_side['right']:.4f});"
                      f"  distance to the ant {entry['distance_to_ant']:.5f}, between seeds {entry['distance_between_seeds']:.5f}")
            if gone:
                print(f"  resampled, keeping {keep:2s}  left the grid in {len(gone)} of {len(SEEDS)} seeds, for example: {gone[0]}")
            row["resampled"][keep] = entry
        out.append(row)
        sys.stdout.flush()
    if steps == 10**9:                                  # only the standard run is stored
        json.dump(out, open("data/parities.json", "w"), indent=1)


if __name__ == "__main__":
    main(*(int(float(a)) for a in sys.argv[1:2]))
