"""More runs of the redraws, after a referee's report on "A redraw with a wall". Writes data/mirror_more.json.

    python3 mirror_more.py               # about 28 minutes

The referee of that section (docs/mirror.md, Limits) made two points that needed more runs than were there.

  critical  Six walled runs are too few to say how far an ant lies from the walled redraw: the referee ran 120
            short ones and found that their numbers of cells read scatter by 7% to 9%, so that the ant of
            `RRRRLLRRLLLL` is inside the scatter and the ant of `RRLL` far outside. Here: 32 walled runs of
            each rule, to 10^8 steps. No prediction; the referee's result was known.
  gap       mirror_shares.py compared the ant with the scatter of single runs of a redraw. The ants are
            steadier than that, so the fair comparison is with the mean of the runs, and by it the ants of
            `RRRRLLRRLL` and its family stood 4 to 5 parts in 100,000 above both redraws, about 3 standard
            errors each. Here: 40 runs of each redraw at 10^9 steps (seeds 1 to 8 are those of
            mirror_shares.py), for that rule and for `RRRRLL`, against the ants of their families.

PREDICTIONS below were written and committed before this script was run."""
import concurrent.futures
import json
import math
import pathlib
import statistics

import mirror
from mirror_shares import FAMILIES

PREDICTIONS = {
    "G1": "RRRRLLRRLL: for each redraw the mean share of time at home of 40 runs is more than 3 standard errors below that of the family's ants: the gap is real",
    "G2": "RRRRLL: for each redraw the mean of 40 runs is within 3 standard errors of that of the family's ants",
}
CRITICAL = ["RRLL", "RRRRLLRRLLLL"]
CRITICAL_STEPS = [10 ** 6, 10 ** 7, 10 ** 8]
CRITICAL_SEEDS = list(range(1, 33))
GAP = ["RRRRLLRRLL", "RRRRLL"]
YARD = 10 ** 9
GAP_SEEDS = list(range(1, 41))


def brief(r):
    return dict(steps=r["steps"], edge=r["edge"], home=r["home"], returns=r["returns"], cells=r["cells"], asymmetric=r["asymmetric"])


def critical(rule, mode, seed):
    return [brief(r) for r in mirror.run(rule, CRITICAL_STEPS, side=8192, radius=0, mode=mode, seed=seed)]


def yard(rule, mode="ant", seed=0):
    return brief(mirror.run(rule, [YARD], side=2048, radius=0, mode=mode, seed=seed)[0])


def spread(values, ant):
    mean, sd = statistics.mean(values), statistics.stdev(values)
    return dict(mean=mean, sd=sd, least=min(values), most=max(values), ant=ant, ant_in_sd=(ant - mean) / sd, runs_below_the_ant=sum(v < ant for v in values), runs=len(values))


