"""Six ants to 10^11 steps: do ants with the same share of R's converge on the same share of time at home?
Writes data/ratio_long.json.

    python3 ratio_long.py                # about 3 hours on two cores

docs/mirror.md found that among all-even rules whose letters come in pairs, the share of time at home agreed
within a family of equal share of R's to between 0.000001 and 0.000013 at 10^9 steps, in three comparisons
between different rules. If the ants follow one count, those differences should go on shrinking. If a
difference stays, the two ants do not have the same limit, and the guess of docs/mirror.md is wrong in its
exact form. This runs the three pairs a hundred times longer. No randomised ant is involved.

Each ant's result is kept in a file of its own as soon as it finishes (in ~/.cache/slow-ants/ratio_long), so
that an interrupted run can be resumed.

PREDICTIONS below were written and committed before this script was run."""
import concurrent.futures
import json
import os
import pathlib

import mirror

PREDICTIONS = {
    "L1": "no run reaches the edge of the board or has an asymmetric return",
    "L2": "at 10^11 steps the two ants of each pair differ in the share of time at home by less than 0.000004",
    "L3": "the largest of the three differences at 10^11 steps is smaller than the largest at 10^9 steps",
    "L4": "at 10^11 steps the two ants of each pair differ in the share of steps that are returns by less than 0.0000015",
}
PAIRS = [("RRRRLL", "RRRRRRLLRRLL"), ("RRLLRRLLLL", "RRRRLLLLLL"), ("RRRRLLRRLL", "RRRRRRLLLL")]
CHECKPOINTS = [10 ** 9, 10 ** 10, 3 * 10 ** 10, 10 ** 11]
SIDE = 2048
KEEP = pathlib.Path.home() / ".cache" / "slow-ants" / "ratio_long"


def ant(rule):
    part = KEEP / f"{rule}.json"
    if part.exists():
        return json.loads(part.read_text())
    rows = [dict(steps=r["steps"], edge=r["edge"], home=r["home"], returns=r["returns"], asymmetric=r["asymmetric"], cells=r["cells"])
            for r in mirror.run(rule, CHECKPOINTS, side=SIDE, radius=0)]
    KEEP.mkdir(parents=True, exist_ok=True)
    part.write_text(json.dumps(rows))
    return rows


def main():
    os.nice(10)
    rules = [rule for pair in PAIRS for rule in pair]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        ants = dict(zip(rules, pool.map(ant, rules)))
    out = dict(predictions=PREDICTIONS, ants=ants, pairs=[])
    for a, b in PAIRS:
        rows = []
        for i, steps in enumerate(CHECKPOINTS):
            x, y = ants[a][i], ants[b][i]
            whole = x["steps"] == steps and y["steps"] == steps
            rows.append(dict(steps=steps, whole=whole,
                             home_difference=x["home"] / x["steps"] - y["home"] / y["steps"],
                             returns_difference=x["returns"] / x["steps"] - y["returns"] / y["steps"]))
        out["pairs"].append(dict(first=a, second=b, at=rows))
    last = [p["at"][-1] for p in out["pairs"]]
    first = [p["at"][0] for p in out["pairs"]]
    out["verdicts"] = {
        "L1": all(len(rows) == len(CHECKPOINTS) and not rows[-1]["edge"] and rows[-1]["asymmetric"] == 0 for rows in ants.values()),
        "L2": all(r["whole"] and abs(r["home_difference"]) < 0.000004 for r in last),
        "L3": max(abs(r["home_difference"]) for r in last) < max(abs(r["home_difference"]) for r in first),
        "L4": all(r["whole"] and abs(r["returns_difference"]) < 0.0000015 for r in last),
    }
    (pathlib.Path(__file__).parent / "data" / "ratio_long.json").write_text(json.dumps(out, indent=1) + "\n")
    print("| rule | steps | share of steps at home | share that are returns | distinct cells read |\n|---|---|---|---|---|")
    for rule, rows in ants.items():
        for r in rows:
            print(f"| `{rule}` | {r['steps']:,} | {r['home'] / r['steps']:.7f} | {r['returns'] / r['steps']:.7f} | {r['cells']:,} |")
    print("\n| pair | steps | difference in the share at home | difference in the share of returns |\n|---|---|---|---|")
    for p in out["pairs"]:
        for r in p["at"]:
            print(f"| `{p['first']}`, `{p['second']}` | {r['steps']:,} | {r['home_difference']:+.7f} | {r['returns_difference']:+.7f} |")
    print()
    for name, text in PREDICTIONS.items():
        print(f"{'HELD  ' if out['verdicts'][name] else 'FAILED'} {name}: {text}")


if __name__ == "__main__":
    main()
