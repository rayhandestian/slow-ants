"""The mirror redraw at the critical point: it does not stay. Writes data/mirror_escape.json.

    python3 mirror_escape.py             # seconds

docs/mirror.md compares all-even ants with a randomised ant, the mirror redraw of mirror.c. For rules with
as many L's as R's that comparison cannot be made: the redraw walks off the board. This script records how
soon, for two sizes of board and two seeds, next to the ant itself over 10^8 steps and next to the redraw of
`RRRRLL`, a rule with more R's than L's, which stays. `mirror_fours.py` ran the redraw of two of these rules
on the smaller board, and docs/mirror.md at first reported those runs without saying that they had stopped."""
import json
import pathlib

import mirror

STEPS = 10 ** 8
CRITICAL = ["RRLL", "RRRRLLLL", "RRRRRRLLLLLL"]
SIDES = [2048, 8192]
SEEDS = [1, 2]


def row(r):
    return dict(steps_run=r["steps"], reached_the_edge=r["edge"], returns=r["returns"], cells=r["cells"], colourings=len(r["f3"]))


def main():
    out = dict(steps=STEPS, rules={})
    for rule in CRITICAL + ["RRRRLL"]:
        out["rules"][rule] = dict(
            ant=row(mirror.run(rule, [STEPS], side=SIDES[0], radius=0)[0]),
            redraw={f"side {side}, seed {seed}": row(mirror.run(rule, [STEPS], side=side, radius=0, mode="mirror", seed=seed)[0])
                    for side in SIDES for seed in SEEDS})
    (pathlib.Path(__file__).parent / "data" / "mirror_escape.json").write_text(json.dumps(out, indent=1) + "\n")
    print("| rule | walker | board side | steps run | left the board | distinct cells read |\n|---|---|---|---|---|---|")
    for rule, r in out["rules"].items():
        print(f"| `{rule}` | the ant | {SIDES[0]} | {r['ant']['steps_run']:,} | {'yes' if r['ant']['reached_the_edge'] else 'no'} | {r['ant']['cells']:,} |")
        for name, v in r["redraw"].items():
            side, seed = name.replace("side ", "").replace(" seed ", "").split(",")
            print(f"| `{rule}` | redraw, seed {seed} | {side} | {v['steps_run']:,} | {'yes' if v['reached_the_edge'] else 'no'} | {v['cells']:,} |")


if __name__ == "__main__":
    main()
