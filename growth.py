"""How big the visited region is as steps grow, for four ants (about 4 minutes). Writes data/growth.json.

RRRRRLL  one conserved parity, s = 6
RRRRRRLL all runs even, s = 7: slow
RRRRLL   all runs even, s = 5: slow
RRLL     all runs even, s = 3, as many L's as R's: a power law
Also records, for RRRRRLL, the step at which each new row is first reached.
"""
import json
import subprocess

from antlib import reach
from slow import gate_ratio


def box(rule, steps):
    r = json.loads(subprocess.run(["./ant", rule, str(steps), "12"], check=True, capture_output=True, text=True).stdout)
    assert not r["escaped"]
    b = r["bbox"]
    return [b[2] - b[0] + 1, b[3] - b[1] + 1]


if __name__ == "__main__":
    out = {}
    for rule in ("RRRRRLL", "RRRRRRLL", "RRRRLL", "RRLL"):
        out[rule] = {f"1e{e}": box(rule, 10 ** e) for e in range(2, 11)}
        print(rule, "s =", gate_ratio(rule), " ".join(f"{w}x{h}" for w, h in out[rule].values()), flush=True)
    first = reach("RRRRRLL", 3 * 10**9, lg=9)
    out["RRRRRLL_first_arrival"] = first
    lam = float(gate_ratio("RRRRRLL") - 1 / gate_ratio("RRRRRLL")) / 2
    for k, v in first.items():
        ts = [v[d] for d in sorted(v)]
        half = ts[len(ts) // 2:]
        cost = (half[-1] / half[0]) ** (1 / (len(half) - 1))
        print(f"  RRRRRLL direction {k}: farthest row {len(ts)}; cost per extra row over the outer half {cost:.2f} (lambda = {lam:.3f})")
    json.dump(out, open("data/growth.json", "w"), indent=1)
