"""All-even rules with runs of 4 and 6: do they follow the mirror count in what they read? Writes
data/mirror_four_six.json.

    python3 mirror_four_six.py           # about a minute

docs/mirror.md has two kinds of all-even rule. Those with a run of length 2 read their colours as the count
over mirror-symmetric states requires, as far as tried. Those that are a shorter rule with every letter
repeated do not, and cannot. A rule with runs of 4 and 6 is neither: it has no run of length 2, and halving
its runs gives runs of 2 and 3, which is not an all-even rule. mirror_shares.py found that three such rules
have the positions of their family. This script asks about their colours, as mirror_fours.py did for the
repeated rules: the same tables, at 10^8 steps, against two runs of the mirror redraw. `RRLLRRLLLL` and
`RRRRLLRRLL`, with the same shares of R's and a run of length 2, are the controls.

PREDICTIONS below were written and committed before this script was run."""
import concurrent.futures
import json
import pathlib

import mirror
from mirror_check import RADIUS, SIDE, counts, distance, half_test

PREDICTIONS = {
    "C1": "each of the three rules with runs of 4 and 6 reads the colours of a class equally often above the line: chi-square per degree of freedom below 2 (the repeated rules gave ten thousand)",
    "C2": "on each of the three tables each of them is no farther from a run of the mirror redraw than twice the distance between two such runs",
}
STEPS = 10 ** 8
RULES = ["RRRRLLLLLL", "RRLLLLLLRR", "RRRRRRLLLL"]
CONTROLS = ["RRLLRRLLLL", "RRRRLLRRLL"]


def one(rule, mode, seed):
    return mirror.run(rule, [STEPS], side=SIDE, radius=RADIUS, mode=mode, seed=seed)[0]


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {(rule, mode, seed): pool.submit(one, rule, mode, seed)
                for rule in RULES + CONTROLS for mode, seed in (("ant", 0), ("mirror", 1), ("mirror", 2))}
    out = dict(predictions=PREDICTIONS, steps=STEPS, rules={})
    for rule in RULES + CONTROLS:
        a, m1, m2 = (jobs[(rule, mode, seed)].result() for mode, seed in (("ant", 0), ("mirror", 1), ("mirror", 2)))
        out["rules"][rule] = dict(
            runs=mirror.runs(rule), control=rule in CONTROLS,
            ant=dict(counts(a), home=a["home"], above=half_test(a, rule, 0), below=half_test(a, rule, 1), colourings=len(a["f3"])),
            mirror_1=dict(counts(m1), home=m1["home"], above=half_test(m1, rule, 0), below=half_test(m1, rule, 1), colourings=len(m1["f3"])),
            mirror_2=dict(colourings=len(m2["f3"])),
            counted=sum(mirror.home_colourings_count(rule.count("R"), rule.count("L"))),
            distance={"ant, mirror 1": distance(a, m1), "ant, mirror 2": distance(a, m2), "mirror 1, mirror 2": distance(m1, m2)})
    r = out["rules"]
    out["verdicts"] = {
        "C1": all(r[rule]["ant"]["above"]["per_dof"] < 2 for rule in RULES),
        "C2": all(r[rule]["distance"][f"ant, mirror {i}"][t] <= 2 * r[rule]["distance"]["mirror 1, mirror 2"][t]
                  for rule in RULES for i in (1, 2) for t in r[rule]["distance"]["mirror 1, mirror 2"]),
    }
    (pathlib.Path(__file__).parent / "data" / "mirror_four_six.json").write_text(json.dumps(out, indent=1) + "\n")
    print("| rule | runs | reads above the line, by class: ant / mirror redraw | below the line: ant / mirror redraw | ant against redraw 1, redraw 2 / redraw against redraw: reads above | reads below | visits near home | colourings around home: ant / redraw 1, 2 / counted | left the board |\n|---|---|---|---|---|---|---|---|---|")
    for rule, v in r.items():
        d = v["distance"]
        f = lambda t: f"{d['ant, mirror 1'][t]}, {d['ant, mirror 2'][t]} / {d['mirror 1, mirror 2'][t]}"
        print(f"| `{rule}` | {', '.join(map(str, v['runs']))} | {v['ant']['above']['per_dof']} / {v['mirror_1']['above']['per_dof']} | "
              f"{v['ant']['below']['per_dof']} / {v['mirror_1']['below']['per_dof']} | {f('reads above the line')} | {f('reads below the line')} | {f('visits near home')} | "
              f"{v['ant']['colourings']} / {v['mirror_1']['colourings']}, {v['mirror_2']['colourings']} / {v['counted']} | "
              f"{'yes' if v['ant']['edge'] or v['mirror_1']['edge'] else 'no'} |")
    print()
    for name, text in PREDICTIONS.items():
        print(f"{'HELD  ' if out['verdicts'][name] else 'FAILED'} {name}: {text}")


if __name__ == "__main__":
    main()
