"""Sort rules by their conserved parities, from stored results (seconds). Prints four blocks: the
census by parities and gate ratio; the measured row factors by parities; a summary of the long runs
of precise.py; and the class sizes of the two-parity rules of up to 15 letters.

A letter that occurs an even number of times in a rule gives each cell a conserved parity. With one
such letter the colourings consistent with it are counted by an Ising model; with two, by an
Ashkin-Teller model, which is two independent Ising models for some rules and the four-state Potts
model for rules whose runs are all even.
"""
import collections
import json
from fractions import Fraction

import numpy as np

from look import load
from rules import cyclic_word, primitive_rules
from slow import THRESHOLD, gate_ratio, gate_ratio_of, parity_classes, parity_kind

KINDS = ["no parity", "one parity", "two parities, independent", "two parities, coupled", "two parities, all runs even"]


def main():
    # 1. the census
    R = {r["rule"]: r for r in load("A")}
    R.update({r["rule"]: r for r in load("B")})
    rad = lambda r: max(abs(v) for v in r["bbox"])
    tab = collections.Counter()
    for rule, r in R.items():
        s = gate_ratio(rule)
        where = "none" if s is None else "above" if s > 3 else "at 3" if s == 3 else "between" if s > THRESHOLD else "below"
        tab[(parity_kind(rule), where, (not r["highway"]) and rad(r) <= 128)] += 1
    print("census: rules within 128 cells of home after 2e8 steps / all rules, by conserved parities and gate ratio s")
    print(f"{'':30s} {'no s':>11s} {'s < 1+sqrt2':>11s} {'up to 3':>11s} {'s = 3':>11s} {'s > 3':>11s}")
    for k in KINDS:
        cells = [f"{tab[(k, w, True)]}/{tab[(k, w, True)] + tab[(k, w, False)]}" for w in ("none", "below", "between", "at 3", "above")]
        print(f"{k:30s} " + " ".join(f"{c:>11s}" for c in cells))

    # 2. the row factors of law_families.py and law_test.py against (s - 1/s)/2
    fam = {r["rule"]: r for r in json.load(open("data/slow_law.json")) if r["cls"] == "generic"}
    rnd = {r["rule"]: r for r in json.load(open("data/law_test.json")) if r.get("rows") is not None}
    rows = dict(rnd)
    rows.update(fam)                                   # a rule in both lists is counted once, from the longer run
    groups = collections.defaultdict(list)
    for rule, r in rows.items():
        s = gate_ratio(rule)
        groups[parity_kind(rule)].append((100 * (r["rows"] / float((s - 1 / s) / 2) - 1), rule))
    print(f"\nrow factor measured / (s - 1/s)/2 - 1, for the rules with an odd run in law_families.py ({len(fam)}) and law_test.py ({len(rnd)}):"
          f" {len(rows)} distinct rules, {len({cyclic_word(k) for k in rows})} up to rotation and mirror image")
    for k in KINDS:
        if k in groups:
            g = sorted(groups[k])
            e = np.array([x[0] for x in g])
            print(f"  {k:28s} {len(e):2d} rules ({len({cyclic_word(x[1]) for x in g})} up to rotation and mirror image)"
                  f"  mean {e.mean():+.3f}%  standard deviation {e.std(ddof=1):.3f}%  median {np.median(e):+.3f}%"
                  f"  range {e.min():+.2f}% ({g[0][1]}) to {e.max():+.2f}% ({g[-1][1]})")
    ising = np.array([x[0] for k in ("one parity", "two parities, independent") for x in groups[k]])
    print(f"  one parity or two independent: {len(ising)} rules  mean {ising.mean():+.3f}%  standard deviation {ising.std(ddof=1):.3f}%  largest {np.abs(ising).max():.2f}%")
    cp = np.array([x[0] for x in groups["two parities, coupled"]])
    print(f"  coupled minus the rest: {cp.mean() - ising.mean():+.3f}% +- {np.sqrt(cp.var(ddof=1) / len(cp) + ising.var(ddof=1) / len(ising)):.3f}%")

    # 2b. the eight long runs of precise.py
    pr = json.load(open("data/precise.json"))
    e = np.array([100 * (r["mean"] / float((Fraction(r["s"]) - 1 / Fraction(r["s"])) / 2) - 1) for r in pr])
    print(f"\nprecise.py: {len(pr)} rules ({len({cyclic_word(r['rule']) for r in pr})} up to rotation and mirror image),"
          f" row factor against (s - 1/s)/2: mean {e.mean():+.4f}%, standard deviation {e.std(ddof=1):.4f}%, largest {np.abs(e).max():.4f}%")

    # 3. what the two-parity rules look like, for every primitive rule of length 2 to 15 starting with R
    independent = trivial = 0
    coupled = collections.Counter()
    for n in range(2, 16):
        for rule in primitive_rules(n):
            k = parity_kind(rule)
            if k == "two parities, independent":
                independent += 1
                trivial += min(gate_ratio_of(rule, "L"), gate_ratio_of(rule, "R")) == 1
            elif k == "two parities, coupled" and gate_ratio(rule) > THRESHOLD:
                c = parity_classes(rule)
                strong, weak = max(c["nL"], c["nR"]), min(c["nL"], c["nR"])
                coupled[(n, str(gate_ratio(rule)), c["n00"], weak, strong, c["nLR"])] += 1
    print(f"\nrules of length 2 to 15 with two independent parities: {independent}; of these, the weaker letter's ratio is exactly 1 in {trivial}")
    print("rules of length 2 to 15 with two coupled parities and s > 1+sqrt2, by (length, s, colours odd for neither, for the rarer parity only, for the commoner only, for both):")
    for key, count in sorted(coupled.items()):
        print(f"  {key}: {count} rules")


if __name__ == "__main__":
    main()
