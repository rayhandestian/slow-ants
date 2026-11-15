"""Out-of-sample test of the row factor on randomly drawn rules (about 3 minutes). Writes data/law_test.json.

Draws 60 primitive rules with some odd run and gate ratio s > 2.6: a length from 9 to 15 uniformly,
then the letters at random. (So not uniform over rules, and nothing at s = 5/2, the value nearest the
threshold.) Measures the factor by which visits per row and per column fall (slow.measure) and
compares with (s - 1/s)/2. Rules that leave the counting grid are reported, not hidden.
"""
import json
import random
import subprocess
import sys

from antlib import run
from rules import is_primitive
from slow import all_runs_even, gate_ratio, measure


def draw(rng, k):
    out = []
    seen = set()
    while len(out) < k:
        n = rng.randint(9, 15)
        rule = "R" + "".join(rng.choice("RL") for _ in range(n - 1))
        if rule in seen or not is_primitive(rule) or all_runs_even(rule):
            continue
        s = gate_ratio(rule)
        if s is None or s <= 2.6:
            continue
        seen.add(rule)
        out.append(rule)
    return out


def main(k=60, steps=3 * 10**8, seed=20261115):
    rng = random.Random(seed)
    rows = []
    for rule in draw(rng, k):
        s = gate_ratio(rule)
        pred = float(s - 1 / s) / 2
        try:
            m = measure(rule, steps)
            rows.append(dict(rule=rule, s=float(s), predicted=pred, steps=steps, **m))
            print(f"{rule:16s} s={float(s):6.3f} (s-1/s)/2 {pred:6.4f}  rows {m['rows']:6.4f} ({100 * (m['rows'] / pred - 1):+5.2f}%)"
                  f"  cols {m['cols']:6.4f} ({100 * (m['cols'] / pred - 1):+5.2f}%)  box {m['box'][0]}x{m['box'][1]}", flush=True)
        except subprocess.CalledProcessError:      # the counting grid was too small: not a slow ant
            rows.append(dict(rule=rule, s=float(s), predicted=pred, steps=steps, rows=None, cols=None))
            print(f"{rule:16s} s={float(s):6.3f} (s-1/s)/2 {pred:6.4f}  NOT SLOW: left the 2048-cell grid within {steps:.0e} steps", flush=True)
    for r in rows:                                     # say what the ones that are not slow do instead
        if r["rows"] is None:
            a = run(r["rule"], 2 * 10**9, lg=15)
            r["instead"] = (f"highway of period {a['period']} from step {a['onset']}" if a["highway"]
                            else f"no highway; {a['visited']} cells visited in {a['steps']} steps")
            print(f"{r['rule']:16s} not slow: {r['instead']}")
    if (k, steps, seed) == (60, 3 * 10**8, 20261115):   # only the standard run is stored
        json.dump(rows, open("data/law_test.json", "w"), indent=1)
    ok = [r for r in rows if r["rows"] is not None]
    err = sorted(abs(r["rows"] / r["predicted"] - 1) for r in ok)
    print(f"\n{len(rows)} rules drawn; {len(rows) - len(ok)} not slow; {len(ok)} measured")
    print(f"row factor against (s - 1/s)/2: median error {100 * err[len(err) // 2]:.3f}%, 90th percentile {100 * err[int(0.9 * len(err))]:.3f}%, worst {100 * err[-1]:.3f}%")


if __name__ == "__main__":
    main(*(int(float(a)) for a in sys.argv[1:]))
