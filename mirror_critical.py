"""All-even ants with as many L's as R's: how fast do the returns to the start thin out? Writes
data/mirror_critical.json.

    python3 mirror_critical.py            # about 6 minutes

By Claude Opus 5.6's derivation (docs/mirror.md; not checked here), for an all-even rule the count over
mirror-symmetric states is a 4-state Potts model on a half-plane, critical when the rule has as many L's as
R's. It argued from the dimension
3/2 of the critical loops that the share of steps that are returns to the start should then fall like the
number of steps to the power -1/6, a factor 10^(1/6) = 1.468 per decade, and measured 1.464 and 1.467 for
RRLL between 10^6 and 10^8 steps. This script was written after that, to test the prediction further out and
on a second rule that had not been run. Shown the result (the factor drifts below 1.468), Opus withdrew that
argument and predicted, before it was measured here, that the number of distinct cells read grows by about
3.92 and 3.90 over the last two decades (4.64 on the withdrawn argument); the script counts those too."""
import concurrent.futures
import json
import pathlib

import mirror

RULES = ["RRLL", "RRRRLLLL"]
CHECKPOINTS = [10 ** k for k in range(6, 11)]


def one(rule):
    rows = [dict(steps=r["steps"], edge=r["edge"], returns=r["returns"], asymmetric=r["asymmetric"], cells=r["cells"],
                 return_share=r["returns"] / r["steps"]) for r in mirror.run(rule, CHECKPOINTS, side=8192, radius=0)]
    for a, b in zip(rows, rows[1:]):
        b["falls_by"] = round(a["return_share"] / b["return_share"], 4)
        b["cells_grow_by"] = round(b["cells"] / a["cells"], 4)
    for r in rows:
        r["return_share"] = round(r["return_share"], 8)
    return rows


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        out = dict(predicted_factor_per_decade=round(10 ** (1 / 6), 4), rules=dict(zip(RULES, pool.map(one, RULES))))
    (pathlib.Path(__file__).parent / "data" / "mirror_critical.json").write_text(json.dumps(out, indent=1) + "\n")
    print("predicted factor per decade", out["predicted_factor_per_decade"])
    print("| rule | steps | returns | asymmetric | share of steps that are returns | falls by | distinct cells read | grows by |\n|---|---|---|---|---|---|---|---|")
    for rule, rows in out["rules"].items():
        for r in rows:
            print(f"| `{rule}` | {r['steps']:.0e}{' (edge)' if r['edge'] else ''} | {r['returns']:,} | {r['asymmetric']} | {r['returns'] / r['steps']:.6f} | {r.get('falls_by', '')} | {r['cells']:,} | {r.get('cells_grow_by', '')} |")


if __name__ == "__main__":
    main()
