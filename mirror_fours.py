"""All-even rules whose runs are all multiples of 4 or of 6: does the ant still follow the count over
mirror-symmetric states? Writes data/mirror_fours.json.

    python3 mirror_fours.py            # seconds

The three rules of mirror_check.py each have a run of length 2. An instance asked to referee docs/mirror.md
found, at 10^7 steps, that rules whose runs are all multiples of 4 differ from the mirror-redraw ant in what
they read, and show fewer colourings around home, while their visits near home still agree. This script
repeats that at 10^8 steps with the programs of this repository. RRRRRRRRLL (runs 8 and 2) is the control."""
import concurrent.futures
import json
import pathlib
from collections import Counter

import mirror
from mirror_check import LEAST, RADIUS, SIDE, counts, distance, half_test

STEPS = 10 ** 8
RULES = ["RRRRRRRRLL", "RRRRRRRRLLLL", "RRRRLLLLLLLL", "RRRRLLLL", "RRRRRRLLLLLL"]


def one(rule, mode, seed):
    return mirror.run(rule, [STEPS], side=SIDE, radius=RADIUS, mode=mode, seed=seed)[0]


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {(rule, mode, seed): pool.submit(one, rule, mode, seed)
                for rule in RULES for mode, seed in (("ant", 0), ("mirror", 1), ("mirror", 2))}
    out = dict(steps=STEPS, least=LEAST, rules={})
    for rule in RULES:
        a, m1, m2 = (jobs[(rule, mode, seed)].result() for mode, seed in (("ant", 0), ("mirror", 1), ("mirror", 2)))
        seen = lambda r: len(r["f3"])
        out["rules"][rule] = dict(
            runs=mirror.runs(rule), common_factor=mirror.run_gcd(rule),
            ant=dict(counts(a), home=a["home"], above=half_test(a, rule, 0), below=half_test(a, rule, 1), colourings=seen(a)),
            mirror_1=dict(counts(m1), home=m1["home"], above=half_test(m1, rule, 0), below=half_test(m1, rule, 1), colourings=seen(m1)),
            formula=sum(mirror.home_colourings_count(rule.count("R"), rule.count("L"))),
            distance={"ant, mirror 1": distance(a, m1), "mirror 1, mirror 2": distance(m1, m2)})
    (pathlib.Path(__file__).parent / "data" / "mirror_fours.json").write_text(json.dumps(out, indent=1) + "\n")
    show = lambda v: "-" if v is None else f"{v:.3g}"
    print("| rule | runs | reads above the line, by class: ant / mirror redraw | reads above, ant against redraw / redraw against redraw | visits near home, the same | colourings around home: ant / redraw / counted | at home: ant / redraw | asymmetric returns | note |\n|---|---|---|---|---|---|---|---|---|")
    for rule, r in out["rules"].items():
        d = r["distance"]
        print(f"| `{rule}` | {r['runs']} | {show(r['ant']['above']['per_dof'])} / {show(r['mirror_1']['above']['per_dof'])} | "
              f"{show(d['ant, mirror 1']['reads above the line'])} / {show(d['mirror 1, mirror 2']['reads above the line'])} | "
              f"{show(d['ant, mirror 1']['visits near home'])} / {show(d['mirror 1, mirror 2']['visits near home'])} | "
              f"{r['ant']['colourings']} / {r['mirror_1']['colourings']} / {r['formula']} | "
              f"{r['ant']['home'] / r['ant']['steps']:.6f} / {r['mirror_1']['home'] / r['mirror_1']['steps']:.6f} | {r['ant']['asymmetric']} |"
              + (f" the redraw left the board after {r['mirror_1']['steps']:,} steps |" if r["mirror_1"]["edge"] else " |"))


if __name__ == "__main__":
    main()
