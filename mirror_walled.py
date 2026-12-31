"""Does a redraw that leaves never-visited cells alone behave like the ant? Writes data/mirror_walled.json.

    python3 mirror_walled.py             # about 10 minutes

The mirror redraw of mirror.c draws the colour of a cell it has never read at random within its class. For
the ant such a cell still has colour 0. docs/mirror.md found that for rules with as many L's as R's the mirror
redraw walks off the board, and suggested, without testing it, that this difference is why. The "walled"
redraw redraws only cells that have been read before. Two questions:

  critical     For two rules with as many L's as R's, does the walled redraw stay on the board, and does it
               return and spread as the ant does? `RRLL`, and `RRRRLLRRLLLL`, which has runs of 4, 2, 2 and 4
               and is not a shorter rule with its letters repeated.
  subcritical  For the three rules of mirror_check.py, at 10^9 steps: is the walled redraw at least as close
               to the ant as the mirror redraw was?

PREDICTIONS below were written and committed before the walled redraw had been run for more than the 30,000
steps of the tests, whose statistics were not looked at."""
import concurrent.futures
import json
import pathlib

import mirror
from mirror_check import RADIUS, SIDE, distance

PREDICTIONS = {
    "1 stays": "critical rules, board 8,192 wide: no walled run reaches the edge in 10^9 steps",
    "2 cells": "critical rules at 10^8 steps: every walled run has read between half and twice as many distinct cells as the ant",
    "3 returns": "critical rules at 10^8 steps: every walled run has made between half and twice as many returns as the ant",
    "4 cells, subcritical": "each subcritical rule at 10^9 steps: the mean number of distinct cells read by the two walled runs is closer to the ant's than that of the two mirror runs",
    "5 tables": "each subcritical rule, each of the three tables: chi-square per degree of freedom of the ant against a walled run is below twice that of the two walled runs against each other",
    "6 home": "subcritical rules: the walled redraw's share of steps at home is not above the ant's in all six runs (the mirror redraw's was, in six of six)",
}
CRITICAL = {"RRLL": [1, 2, 3, 4], "RRRRLLRRLLLL": [1, 2]}
CRITICAL_STEPS = [10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9]
CRITICAL_SIDE = 8192
SUBCRITICAL = ["RRRRLL", "RRRRRRLL", "RRLLRRLLLL"]
YARD = 10 ** 9


def brief(r):
    return dict(steps=r["steps"], edge=r["edge"], returns=r["returns"], asymmetric=r["asymmetric"], home=r["home"], cells=r["cells"])


def critical(rule, mode, seed):
    return [brief(r) for r in mirror.run(rule, CRITICAL_STEPS, side=CRITICAL_SIDE, radius=0, mode=mode, seed=seed)]


def yard(rule, mode, seed):
    return mirror.run(rule, [YARD], side=SIDE, radius=RADIUS, mode=mode, seed=seed)[0]


def verdicts(out):
    v = {}
    walled = [(rule, rows) for rule, r in out["critical"].items() for rows in r["walled"].values()]
    v["1 stays"] = all(len(rows) == len(CRITICAL_STEPS) and not rows[-1]["edge"] for _, rows in walled)
    at = CRITICAL_STEPS.index(10 ** 8)
    within = lambda a, b: a is not None and 0.5 <= a / b <= 2
    get = lambda rows, key: rows[at][key] if len(rows) > at and rows[at]["steps"] == 10 ** 8 else None
    v["2 cells"] = all(within(get(rows, "cells"), out["critical"][rule]["ant"][at]["cells"]) for rule, rows in walled)
    v["3 returns"] = all(within(get(rows, "returns"), out["critical"][rule]["ant"][at]["returns"]) for rule, rows in walled)
    sub = out["subcritical"]
    mean = lambda r, a, b, key: (r[a][key] + r[b][key]) / 2
    v["4 cells, subcritical"] = all(abs(mean(r, "walled 1", "walled 2", "cells") - r["ant"]["cells"])
                                    < abs(mean(r, "mirror 1", "mirror 2", "cells") - r["ant"]["cells"]) for r in sub.values())
    v["5 tables"] = all(r["distance"][f"ant, walled {i}"][t] < 2 * r["distance"]["walled 1, walled 2"][t]
                        for r in sub.values() for i in (1, 2) for t in r["distance"]["walled 1, walled 2"])
    v["6 home"] = not all(r[f"walled {i}"]["home"] > r["ant"]["home"] for r in sub.values() for i in (1, 2))
    return v


