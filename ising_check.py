"""Parameter-free test of the Ising correspondence (about 5 minutes). Writes data/ising_nn.json.

If the time an ant spends at each corner is proportional to the Ising correlation with its home
corner at tanh K = 1/s, then laps(neighbour of home) / laps(home) must equal the nearest-neighbour
correlation, which Onsager's solution gives in closed form. Nothing is fitted.

Six rules with one conserved parity and three with two independent parities (two distinct ants, one
of them from two different starts), for which the prediction is the same. Rules with two coupled parities or with all runs even are left out: for them the
conjectured measure does not make the time at a corner the same for each of its four gates, so
"laps round a corner" is not defined.

The error quoted is half the standard deviation of the four neighbours of home (the standard error
of their mean if they were independent). The "misfit" is how far the cell counts are from being
exactly a sum of two corners' laps, relative to the largest count.
"""
import json

import numpy as np

from antlib import visits
from onsager import nn_correlation
from slow import gate_ratio, parity_kind, vertex_laps

RULES = ["RRRLL", "RLLLR", "RRRRRLL", "RRRRRRRLL", "RRRRRLLLL", "RRRRRRLRL",     # one parity
         "RRRRRLRL", "RRRRLRLR", "RRRLLRLL"]                                    # two independent parities (the first two are rotations)


def main(steps=2 * 10**9):
    out = []
    for rule in RULES:
        s = gate_ratio(rule)
        arr, x0, y0 = visits(rule, steps, lg=10)
        A, misfit, _ = vertex_laps(arr, x0, y0)
        home = max(A, key=A.get)
        nb = np.array([A[(home[0] + dy, home[1] + dx)] for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1))]) / A[home]
        exact = nn_correlation(float(1 / s))
        se = float(nb.std(ddof=1) / 2)
        out.append(dict(rule=rule, s=str(s), kind=parity_kind(rule), steps=steps, measured=float(nb.mean()), se=se, four=[float(x) for x in nb],
                        ising=exact, cell_misfit=float(misfit)))
        print(f"{rule:10s} s = {str(s):4s} {parity_kind(rule):26s} laps(neighbour)/laps(home) = {nb.mean():.6f} +- {se:.6f}"
              f"  (four neighbours {nb.min():.6f}..{nb.max():.6f}; misfit {misfit:.1e});  Ising: {exact:.6f};"
              f"  difference {nb.mean() - exact:+.6f} = {(nb.mean() - exact) / se:+.1f} standard errors", flush=True)
    json.dump(out, open("data/ising_nn.json", "w"), indent=1)


if __name__ == "__main__":
    main()
