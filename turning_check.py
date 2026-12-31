"""The laws of docs/attempt.md on long runs: laps turn by four right angles, come in pairs, never show the
three-cell pattern; and, for rules in which every beginning has more R's than L's, the ant stays near home.
Writes data/turning.json.

    python3 turning_check.py           # about ten minutes on two cores

Five rules in which every beginning of the pair letters has more R's (10^10 steps each) and five other
rules in pairs (10^9 steps each; two of them have as many L's as R's).

L1 to L3 are theorems in docs/attempt.md, so a failure would mean an error in a proof or in the program.
L4 is only an expectation. PREDICTIONS below were written and committed before this script was run."""
import concurrent.futures
import json
import pathlib
from fractions import Fraction

import turning

PREDICTIONS = {
    "L1": "in all ten runs every lap crosses the mirror line downward exactly once, turns +4 or -4 by the side it comes down on, and comes down through the same side as its partner; the three-cell pattern occurs at no return",
    "L2": "for the five rules in which every beginning has more R's: at every checkpoint the reads beyond distance r are at most theta times the reads beyond distance r - 1, for every r, with theta = 8 / (8 + delta); and at every return 4 * (laps down on the right - laps down on the left) >= delta * steps",
    "L3": "for all ten rules at every checkpoint: |4 * (right - left) - (2 * share of R's - 1) * steps| <= (most a cell can be off) * (cells read)",
    "L4": "after 10^10 steps none of the five has read a cell farther than 40 from home (the proof allows several hundred)",
}
BALLOT = ["RRRRLL", "RRRRRRLL", "RRRRLLRRLL", "RRRRRRLLRRLL", "RRRRRRLLLL"]
OTHERS = ["RRLLRRLLLL", "RRLLRR", "RRLLLL", "RRLL", "RRRRLLLL"]
CHECKPOINTS = {True: [10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9, 10 ** 10], False: [10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9]}
SIDE = 4096


def one(rule):
    d = turning.delta(rule)
    return turning.run(rule, CHECKPOINTS[rule in BALLOT], side=SIDE, bound=d)


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {rule: pool.submit(one, rule) for rule in BALLOT + OTHERS}
    out = dict(predictions=PREDICTIONS, side=SIDE, rules={})
    for rule in BALLOT + OTHERS:
        d = turning.delta(rule)
        out["rules"][rule] = dict(delta=None if d is None else str(d), drift=str(turning.drift(rule)),
                                  most_off=str(turning.most_off(rule)), rows=jobs[rule].result())
    r = out["rules"]
    laws = ("bad_crossings", "bad_turning", "bad_pairs", "pattern")

    def shrink(rule):
        theta = Fraction(8) / (8 + turning.delta(rule))
        for row in r[rule]["rows"]:
            a = turning.beyond(row["reads_by_distance"])
            if 2 * a[0] != row["steps"] or any(far > theta * near for near, far in zip(a, a[1:])):
                return False
        return True

    def drift_ok(rule):
        return all(abs(4 * (row["right"] - row["left"]) - turning.drift(rule) * row["steps"]) <= turning.most_off(rule) * row["cells"]
                   for row in r[rule]["rows"])

    complete = all(len(r[rule]["rows"]) == len(CHECKPOINTS[rule in BALLOT]) and not r[rule]["rows"][-1]["edge"] for rule in r)
    out["complete"] = complete
    out["verdicts"] = {
        "L1": complete and all(row[law] == 0 for rule in r for row in r[rule]["rows"] for law in laws),
        "L2": complete and all(shrink(rule) and r[rule]["rows"][-1]["bad_delta"] == 0 for rule in BALLOT),
        "L3": complete and all(drift_ok(rule) for rule in r),
        "L4": complete and all(r[rule]["rows"][-1]["radius"] <= 40 for rule in BALLOT),
    }
    (pathlib.Path(__file__).parent / "data" / "turning.json").write_text(json.dumps(out, indent=1) + "\n")
    print("| rule | steps | laps | down on the right | on the left | (right - left) / steps | (2 * share of R's - 1) / 4 | cells read | farthest | reads beyond each ring, as a share of the one before (rings 0 to 5) | theta |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for rule, v in r.items():
        row = v["rows"][-1]
        a = turning.beyond(row["reads_by_distance"])
        shares = ", ".join(f"{far / near:.3f}" for near, far in list(zip(a, a[1:]))[:6])
        d = turning.delta(rule)
        print(f"| `{rule}` | {row['steps']:,} | {row['laps']:,} | {row['right']:,} | {row['left']:,} | {(row['right'] - row['left']) / row['steps']:.9f} | "
              f"{float(turning.drift(rule)) / 4:.9f} | {row['cells']:,} | {row['radius']} | {shares} | {'' if d is None else f'{8 / (8 + float(d)):.4f}'} |")
    print()
    if not complete:
        print("NOT COMPLETE: a run stopped at the edge of the board or lacks a checkpoint")
    for name, text in PREDICTIONS.items():
        print(f"{'HELD  ' if out['verdicts'][name] else 'FAILED'} {name}: {text}")


if __name__ == "__main__":
    main()
