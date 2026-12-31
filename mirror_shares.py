"""Does an all-even ant's share of time at home depend only on its share of R's? Writes data/mirror_shares.json.

    python3 mirror_shares.py             # about 12 minutes

For a rule whose letters come in pairs from the first letter on (every all-even rule that starts at the
beginning of a run), the mirror redraw shows an R on an even colour with chance (number of R's) / (length),
the same letter again if it comes back within the loop, and on an odd colour the letter its class fixes. So
its walk should be one and the same for every such rule with the same share of R's. If the ants follow the
count that the redraw samples, their positions should then agree across such rules too. Two parts:

  seeds   For four rules, eight runs each of the walled and of the mirror redraw at 10^9 steps: the mean and
          spread of the share of steps at home and of the share that are returns, against the ant. And the
          mirror redraw of a second rule with two R's in three, against that of `RRRRLL`.
  rules   The ants of other rules with the same shares of R's, at 10^9 steps: rotations, other arrangements
          with a run of length 2, one rule with its letters doubled, and three rules with runs of 4 and 6,
          a kind not tried before.

t below is (the ant's share - the mean of the eight runs) / (their standard deviation * sqrt(1 + 1/8)): the
ant treated as a ninth run. Beyond 3.5 either way would happen once in a hundred times by chance.

PREDICTIONS below were written and committed before this script was run. What was known then: two runs of
each redraw for the first three rules (data/mirror_walled.json), in which all four runs for `RRRRRRLL` gave
a share of time at home 4 to 6 parts in 100,000 above the ant's."""
import concurrent.futures
import json
import math
import pathlib
import statistics

import mirror

PREDICTIONS = {
    "A1": "RRRRLL and RRLLRRLLLL: the ant's share of time at home is within t = 3.5 of the walled redraw's",
    "A2": "RRRRRRLL: the ant's share of time at home is more than t = 3.5 below the walled redraw's; the gap seen in two runs is real",
    "A3": "the mirror redraw of RRRRRRLLRRLL has the same mean share of time at home as that of RRRRLL, within 3.5 standard errors of the difference",
    "B1": "every rule in the families with a run of length 2, and the doubled rule, has a share of time at home within 0.00015 of the mean of the mirror redraw of its family",
    "B2": "no prediction for the three rules with runs of 4 and 6 (RRRRLLLLLL, RRLLLLLLRR, RRRRRRLLLL); my guess is that they agree as well",
}
YARD = 10 ** 9
SIDE = 2048
SEEDS = list(range(1, 9))
BASES = ["RRRRLL", "RRRRRRLL", "RRLLRRLLLL", "RRRRLLRRLL"]
SECOND = "RRRRRRLLRRLL"                       # two R's in three, like RRRRLL
FAMILIES = {                                  # base: other rules with the same share of R's
    "RRRRLL": ["RRLLRR", "RRRRRRLLRRLL", "RRLLRRRRRRLL", "RRRRRRRRLLLL"],
    "RRRRRRLL": ["RRRRLLRR", "RRLLRRRR"],
    "RRLLRRLLLL": ["RRLLLLRRLL", "RRRRLLLLLL", "RRLLLLLLRR"],
    "RRRRLLRRLL": ["RRLLRRRRLL", "RRLLRRLLRR", "RRRRRRLLLL"],
}
FOURS_AND_SIXES = ["RRRRLLLLLL", "RRLLLLLLRR", "RRRRRRLLLL"]


def shares(rule, mode="ant", seed=0):
    r = mirror.run(rule, [YARD], side=SIDE, radius=0, mode=mode, seed=seed)[0]
    return dict(steps=r["steps"], edge=r["edge"], home=r["home"], returns=r["returns"], cells=r["cells"], asymmetric=r["asymmetric"])


def summary(runs, key):
    values = [r[key] / r["steps"] for r in runs]
    return dict(mean=statistics.mean(values), sd=statistics.stdev(values), n=len(values))


def t_of(value, s):
    return (value - s["mean"]) / (s["sd"] * math.sqrt(1 + 1 / s["n"]))


def describe(rule):
    return dict(runs=mirror.runs(rule), share_of_r=rule.count("R") / len(rule), pairs=all(rule[i] == rule[i + 1] for i in range(0, len(rule), 2)),
                run_of_two=2 in mirror.runs(rule))


