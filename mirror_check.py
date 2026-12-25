"""Ants whose runs are all even: the mirror, and the count that goes with it. Writes data/mirror.json and
prints the tables of docs/mirror.md.

    python3 mirror_check.py            # about 8 minutes on two cores
    python3 mirror_check.py --quick    # the same with 100 times fewer steps, to see that it runs

Four things are measured.

  law        For three all-even rules, up to 10^10 steps: at how many returns to the start the board
             differs from its mirror image, how the ant crosses the mirror line, how many colourings of the
             cells around home it shows by heading (against the count worked out from the symmetry), and
             whether it reads the colours of a class equally often, separately in the half above the mirror
             line and in the half below (chi-square per degree of freedom over the situations of reads.py).
  controls   The same counts of returns for two rules without the property.
  three_way  The ant against two randomised ants over 10^9 steps: "plain" redraws a cell's colour within
             its class before every read, and the count over all states with the ant's two parities is
             stationary for it; "mirror" redraws a cell together with its mirror image before its first
             read of each loop, and the count over mirror-symmetric states is stationary for it. The distance between two runs is a
             two-sample chi-square per degree of freedom; the distance between two mirror runs with
             different seeds says how large it is for two samples of the same thing.
  scan       Every rule of 2 to 8 letters that starts with R and has both letters, 10^6 steps each: is the
             board symmetric at every return exactly when all the runs are even?"""
import concurrent.futures
import itertools
import json
import pathlib
import sys
from collections import Counter, defaultdict

import mirror
import reads