def main():
    out = dict(predictions=PREDICTIONS, critical={}, subcritical={})
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        crit = {(rule, mode, seed): pool.submit(critical, rule, mode, seed)
                for rule, seeds in CRITICAL.items() for mode, seed in [("ant", 0)] + [("walled", s) for s in seeds]}
        sub = {(rule, mode, seed): pool.submit(yard, rule, mode, seed)
               for rule in SUBCRITICAL for mode, seed in (("ant", 0), ("walled", 1), ("walled", 2), ("mirror", 1), ("mirror", 2))}
        for rule, seeds in CRITICAL.items():
            out["critical"][rule] = dict(ant=crit[(rule, "ant", 0)].result(),
                                         walled={f"seed {s}": crit[(rule, "walled", s)].result() for s in seeds})
        for rule in SUBCRITICAL:
            r = {name: sub[(rule, mode, seed)].result() for name, mode, seed in
                 (("ant", "ant", 0), ("walled 1", "walled", 1), ("walled 2", "walled", 2), ("mirror 1", "mirror", 1), ("mirror 2", "mirror", 2))}
            pairs = (("ant", "walled 1"), ("ant", "walled 2"), ("walled 1", "walled 2"), ("ant", "mirror 1"), ("ant", "mirror 2"),
                     ("mirror 1", "mirror 2"), ("walled 1", "mirror 1"))
            out["subcritical"][rule] = dict({name: brief(v) for name, v in r.items()},
                                            distance={f"{a}, {b}": distance(r[a], r[b]) for a, b in pairs})
    out["verdicts"] = verdicts(out)
    (pathlib.Path(__file__).parent / "data" / "mirror_walled.json").write_text(json.dumps(out, indent=1) + "\n")

    print("| rule | walker | steps | left the board | returns | distinct cells read |\n|---|---|---|---|---|---|")
    for rule, r in out["critical"].items():
        for name, rows in [("the ant", r["ant"])] + [(f"walled redraw, {k}", v) for k, v in r["walled"].items()]:
            for row in rows:
                print(f"| `{rule}` | {name} | {row['steps']:,} | {'yes' if row['edge'] else 'no'} | {row['returns']:,} | {row['cells']:,} |")
    print("\n| rule | walker | share of steps at home | returns | distinct cells read | against the ant: reads above / below the line, visits near home |\n|---|---|---|---|---|---|")
    for rule, r in out["subcritical"].items():
        for name in ("ant", "walled 1", "walled 2", "mirror 1", "mirror 2"):
            d = r["distance"].get(f"ant, {name}")
            far = "" if d is None else f"{d['reads above the line']} / {d['reads below the line']} / {d['visits near home']}"
            print(f"| `{rule}` | {name} | {r[name]['home'] / r[name]['steps']:.6f} | {r[name]['returns']:,} | {r[name]['cells']:,} | {far} |")
        for pair in ("walled 1, walled 2", "mirror 1, mirror 2", "walled 1, mirror 1"):
            d = r["distance"][pair]
            print(f"| `{rule}` | {pair}, against each other | | | | {d['reads above the line']} / {d['reads below the line']} / {d['visits near home']} |")
    print()
    for name, text in PREDICTIONS.items():
        print(f"{'HELD  ' if out['verdicts'][name] else 'FAILED'} {name}: {text}")


if __name__ == "__main__":
    main()
