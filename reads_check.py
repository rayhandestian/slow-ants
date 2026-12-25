"""Does a slow ant read what the count says it should? Writes data/reads.json and prints the tables
of docs/reads.md.

    python3 reads_check.py            # about 25 minutes on two cores
    python3 reads_check.py --quick    # the same with 100 times fewer steps, to see that it runs

Under the uniform measure on the states that share the ant's conserved parities, the colour under the
ant is uniform within its class whatever the situation. Three ways of splitting the reads are tested:
by situation (the classes of the eight neighbouring cells and the ant's heading), by cell and heading
near the start, and jointly for the four cells around home. The statistic is chi-square per degree of
freedom. It is used as a description, not for p-values: the reads are not independent draws. What
decides is how it changes with the length of the run. A difference that does not go away makes it
grow in proportion to the number of steps; if there is none it stays where it is.

PREDICTIONS below was written, and committed, after seeing RRRLL and RRRRLL up to 10^9 steps (by
class, not by the finer grouping) and RRRLL on wraparound boards up to 3*10^9, and before any other
rule here had been run. The letter-balance column was added after that commit and before the runs;
letter_gap and the check of the board prediction were added after the first full run.

Each of the six columns splits the reads differently:
  all reads                         no split
  situations                        by heading and the classes of the eight neighbours; colours within a class
  situations, by class and letter   the same situations; colours within a class that turn the same way
  situations, letter balance        the same situations; left-turning against right-turning colours of a class
  cells                             by cell (within RADIUS of the start) and heading; colours within a class
  home, jointly                     the four cells around home together, by heading and their four classes"""
import concurrent.futures
import json
import pathlib
import sys
from collections import Counter, defaultdict

import reads
import slow

