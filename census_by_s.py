"""Cross-tabulate the 4,015 census ants: gate ratio s against what each ant did in 2x10^8 steps.
Seconds, from the stored census. Writes data/census_by_s.json (the table only) and prints the rest."""
import collections
import json

from look import hcn, load
from rules import cyclic_word
from slow import THRESHOLD, all_runs_even, gate_ratio, gate_ratio_of

ORDER = ["s > 3", "s > 3, all runs even", "s = 3", "s = 3, all runs even", "1+sqrt2 < s < 3", "s < 1+sqrt2", "no even pairing"]
COLS = ["within 128 cells", "highway", "tidy paver", "other"]


def klass(rule):
    s = gate_ratio(rule)
    if s is None:
        return "no even pairing"
    if s > 3:
        return "s > 3" + (", all runs even" if all_runs_even(rule) else "")
    if s == 3:
        return "s = 3" + (", all runs even" if all_runs_even(rule) else "")
    return "1+sqrt2 < s < 3" if s > THRESHOLD else "s < 1+sqrt2"


def outcome(r):
    if r["highway"]:
        return "highway"
    if max(abs(v) for v in r["bbox"]) <= 128:
        return "within 128 cells"
    return "tidy paver" if hcn(r) < 0.05 else "other"


def main():
    R = {r["rule"]: r for r in load("A")}
    R.update({r["rule"]: r for r in load("B")})
    R.update({r["rule"]: r for r in load("X")})
    tab = collections.defaultdict(collections.Counter)
    for rule, r in R.items():
        tab[klass(rule)][outcome(r)] += 1
    print(f"{'gate ratio':22s} {'rules':>6s} " + " ".join(f"{c:>17s}" for c in COLS))
    for o in ORDER:
        print(f"{o:22s} {sum(tab[o].values()):6d} " + " ".join(f"{tab[o][c]:17d}" for c in COLS))
    json.dump({o: dict(rules=sum(tab[o].values()), **{c: tab[o][c] for c in COLS}) for o in ORDER}, open("data/census_by_s.json", "w"), indent=1)

    values = sorted({gate_ratio(k) for k in R if gate_ratio(k) is not None})
    print(f"\n{len(values)} distinct values of s in the census; those just either side of 1+sqrt2 = {THRESHOLD:.4f}: "
          f"{max(v for v in values if v < THRESHOLD)} and {min(v for v in values if v > THRESHOLD)}")
    rad = lambda r: max(abs(v) for v in r["bbox"])
    quiet = {k: r for k, r in R.items() if not r["highway"]}
    print("ants with no highway whose farthest cell is within a given distance, and the smallest s among them:")
    for cut in (64, 128, 160, 200, 256):
        inside = [k for k, r in quiet.items() if rad(r) <= cut]
        ss = [gate_ratio(k) for k in inside]
        print(f"  within {cut:3d} cells: {len(inside):4d} ants, smallest s = {min(x for x in ss if x is not None)}, without a pairing: {sum(x is None for x in ss)}")
    slow = [k for k, r in quiet.items() if rad(r) <= 128]
    print(f"the {len(slow)} ants within 128 cells take {len({gate_ratio(k) for k in slow})} distinct values of s")

    # the all-even rules with s = 3: how fast did the radius grow between the two census tiers?
    A = {r["rule"]: r for r in load("A")}
    B = {r["rule"]: r for r in load("B")}
    import math
    exps = sorted(math.log(rad(B[k]) / rad(A[k])) / math.log(10) for k in R if klass(k) == "s = 3, all runs even")
    print(f"the {len(exps)} all-even rules with s = 3: radius grew like steps^e between 2e7 and 2e8 steps, e from {exps[0]:.2f} to {exps[-1]:.2f}, median {exps[len(exps) // 2]:.2f}")

    # the "other" ants just above the Ising threshold: how far out are they?
    oth = sorted(rad(r) for k, r in quiet.items() if klass(k) == "1+sqrt2 < s < 3" and outcome(r) == "other")
    print(f"the {len(oth)} 'other' ants with 1+sqrt2 < s < 3: farthest cell {oth[0]} to {oth[-2]} cells from home, and one at {oth[-1]}")

    for v in (max(x for x in values if x < THRESHOLD), min(x for x in values if x > THRESHOLD)):
        at = [k for k in R if gate_ratio(k) == v]
        print(f"s = {v}: {len(at)} rules, {sum(k in slow for k in at)} within 128 cells")

    # the same question without a cut: how many cells of radius did an ant gain between 2e7 and 2e8 steps?
    both = [k for k in B if not R[k]["highway"]]         # tier B holds exactly the ants with no highway in tier A
    groups = collections.defaultdict(list)
    for k in both:
        s = gate_ratio(k)
        g = ("all runs even, s > 3" if all_runs_even(k) and s > 3 else "all runs even, s = 3" if all_runs_even(k)
             else "s <= 7/3 or no pairing" if s is None or s < THRESHOLD else "s >= 5/2, some odd run")
        groups[g].append(rad(B[k]) - rad(A[k]))
    print(f"radius gained between 2e7 and 2e8 steps, for the {len(both)} ants with no highway by 2e8:")
    for g in ("s <= 7/3 or no pairing", "s >= 5/2, some odd run", "all runs even, s > 3", "all runs even, s = 3"):
        v = sorted(groups[g])
        print(f"  {g:24s} {len(v):5d} ants: {v[0]} to {v[-1]} cells, median {v[len(v) // 2]}; gained fewer than 100: {sum(x < 100 for x in v)}")

    # rotations and mirror images of a rule are one ant from different uniform starts: how many distinct ones are there?
    words = lambda rules: len({cyclic_word(k) for k in rules})
    print(f"distinct rules up to rotation and mirror image: {words(R)} among all {len(R)}; {words(slow)} among the {len(slow)} within 128 cells; "
          f"{words([k for k in R if klass(k) == 's > 3, all runs even'])} among the 80 all-even with s > 3; "
          f"{words([k for k in R if klass(k) == 's = 3, all runs even'])} among the 24 all-even with s = 3")

    # Either letter can be taken as the open one. Is the choice ever ambiguous, with both above the threshold?
    from itertools import product
    two_sided = []
    for n in range(2, 16):
        for tail in product("RL", repeat=n - 1):
            rule = "R" + "".join(tail)
            sl, sr = gate_ratio_of(rule, "L"), gate_ratio_of(rule, "R")
            if sl is not None and sr is not None and sl > THRESHOLD and sr > THRESHOLD:
                two_sided.append((rule, all_runs_even(rule), sl == sr))
    print(f"strings of length 2 to 15 starting with R for which both letters give s > 1+sqrt2: {len(two_sided)}; "
          f"of these, with some odd run: {sum(not e for _, e, _ in two_sided)}; with two different ratios: {sum(not q for _, _, q in two_sided)}")


if __name__ == "__main__":
    main()