def main():
    out = dict(predictions=PREDICTIONS, critical={}, gap={})
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        crit = {(rule, mode, seed): pool.submit(critical, rule, mode, seed)
                for rule in CRITICAL for mode, seed in [("ant", 0)] + [("walled", s) for s in CRITICAL_SEEDS]}
        redraw = {(rule, mode, seed): pool.submit(yard, rule, mode, seed) for rule in GAP for mode in ("walled", "mirror") for seed in GAP_SEEDS}
        ants = {rule: pool.submit(yard, rule) for base in GAP for rule in [base] + FAMILIES[base]}
        for rule in CRITICAL:
            ant = crit[(rule, "ant", 0)].result()
            runs = [crit[(rule, "walled", s)].result() for s in CRITICAL_SEEDS]
            entry = dict(stayed=all(len(r) == len(CRITICAL_STEPS) and not r[-1]["edge"] for r in runs), asymmetric=sum(r[-1]["asymmetric"] for r in runs), at={})
            for i, steps in enumerate(CRITICAL_STEPS):
                entry["at"][str(steps)] = dict(
                    cells=spread([r[i]["cells"] for r in runs], ant[i]["cells"]),
                    returns=spread([r[i]["returns"] for r in runs], ant[i]["returns"]),
                    returns_per_step_at_home=spread([r[i]["returns"] / r[i]["home"] for r in runs], ant[i]["returns"] / ant[i]["home"]))
            out["critical"][rule] = entry
        for base in GAP:
            family = {rule: ants[rule].result() for rule in [base] + FAMILIES[base]}
            entry = dict(ants={rule: dict(a, home_share=a["home"] / a["steps"], return_share=a["returns"] / a["steps"]) for rule, a in family.items()})
            for key, name in (("home", "home_share"), ("returns", "return_share")):
                values = [a[key] / a["steps"] for a in family.values()]
                entry[f"ants_{name}"] = dict(mean=statistics.mean(values), sd=statistics.stdev(values), n=len(values))
            for mode in ("walled", "mirror"):
                runs = [redraw[(base, mode, s)].result() for s in GAP_SEEDS]
                entry[mode] = dict(stayed=not any(r["edge"] for r in runs), runs=runs)
                for key, name in (("home", "home_share"), ("returns", "return_share")):
                    values = [r[key] / r["steps"] for r in runs]
                    mean, sd = statistics.mean(values), statistics.stdev(values)
                    a = entry[f"ants_{name}"]
                    se = math.sqrt(sd ** 2 / len(values) + a["sd"] ** 2 / a["n"])
                    entry[mode][name] = dict(mean=mean, sd=sd, n=len(values), standard_error=sd / math.sqrt(len(values)),
                                             ants_minus_mean=a["mean"] - mean, in_standard_errors=(a["mean"] - mean) / se,
                                             runs_below_the_ants=sum(v < a["mean"] for v in values))
            out["gap"][base] = entry
    g = out["gap"]
    out["verdicts"] = {
        "G1": all(g["RRRRLLRRLL"][m]["home_share"]["in_standard_errors"] > 3 for m in ("walled", "mirror")),
        "G2": all(abs(g["RRRRLL"][m]["home_share"]["in_standard_errors"]) < 3 for m in ("walled", "mirror")),
    }
    (pathlib.Path(__file__).parent / "data" / "mirror_more.json").write_text(json.dumps(out, indent=1) + "\n")

    print("| rule | steps | quantity | 32 walled runs: mean | spread | least | most | the ant | the ant, in spreads from the mean | runs below the ant |\n|---|---|---|---|---|---|---|---|---|---|")
    for rule, e in out["critical"].items():
        for steps, at in e["at"].items():
            for name, f in (("cells", "{:,.0f}"), ("returns", "{:,.0f}"), ("returns_per_step_at_home", "{:.4f}")):
                v = at[name]
                print(f"| `{rule}` | {int(steps):,} | {name.replace('_', ' ')} | {f.format(v['mean'])} | {f.format(v['sd'])} | {f.format(v['least'])} | {f.format(v['most'])} | {f.format(v['ant'])} | {v['ant_in_sd']:+.2f} | {v['runs_below_the_ant']} of {v['runs']} |")
        print(f"`{rule}`: every walled run stayed on the board: {e['stayed']}; asymmetric returns: {e['asymmetric']}")
    print("\n| rule | share | the family's ants: mean, spread | redraw | mean of 40 | spread | standard error | ants minus mean | in standard errors | runs below the ants |\n|---|---|---|---|---|---|---|---|---|---|")
    for base, e in g.items():
        for name in ("home_share", "return_share"):
            a = e[f"ants_{name}"]
            for mode in ("walled", "mirror"):
                v = e[mode][name]
                print(f"| `{base}` | {name.replace('_', ' ')} | {a['mean']:.7f}, {a['sd']:.7f} | {mode} | {v['mean']:.7f} | {v['sd']:.7f} | {v['standard_error']:.7f} | {v['ants_minus_mean']:+.7f} | {v['in_standard_errors']:+.2f} | {v['runs_below_the_ants']} of {v['n']} |")
    print()
    for name, text in PREDICTIONS.items():
        print(f"{'HELD  ' if out['verdicts'][name] else 'FAILED'} {name}: {text}")


if __name__ == "__main__":
    main()