QUICK = "--quick" in sys.argv
SCALE = 100 if QUICK else 1
CHECKPOINTS = [10 ** 8 // SCALE, 10 ** 9 // SCALE, 10 ** 10 // SCALE]
OPEN = ["RRRLL", "RRRRRLL", "RRRRRLLLL", "RRRRRRLRL",            # one parity
        "RRRRRLRL", "RRRRLRLR", "RRRLLRLL",                      # two parities, independent
        "RRRRLL", "RRRRRRLL", "RRLLRRLLLL"]                      # two parities, all runs even
YARDSTICK = ["RRRLL", "RRRRLL"]                                  # colours redrawn within their class before each read
BOARDS = {"RRRLL": ([4, 6, 8, 10, 12, 16], 10 ** 10 // SCALE), "RRRRRLL": ([4, 6, 8, 10], 3 * 10 ** 9 // SCALE)}
SIDE, RADIUS, LEAST = 2048, 6, 1000

FOLLOWS, FAILS = "follows", "fails"
PREDICTIONS = {
    # by class, in situations: follows = chi2/dof below 2 at the last checkpoint and the joint chi2/dof
    # there less than twice its value at the first; fails = chi2/dof at the last checkpoint more than 20
    # times its value at the first.
    "by class": {"RRRRRLL": FOLLOWS, "RRRRRLLLL": FOLLOWS, "RRRRRRLRL": FOLLOWS,
                 "RRRRLRLR": FOLLOWS, "RRRLLRLL": FOLLOWS, "RRRRRLRL": FAILS,
                 "RRRRRRLL": FAILS, "RRLLRRLLLL": FAILS},
    # by class and letter, in situations: chi2/dof below 2 at the last checkpoint
    "by class and letter": {"RRRRLL": FOLLOWS, "RRRRRRLL": FOLLOWS, "RRLLRRLLLL": FOLLOWS},
    # wraparound boards: |ant - count| / count falls at least fivefold for each two cells, from side 4 to 8
    "boards": {"RRRRRLL": "falls at least fivefold per two cells from side 4 to side 8"},
}


def ratio(test):
    return round(test["chi2"] / test["dof"], 4) if test["dof"] else None


def summarise(result, rule):
    classes, fine = reads.classes_string(rule), reads.refined_groups(rule)
    everything, situations, cells = Counter(), defaultdict(Counter), defaultdict(Counter)
    for (key, d, c), k in result["f2"].items():
        everything[c] += k
        situations[(key, d)][c] += k
    for (dx, dy, d, c), k in result["f1"].items():
        cells[(dx, dy, d)][c] += k
    tests = {"all reads": reads.pooled([everything], classes, LEAST),
             "situations": reads.pooled(situations.values(), classes, LEAST),
             "situations, by class and letter": reads.pooled(situations.values(), fine, LEAST),
             "situations, letter balance": reads.balance(situations.values(), rule, LEAST),
             "cells": reads.pooled(cells.values(), classes, LEAST) if cells else None,
             "home, jointly": reads.joint_pooled(result["f3"], classes, LEAST) if result["f3"] else None}
    largest = None
    for (key, d), by_colour in situations.items():
        for row in reads.spread(by_colour, classes):
            if row["reads"] >= 10 ** 6 // SCALE and (largest is None or row["worst"] > largest["worst"]):
                largest = dict(neighbours=format(key, "016b"), heading=d, colours=row["colours"], reads=row["reads"],
                               worst=round(row["worst"], 6),
                               shares=[round(by_colour.get(c, 0) / row["reads"], 6) for c in row["colours"]])
    gap = reads.letter_gap(situations.values(), rule, LEAST)
    return dict(steps=result["steps"], period=result["period"], home_share=round(result["home"] / result["steps"], 7),
                letter_gap=None if gap is None else round(gap, 7),
                tests={name: None if t is None else dict(chi2=round(t["chi2"], 3), dof=t["dof"], reads=t["reads"],
                                                         per_dof=ratio(t)) for name, t in tests.items()},
                largest=largest)


def open_grid(rule, seed=0):
    points = CHECKPOINTS[:2] if seed else CHECKPOINTS
    return [summarise(r, rule) for r in reads.run(rule, points, side=SIDE, radius=RADIUS, seed=seed)]


def board(rule, side, steps):
    row = summarise(reads.run(rule, [steps], side=side, wrap=True)[-1], rule)
    row["side"] = side
    row["count"] = round(reads.wraparound_home_share(side, 1 / float(slow.gate_ratio(rule))), 9)
    row["gap"] = round(row["home_share"] / row["count"] - 1, 7)
    return row


def verdicts(rows):
    per = lambda t: None if t is None else t["per_dof"]
    out = {}
    for rule, points in rows.items():
        first, last = points[0]["tests"], points[-1]["tests"]
        s0, s1 = per(first["situations"]), per(last["situations"])
        j0, j1 = per(first["home, jointly"]), per(last["home, jointly"])
        f1 = per(last["situations, by class and letter"])
        if s0 is None or s1 is None:
            by_class = "unclear"
        elif s1 > 20 * s0:
            by_class = FAILS
        elif s1 < 2 and (j0 is None or j1 is None or j1 < 2 * j0):
            by_class = FOLLOWS
        else:
            by_class = "unclear"
        out[rule] = {"by class": by_class,
                     "by class and letter": "unclear" if f1 is None else FOLLOWS if f1 < 2 else "does not follow"}
    return out


def board_verdicts(boards):
    """For the rules in PREDICTIONS["boards"]: by how much |ant / count - 1| falls from side 4 to 6 and from 6 to 8."""
    out = {}
    for rule in PREDICTIONS["boards"]:
        gap = {r["side"]: abs(r["gap"]) for r in boards[rule]}
        falls = [round(gap[4] / gap[6], 1), round(gap[6] / gap[8], 1)]
        out[rule] = dict(falls=falls, at_least_fivefold=all(f >= 5 for f in falls))
    return out


def main():
    jobs = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for rule in OPEN:
            jobs[("open", rule)] = pool.submit(open_grid, rule)
        for rule in YARDSTICK:
            jobs[("yardstick", rule)] = pool.submit(open_grid, rule, 1)
        for rule, (sides, steps) in BOARDS.items():
            for side in sides:
                jobs[("board", rule, side)] = pool.submit(board, rule, side, steps)
    done = {k: f.result() for k, f in jobs.items()}

    info = {rule: dict(parities=slow.parity_kind(rule), s=str(slow.gate_ratio(rule)), classes=reads.classes_string(rule))
            for rule in OPEN}
    ants = {rule: done[("open", rule)] for rule in OPEN}
    out = dict(checkpoints=CHECKPOINTS, side=SIDE, radius=RADIUS, least_reads=LEAST, rules=info, ants=ants,
               yardstick={rule: done[("yardstick", rule)] for rule in YARDSTICK},
               boards={rule: [done[("board", rule, side)] for side in sides] for rule, (sides, _) in BOARDS.items()},
               predictions=PREDICTIONS, verdicts=verdicts(ants))
    out["board_verdicts"] = board_verdicts(out["boards"])
    if not QUICK:
        path = pathlib.Path(__file__).parent / "data" / "reads.json"
        path.write_text(json.dumps(out, indent=1) + "\n")

    names = ["all reads", "situations", "situations, by class and letter", "situations, letter balance", "cells", "home, jointly"]
    show = lambda t: "-" if t is None or t["per_dof"] is None else f"{t['per_dof']:.3g}"
    print("chi-square per degree of freedom at", ", ".join(f"{c:.0e}" for c in CHECKPOINTS), "steps")
    for label, table in (("the ant", ants), ("the yardstick", out["yardstick"])):
        print(f"\n{label}\n| rule | parities | s | home share | " + " | ".join(names) + " |\n|" + "---|" * (4 + len(names)))
        for rule, points in table.items():
            cols = [" / ".join(show(p["tests"][name]) for p in points) for name in names]
            print(f"| `{rule}` | {info[rule]['parities']} | {info[rule]['s']} | {points[-1]['home_share']:.6f} | " + " | ".join(cols) + " |")
    print("\nmean distance of the left-turning share from its expected value, at each checkpoint")
    for rule, points in ants.items():
        print(f"| `{rule}` | " + " | ".join("-" if p["letter_gap"] is None else f"{p['letter_gap']:.2e}" for p in points) + " |")
    print("\nlargest difference in one situation with at least", 10 ** 6 // SCALE, "reads, at the last checkpoint")
    for rule, points in ants.items():
        big = points[-1]["largest"]
        if big:
            print(f"| `{rule}` | colours {big['colours']} | reads {big['reads']:.2e} | shares {big['shares']} | neighbours {big['neighbours']} heading {big['heading']} |")
    print("\nwraparound boards\n| rule | side | steps | period | ant at home | count | ant / count - 1 | situations |\n|---|---|---|---|---|---|---|---|")
    for rule, rows in out["boards"].items():
        for r in rows:
            print(f"| `{rule}` | {r['side']} | {r['steps']:.3g} | {r['period'] or ''} | {r['home_share']:.6f} | {r['count']:.6f} | {r['gap']:+.2e} | {show(r['tests']['situations'])} |")
    print("\npredictions against verdicts")
    for kind in ("by class", "by class and letter"):
        for rule, said in PREDICTIONS[kind].items():
            got = out["verdicts"][rule][kind]
            print(f"  {kind:22s} {rule:12s} predicted {said:8s} found {got:16s} {'ok' if said == got else 'MISS'}")
    for rule, v in out["board_verdicts"].items():
        print(f"  boards                 {rule:12s} predicted at least fivefold per two cells; found {v['falls']} {'ok' if v['at_least_fivefold'] else 'MISS'}")


if __name__ == "__main__":
    main()