QUICK = "--quick" in sys.argv
SCALE = 100 if QUICK else 1
CHECKPOINTS = [10 ** 8 // SCALE, 10 ** 9 // SCALE, 10 ** 10 // SCALE]
YARD = 10 ** 9 // SCALE
RULES = ["RRRRLL", "RRRRRRLL", "RRLLRRLLLL"]
CONTROLS = ["RRRLL", "RRRRRLRL"]
SIDE, RADIUS, LEAST, SCAN_STEPS = 2048, 6, 1000, 10 ** 6 // SCALE


def half_test(result, rule, half):
    situations = defaultdict(Counter)
    for (h, key, d, c), k in result["f2"].items():
        if h == half:
            situations[(key, d)][c] += k
    t = reads.pooled(situations.values(), reads.classes_string(rule), LEAST)
    return dict(chi2=round(t["chi2"], 3), dof=t["dof"], per_dof=round(t["chi2"] / t["dof"], 4) if t["dof"] else None)


def counts(result):
    return dict(steps=result["steps"], edge=result["edge"], returns=result["returns"], asymmetric=result["asymmetric"],
                up_elsewhere=result["up_elsewhere"], down=result["down"],
                home_share=round(result["home"] / result["steps"], 7), return_share=round(result["returns"] / result["steps"], 7))


def ant(rule):
    rows = []
    for result in mirror.run(rule, CHECKPOINTS, side=SIDE, radius=RADIUS):
        seen = Counter(k[0] for k in result["f3"])
        row = counts(result)
        row.update(upper=half_test(result, rule, 0), lower=half_test(result, rule, 1),
                   colourings=[seen[d] for d in range(4)],
                   formula=mirror.home_colourings_count(rule.count("R"), rule.count("L")))
        rows.append(row)
    return rows, result if result["steps"] == YARD else None


def ant_at_yard(rule):
    return mirror.run(rule, [YARD], side=SIDE, radius=RADIUS)[0]


def yard(rule, mode, seed):
    return mirror.run(rule, [YARD], side=SIDE, radius=RADIUS, mode=mode, seed=seed)[0]


def distance(a, b):
    out = {}
    for name, table in (("reads above the line", lambda r: {k[1:]: v for k, v in r["f2"].items() if k[0] == 0}),
                        ("reads below the line", lambda r: {k[1:]: v for k, v in r["f2"].items() if k[0] == 1}),
                        ("visits near home", lambda r: r["f1"])):
        t = mirror.two_sample(table(a), table(b), LEAST)
        out[name] = round(t["chi2"] / t["dof"], 3) if t["dof"] > 0 else None
    return out


def scan_one(rule):
    r = mirror.run(rule, [SCAN_STEPS], side=4096, radius=0)[0]
    return dict(even_runs=mirror.even_runs(rule), returns=r["returns"], asymmetric=r["asymmetric"], edge=r["edge"])


def main():
    scan_rules = ["R" + "".join(t) for n in range(2, 9) for t in itertools.product("RL", repeat=n - 1) if "L" in t]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        ants = {rule: pool.submit(ant, rule) for rule in RULES}
        at_yard = {rule: pool.submit(ant_at_yard, rule) for rule in RULES}
        yards = {(rule, mode, seed): pool.submit(yard, rule, mode, seed)
                 for rule in RULES for mode, seed in (("plain", 1), ("mirror", 1), ("mirror", 2))}
        controls = {rule: pool.submit(lambda r: counts(mirror.run(r, [CHECKPOINTS[0]], side=SIDE, radius=0)[0]), rule)
                    for rule in CONTROLS}
        scan = dict(zip(scan_rules, pool.map(scan_one, scan_rules)))

    three = {}
    for rule in RULES:
        a = at_yard[rule].result()
        p, m1, m2 = (yards[(rule, mode, seed)].result() for mode, seed in (("plain", 1), ("mirror", 1), ("mirror", 2)))
        three[rule] = dict(steps=YARD, ant=counts(a), plain=counts(p), mirror_1=counts(m1), mirror_2=counts(m2),
                           distance={"ant, mirror 1": distance(a, m1), "ant, mirror 2": distance(a, m2),
                                     "mirror 1, mirror 2": distance(m1, m2), "ant, plain": distance(a, p)})
    even = {r: v for r, v in scan.items() if v["even_runs"]}
    other = {r: v for r, v in scan.items() if not v["even_runs"]}
    out = dict(checkpoints=CHECKPOINTS, side=SIDE, radius=RADIUS, least=LEAST,
               law={rule: ants[rule].result()[0] for rule in RULES},
               controls={rule: controls[rule].result() for rule in CONTROLS},
               three_way=three,
               scan=dict(steps=SCAN_STEPS, rules=len(scan), even_runs=len(even),
                         even_runs_symmetric_at_every_return=sum(v["asymmetric"] == 0 for v in even.values()),
                         even_runs_fewest_returns=min(v["returns"] for v in even.values()),
                         others=len(other),
                         others_with_an_asymmetric_return=sum(v["asymmetric"] > 0 for v in other.values()),
                         others_without=sorted(r for r, v in other.items() if v["asymmetric"] == 0),
                         even_rules=sorted(even)))
    if not QUICK:
        (pathlib.Path(__file__).parent / "data" / "mirror.json").write_text(json.dumps(out, indent=1) + "\n")

    show = lambda v: "-" if v is None else f"{v:.3g}"
    print("the law, at", ", ".join(f"{c:.0e}" for c in CHECKPOINTS), "steps")
    print("| rule | returns to the start | asymmetric | other crossings upward | reads above the line | reads below | colourings around home, by heading | counted from the symmetry |\n|---|---|---|---|---|---|---|---|")
    for rule, rows in out["law"].items():
        last = rows[-1]
        print(f"| `{rule}` | {last['returns']:,} | {last['asymmetric']} | {last['up_elsewhere']} | "
              + " / ".join(show(r["upper"]["per_dof"]) for r in rows) + " | " + " / ".join(show(r["lower"]["per_dof"]) for r in rows)
              + f" | {last['colourings']} = {sum(last['colourings'])} | {last['formula']} = {sum(last['formula'])} |")
    print("\ncontrols, at", f"{CHECKPOINTS[0]:.0e}", "steps")
    for rule, c in out["controls"].items():
        print(f"| `{rule}` | returns {c['returns']:,} | asymmetric {c['asymmetric']:,} |")
    print(f"\nthe ant against two randomised ants, {YARD:.0e} steps: share of steps circling home / share that are returns")
    print("| rule | ant | mirror redraw, seed 1 | seed 2 | plain redraw |\n|---|---|---|---|---|")
    for rule, t in three.items():
        f = lambda c: f"{c['home_share']:.6f} / {c['return_share']:.6f}"
        print(f"| `{rule}` | {f(t['ant'])} | {f(t['mirror_1'])} | {f(t['mirror_2'])} | {f(t['plain'])} |")
    print("\ndistances (two-sample chi-square per degree of freedom)")
    print("| rule | table | ant, mirror 1 | ant, mirror 2 | mirror 1, mirror 2 | ant, plain |\n|---|---|---|---|---|---|")
    for rule, t in three.items():
        for name in ("reads above the line", "reads below the line", "visits near home"):
            print(f"| `{rule}` | {name} | " + " | ".join(show(t["distance"][pair][name]) for pair in
                  ("ant, mirror 1", "ant, mirror 2", "mirror 1, mirror 2", "ant, plain")) + " |")
    s = out["scan"]
    print(f"\nscan: {s['rules']} rules, {s['steps']:.0e} steps each. All runs even: {s['even_runs']}, symmetric at every return: "
          f"{s['even_runs_symmetric_at_every_return']} (fewest returns {s['even_runs_fewest_returns']}). Others: {s['others']}, "
          f"with an asymmetric return: {s['others_with_an_asymmetric_return']}; without: {s['others_without']}")


if __name__ == "__main__":
    main()
