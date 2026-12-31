"""The ant in closed boxes: does the blank board's cycle spend its time as the count says? Writes
data/closed.json.

    python3 closed_check.py           # a few minutes

In a closed box (closed.py) the loop map permutes finitely many states, so the ant from the blank board
runs round one cycle for ever and its shares of time are exact fractions. The count is the same average
over every allowed state. This script lists, for some rules and boxes, the cycles and how the blank
board's cycle compares with the count; and, for the rules R..RLL with a pairs of R's, how the difference
shrinks as a grows.

Nothing here was predicted: I found these by exploring on 1 January 2027 and wrote the script afterwards
to make them reproducible."""
import json
import pathlib
from collections import Counter
from fractions import Fraction

import closed

STRIPS = [("RRLL", w) for w in (2, 4, 6, 8)] + [("RRRRLL", w) for w in (2, 4, 6, 8)] + [("RRRRRRLL", w) for w in (2, 4, 6)] + \
         [(rule, w) for rule in ("RRLLRR", "RRLLLL", "RRRRLLLL") for w in (2, 4, 6)] + [("RRLLRRLLLL", w) for w in (2, 4)]
BOXES = [("RRLL", (0, 1, -1)), ("RRLL", (-1, 2, -1)), ("RRLL", (0, 1, -2)), ("RRLL", (-2, 3, -1)), ("RRLL", (-1, 2, -2)),
         ("RRRRLL", (0, 1, -1)), ("RRRRLL", (-1, 2, -1)), ("RRRRLL", (0, 1, -2)),
         ("RRRRRRLL", (0, 1, -1)), ("RRRRRRLL", (-1, 2, -1)), ("RRLLLL", (0, 1, -1)), ("RRLLLL", (-1, 2, -1)),
         ("RRLLRR", (0, 1, -1)), ("RRLLRR", (-1, 2, -1))]
DILUTE = [((0, 1, -1), range(1, 11)), ((-1, 2, -1), range(1, 11)), ((-2, 3, -1), range(1, 4)), ((-1, 2, -2), range(1, 4))]
MAXLOOPS = 4 * 10 ** 9


def home(c):
    return Fraction(c["loops"] + c["home_right"] + c["home_down"] + c["home_left"], c["steps"])


def describe(rule, box):
    out = closed.census(rule, box)
    cycles = out["cycles"]
    assert out["bad"] == 0
    blank = next(c for c in cycles if c["blank"])
    kind = lambda c: tuple(c[k] for k in closed.STATS)
    kinds = Counter(kind(c) for c in cycles)
    reach = [c for c in cycles if c["agreeing"]]
    total = {k: sum(c[k] for c in cycles) for k in closed.STATS}
    total_reach = {k: sum(c[k] for c in reach) for k in closed.STATS}
    return dict(rule=rule, box=list(box), colourings=out["colourings"], allowed=out["allowed"], cycles=len(cycles), kinds=len(kinds),
                reachable=total_reach["loops"], reachable_cycles=len(reach), reachable_kinds=len({kind(c) for c in reach}),
                blank_loops=blank["loops"], blank_steps=blank["steps"], cycles_like_blank=kinds[kind(blank)],
                share_of_states_in_cycles_like_blank=float(Fraction(kinds[kind(blank)] * blank["loops"], out["allowed"])),
                home_count=str(home(total)), home_reachable=str(home(total_reach)), home_blank=str(home(blank)),
                returns_count=str(Fraction(total["loops"], total["steps"])), returns_blank=str(Fraction(blank["loops"], blank["steps"])),
                home_difference=float(home(blank) - home(total)),
                returns_difference=float(Fraction(blank["loops"], blank["steps"]) - Fraction(total["loops"], total["steps"])),
                largest_kinds=[dict(zip(closed.STATS, k), cycles=v) for k, v in sorted(kinds.items(), key=lambda kv: -kv[0][0] * kv[1])[:6]])


