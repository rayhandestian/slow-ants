"""Measure the row factor on hand-picked families of rules (47 rules, about 2 minutes).

Writes data/slow_law.json. 28 of the rules have some odd run and 19 have runs that are all even.
For each: the factor by which visits fall per row and per column (slow.measure), next to
(s - 1/s)/2, and for all-even rules next to a fitted form that is known not to be exact.
"""
import json

from slow import all_runs_even, even_row_fit, gate_ratio, measure

RULES = [
    # one block (or several even blocks) of the rarer letter
    "RRRLL", "RRRRRLL", "RRRRRRRLL", "RRRRRRRRRLL", "RRRRRLLLL", "RRRRRRRLLLL", "RRRRRRRRRLLLL", "RRRRRRRRRRRLLLL",
    "RRRRRRRRRLLLLLL", "RRRLLRR", "RLLRRRR", "RRRLLRRRRLL", "RRLLRRLLRRR", "RRRLLLLRR", "RLLLR", "RRLLL", "RRRRRLLRRLL",
    # all runs even
    "RRRRLL", "RRRRRRLL", "RRRRRRRRLL", "RRRRRRRRRRLL", "RRRRRRRRRRRRLL", "RRRRRRLLLL", "RRRRRRRRLLLL", "RRRRRRRRRRLLLL",
    "RRRRRRRRLLLLLL", "RRLLRR", "RLLRRR", "RRLLLL", "RLLLLR", "RRRRLLRRLL", "RRLLRRLLLL", "RRLLRRLLRR", "RLLRRLLRRR",
    "RRRRLLLLLL", "RRRRRRLLRR",
    # two single rarer letters splitting the commoner letter into runs p >= q
    "RRRRRLRL", "RRRRRRLRL", "RRRRRRRLRL", "RRRRRRRRLRL", "RRRRRRRRRLRL", "RRRRRRRRRRLRL", "RRRRRRRLRRL", "RRRRRRRRLRRL",
    "RRRRRRRRRLRRL", "RRRRRRRRRRLRRL", "RRRRRRRRRRLRRRL",
]


def main(steps=5 * 10**8):
    out = []
    for rule in RULES:
        s = gate_ratio(rule)
        even = all_runs_even(rule)
        ising = float(s - 1 / s) / 2
        m = measure(rule, steps)
        row = dict(rule=rule, s=float(s), cls="all-even" if even else "generic", steps=steps, conjecture=ising,
                   fit=even_row_fit(s) if even else None, **m)
        out.append(row)
        print(f"{rule:16s} {row['cls']:8s} s={float(s):6.3f} (s-1/s)/2 {ising:6.4f}  rows {m['rows']:6.4f} ({100 * (m['rows'] / ising - 1):+5.2f}%)"
              f"  cols {m['cols']:6.4f} ({100 * (m['cols'] / ising - 1):+5.2f}%)  rows, far window {m['rows_far']:6.4f}", flush=True)
    json.dump(out, open("data/slow_law.json", "w"), indent=1)
    g = [o for o in out if o["cls"] == "generic"]
    e = sorted(abs(o["rows"] / o["conjecture"] - 1) for o in g)
    print(f"some odd run: {len(e)} rules, row factor against (s - 1/s)/2: median error {100 * e[len(e) // 2]:.3f}%, worst {100 * e[-1]:.3f}%")
    print(f"some odd run: rows and columns differ by at most {100 * max(abs(o['cols'] / o['rows'] - 1) for o in g):.3f}%")
    ev = [o for o in out if o["cls"] == "all-even"]
    below = [100 * (1 - o["rows"] / o["conjecture"]) for o in ev]
    print(f"all runs even: {len(ev)} rules, row factor {min(below):.2f}% to {max(below):.2f}% below (s - 1/s)/2")
    f = sorted(abs(o["rows"] / o["fit"] - 1) for o in ev)
    print(f"all runs even: row factor against the fitted form: median error {100 * f[len(f) // 2]:.2f}%, worst {100 * f[-1]:.2f}%")
    lo = [100 * (min(o["sides"]["left"], o["sides"]["right"]) / o["rows"] - 1) for o in ev]
    hi = [100 * (max(o["sides"]["left"], o["sides"]["right"]) / o["rows"] - 1) for o in ev]
    print(f"all runs even: column factor relative to row factor: low side {min(lo):+.1f}% to {max(lo):+.1f}%, high side {min(hi):+.1f}% to {max(hi):+.1f}%")


if __name__ == "__main__":
    main()