def main():
    out = dict(predictions=PREDICTIONS, steps=YARD, seeds={}, rules={})
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        redraws = {(rule, mode, seed): pool.submit(shares, rule, mode, seed)
                   for rule in BASES for mode in ("walled", "mirror") for seed in SEEDS}
        redraws.update({(SECOND, "mirror", seed): pool.submit(shares, SECOND, "mirror", seed) for seed in SEEDS})
        ants = {rule: pool.submit(shares, rule) for base, others in FAMILIES.items() for rule in [base] + others}
        for rule in BASES + [SECOND]:
            entry = dict(describe(rule), ant=ants[rule].result())
            for mode in ("walled", "mirror"):
                if (rule, mode, 1) in redraws:
                    runs = [redraws[(rule, mode, seed)].result() for seed in SEEDS]
                    entry[mode] = dict(runs=runs, home=summary(runs, "home"), returns=summary(runs, "returns"),
                                       stayed=not any(r["edge"] for r in runs))
                    entry[mode]["t"] = {key: t_of(entry["ant"][key] / entry["ant"]["steps"], entry[mode][key]) for key in ("home", "returns")}
            out["seeds"][rule] = entry
        for base, others in FAMILIES.items():
            for rule in [base] + others:
                a = ants[rule].result()
                m = out["seeds"][base]["mirror"]
                out["rules"][rule] = dict(describe(rule), base=base, ant=a,
                                          home_minus_redraw=a["home"] / a["steps"] - m["home"]["mean"],
                                          t={key: t_of(a[key] / a["steps"], m[key]) for key in ("home", "returns")})
    s = out["seeds"]
    a, b = s["RRRRLL"]["mirror"]["home"], s[SECOND]["mirror"]["home"]
    gap = (b["mean"] - a["mean"]) / math.sqrt(a["sd"] ** 2 / a["n"] + b["sd"] ** 2 / b["n"])
    out["second_against_first"] = dict(difference=b["mean"] - a["mean"], in_standard_errors=gap)
    with_two = [r for r in out["rules"] if r not in FOURS_AND_SIXES]
    out["verdicts"] = {
        "A1": all(abs(s[r]["walled"]["t"]["home"]) < 3.5 for r in ("RRRRLL", "RRLLRRLLLL")),
        "A2": s["RRRRRRLL"]["walled"]["t"]["home"] < -3.5,
        "A3": abs(gap) < 3.5,
        "B1": all(abs(out["rules"][r]["home_minus_redraw"]) < 0.00015 for r in with_two),
        "B2": None,
    }
    (pathlib.Path(__file__).parent / "data" / "mirror_shares.json").write_text(json.dumps(out, indent=1) + "\n")

    print("| rule | walker | share of steps at home: mean of 8, spread | the ant | t | share that are returns: mean of 8, spread | the ant | t |\n|---|---|---|---|---|---|---|---|")
    for rule, e in s.items():
        for mode in ("walled", "mirror"):
            if mode in e:
                m, ant = e[mode], e["ant"]
                print(f"| `{rule}` | {mode} redraw | {m['home']['mean']:.6f}, {m['home']['sd']:.6f} | {ant['home'] / ant['steps']:.6f} | {m['t']['home']:+.2f} | "
                      f"{m['returns']['mean']:.6f}, {m['returns']['sd']:.6f} | {ant['returns'] / ant['steps']:.6f} | {m['t']['returns']:+.2f} |")
    print(f"\nmirror redraw of {SECOND} minus that of RRRRLL, share at home: {out['second_against_first']['difference']:+.6f}, {gap:+.2f} standard errors")
    print("\n| rule | runs | family of | share of steps at home, the ant | minus the family's mirror redraw | t | share that are returns | t |\n|---|---|---|---|---|---|---|---|")
    for rule, e in out["rules"].items():
        ant = e["ant"]
        print(f"| `{rule}` | {', '.join(map(str, e['runs']))} | `{e['base']}` | {ant['home'] / ant['steps']:.6f} | {e['home_minus_redraw']:+.6f} | {e['t']['home']:+.2f} | "
              f"{ant['returns'] / ant['steps']:.6f} | {e['t']['returns']:+.2f} |")
    print()
    for name, text in PREDICTIONS.items():
        verdict = out["verdicts"][name]
        print(f"{'      ' if verdict is None else 'HELD  ' if verdict else 'FAILED'} {name}: {text}")


if __name__ == "__main__":
    main()
