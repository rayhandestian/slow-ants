"""Which colourings of the four cells around home does an ant ever show? Writes data/reads_home.json.

    python3 reads_home.py            # about two minutes

Under the count, every colouring of the four cells with the same classes is equally likely whenever the
ant circles home. For each rule of at most 8 letters in reads_check.py this counts, over 10^9 steps, the
colourings seen against the colourings that the class patterns seen allow. This script was written after
the first full run of reads_check.py, to follow up what that run showed for the rules with all runs even."""
import concurrent.futures
import json
import pathlib
from collections import Counter

import reads
import slow
from reads_check import OPEN

STEPS = 10 ** 9


def one(rule):
    early, result = reads.run(rule, [STEPS // 10, STEPS], side=2048, radius=0)
    classes = reads.classes_string(rule)
    row = dict(parities=slow.parity_kind(rule), steps=STEPS, **reads.home_colourings(result["f3"], classes))
    row["after_a_tenth_of_the_steps"] = {k: v for k, v in reads.home_colourings(early["f3"], classes).items() if k in ("seen", "allowed")}
    # the least-read colouring among those allowed, as a fraction of an equal share of its class pattern
    by_pattern, least = {}, 1.0
    for (d, *colours), k in result["f3"].items():
        by_pattern.setdefault((d,) + tuple(classes[c] for c in colours), Counter())[tuple(colours)] += k
    size = Counter(classes)
    for (d, *qs), counts in by_pattern.items():
        ways = 1
        for q in qs:
            ways *= size[q]
        if sum(counts.values()) >= 1000 * ways:
            lowest = min(counts.values()) if len(counts) == ways else 0
            least = min(least, lowest * ways / sum(counts.values()))
    row["least_share_of_equal"] = round(least, 4)
    # heading 0, all four cells at right-turning colours of the class of colour 0: which colourings occur
    right = [c for c in range(len(rule)) if rule[c] == "R" and classes[c] == classes[0]]
    row["all_four_right_turning"] = dict(
        colours=right, possible=len(right) ** 4,
        seen=sorted([list(cs), k] for (d, *cs), k in result["f3"].items() if d == 0 and all(c in right for c in cs)))
    # the situation (at least 10^5 reads of one class) in which the left-turning share is furthest from the count's
    situations, best = {}, None
    for (key, d, c), k in result["f2"].items():
        situations.setdefault((key, d), Counter())[c] += k
    for (key, d), by_colour in sorted(situations.items()):
        for q in sorted(set(classes)):
            colours = [c for c in range(len(rule)) if classes[c] == q]
            left = [c for c in colours if rule[c] == "L"]
            total = sum(by_colour[c] for c in colours)
            if not left or len(left) == len(colours) or total < 10 ** 5:
                continue
            off = abs(sum(by_colour[c] for c in left) / total - len(left) / len(colours))
            if best is None or (off, total) > (best[0], best[1]):
                best = (off, total, key, d, colours, [by_colour[c] for c in colours])
    row["most_one_sided"] = None if best is None else dict(
        neighbours=format(best[2], "016b"), heading=best[3], colours=best[4], reads_by_colour=best[5])
    return row


def main():
    rules = [r for r in OPEN if len(r) <= 8]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        rows = dict(zip(rules, pool.map(one, rules)))
    (pathlib.Path(__file__).parent / "data" / "reads_home.json").write_text(json.dumps(rows, indent=1) + "\n")
    print("| rule | parities | reads at home | class patterns seen | colourings seen (after 10^8 steps) | colourings those patterns allow (after 10^8) | least-read allowed colouring, as a share of equal |\n|---|---|---|---|---|---|---|")
    for rule, r in rows.items():
        e = r["after_a_tenth_of_the_steps"]
        print(f"| `{rule}` | {r['parities']} | {r['reads']:.2e} | {r['patterns']} | {r['seen']} ({e['seen']}) | {r['allowed']} ({e['allowed']}) | {r['least_share_of_equal']} |")
    print("\nthe situation in which the left-turning share is furthest from the count's (at least 10^5 reads of the class)")
    for rule, r in rows.items():
        m = r["most_one_sided"]
        print(f"| `{rule}` | neighbours {m['neighbours']} heading {m['heading']} | colours {m['colours']} | reads {m['reads_by_colour']} |")
    for rule in ("RRRLL", "RRRRLL"):
        ex = rows[rule]["all_four_right_turning"]
        print(f"\n{rule}, heading 0, all four cells at colours {ex['colours']}: {len(ex['seen'])} of {ex['possible']} colourings seen")
        for cs, k in ex["seen"][:8]:
            print("   ", cs, k)


if __name__ == "__main__":
    main()