def main():
    out = dict(strips=[], boxes=[], dilute=[])
    for rule, width in STRIPS:
        out["strips"].append(describe(rule, (1 - width // 2, width // 2, 0)))
    for rule, box in BOXES:
        out["boxes"].append(describe(rule, box))
    for box, pairs in DILUTE:
        tallies = closed.tally(box)
        for a in pairs:
            rule = "R" * (2 * a) + "LL"
            orbit = closed.orbit(rule, box, MAXLOOPS)
            assert orbit["closed"] and orbit["asymmetric"] == 0
            count, reach = closed.count(tallies, a, 1), closed.count(tallies, a, 1, "reach")
            assert reach["home_share"] == count["home_share"] and reach["returns_share"] == count["returns_share"]
            out["dilute"].append(dict(rule=rule, a=a, box=list(box), allowed=int(count["states"]), blank_loops=orbit["loops"], blank_steps=orbit["steps"],
                                      home_blank=str(home(orbit)), home_count=str(count["home_share"]),
                                      home_difference=float(home(orbit) - count["home_share"]),
                                      returns_difference=float(Fraction(orbit["loops"], orbit["steps"]) - count["returns_share"])))
    pattern = closed.census("RRRRLL", (-1, 4, 0))
    out["pattern"] = dict(rule="RRRRLL", box=[-1, 4, 0], allowed=pattern["allowed"], with_pattern=sum(c["pattern"] for c in pattern["cycles"]),
                          reachable=sum(c["loops"] for c in pattern["cycles"] if c["agreeing"]),
                          reachable_with_pattern=sum(c["pattern"] for c in pattern["cycles"] if c["agreeing"]))
    (pathlib.Path(__file__).parent / "data" / "closed.json").write_text(json.dumps(out, indent=1) + "\n")

    print("Strips of one row\n\n| rule | columns | allowed states | cycles | kinds of cycle | loops in each | blank cycle's home share minus the count's | returns |\n|---|---|---|---|---|---|---|---|")
    for s in out["strips"]:
        print(f"| `{s['rule']}` | {s['box'][0]} to {s['box'][1]} | {s['allowed']:,} | {s['cycles']} | {s['kinds']} | {s['blank_loops']:,} | {s['home_difference']:.0e} | {s['returns_difference']:.0e} |")
    print("\nBoxes of two and three rows\n\n| rule | columns, rows | allowed states | reachable from blank's half | cycles | kinds | blank's cycle, loops | cycles like it | their share of the states | home share: count | blank's cycle | difference | returns per step: difference |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in out["boxes"]:
        print(f"| `{s['rule']}` | {s['box'][0]} to {s['box'][1]}, {1 - s['box'][2]} | {s['allowed']:,} | {s['reachable']:,} | {s['cycles']} | {s['kinds']} | {s['blank_loops']:,} | {s['cycles_like_blank']} | "
              f"{s['share_of_states_in_cycles_like_blank']:.3f} | {float(Fraction(s['home_count'])):.6f} | {float(Fraction(s['home_blank'])):.6f} | {s['home_difference']:+.6f} | {s['returns_difference']:+.6f} |")
    print("\nRules with a pairs of R's and one pair of L's\n\n| columns, rows | a | allowed states | blank's cycle, loops | home share: count | blank's cycle | difference | times a^2 | times a^4 |\n|---|---|---|---|---|---|---|---|---|")
    for s in out["dilute"]:
        print(f"| {s['box'][0]} to {s['box'][1]}, {1 - s['box'][2]} | {s['a']} | {s['allowed']:,} | {s['blank_loops']:,} | {float(Fraction(s['home_count'])):.7f} | {float(Fraction(s['home_blank'])):.7f} | "
              f"{s['home_difference']:+.2e} | {s['home_difference'] * s['a'] ** 2:+.4f} | {s['home_difference'] * s['a'] ** 4:+.4f} |")
    p = out["pattern"]
    print(f"\nThree-cell pattern, {p['rule']}, columns {p['box'][0]} to {p['box'][1]}: {p['with_pattern']:,} of {p['allowed']:,} allowed states; {p['reachable_with_pattern']} of the {p['reachable']:,} in cycles that blank's half holds")


if __name__ == "__main__":
    main()
