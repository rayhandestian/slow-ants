"""A rule with every letter repeated: Liam Welsh's lap-repetition theorem, checked against this repository's
ants. Writes data/dilation.json.

    python3 dilation_check.py            # about 3 minutes

The theorem (lcww1/turmite-lean, studies/even-dilation, proved in Lean there; docs/mirror.md here): if every
run of a rule u, read round it cyclically, has even length, then from the empty grid the ant of the rule with
each letter of u repeated k times does every lap of u's ant k times in succession, through the same cells
with the same headings. A lap runs from one step that begins in the starting cell with heading up to the next.

Four checks, none of them a proof:
  laps        the slow reference ant of mirror.laps, lap by lap
  matched     the C program `mirror` at a return time T of the shorter rule and at k T for the longer one:
              steps at home, returns, distinct cells read, and the table of visits near the start, which
              should be exactly k times, k times, equal, and k times
  critical    RRLL at 5 x 10^9 steps against RRRRLLLL at 10^10, the last row of mirror_critical.py
  colourings  the second note there (studies/corner-counts) counts the colourings of the four cells around
              home that these ants ever show, and gives the step at which the last one first appears. Here:
              how many the C program has seen one step before that, at it, and after 10^8 steps."""
import concurrent.futures
import json
import pathlib

import mirror

PAIRS = [("RRRRLL", 2), ("RRLLLL", 2), ("RRLL", 2), ("RRLL", 3), ("RLLR", 2)]
REFERENCE_STEPS = 300000
LONG = ("RRRRLL", 2, 49999992)          # a return time of RRRRLL used in the note that states the theorem
# longer rule: (colourings proved or, for the last, bounded there; step, counted from 0, of the last new one)
COLOURINGS = {"RRRRRRRRLLLL": (296, 29676), "RRRRLLLL": (130, 28986), "RRRRRRLLLLLL": (201, 43498), "RRRRLLLLLLLL": (284, 5384378)}


def laps_check(rule, k):
    base = mirror.laps(rule, REFERENCE_STEPS)
    longer = mirror.laps(mirror.dilate(rule, k), REFERENCE_STEPS * k)
    repeated = len(longer) >= k * len(base) and all(longer[k * i + m] == lap for i, lap in enumerate(base) for m in range(k))
    return len(base), sum(len(lap) for lap in base), repeated


def matched(rule, k, t):
    a = mirror.run(rule, [t], side=2048, radius=6)[0]
    b = mirror.run(mirror.dilate(rule, k), [k * t], side=2048, radius=6)[0]
    return dict(steps=[t, k * t], home=[a["home"], b["home"]], returns=[a["returns"], b["returns"]], cells=[a["cells"], b["cells"]],
                asymmetric=[a["asymmetric"], b["asymmetric"]],
                exact=bool(b["home"] == k * a["home"] and b["returns"] == k * a["returns"] and b["cells"] == a["cells"]
                           and b["f1"] == {key: k * v for key, v in a["f1"].items()}))


def one(pair):
    rule, k = pair
    count, last_return, repeated = laps_check(rule, k)
    return dict(shorter=rule, times=k, laps_compared=count, every_lap_repeated=repeated, matched=matched(rule, k, last_return))


def critical(rule, steps):
    r = mirror.run(rule, [steps], side=8192, radius=0)[0]
    return dict(steps=steps, returns=r["returns"], cells=r["cells"], asymmetric=r["asymmetric"], edge=r["edge"])


def colourings(rule):
    stated, last = COLOURINGS[rule]
    before, at, late = mirror.run(rule, [last, last + 1, 10 ** 8], side=2048, radius=0)
    return dict(stated=stated, last_new_step=last, seen_before_it=len(before["f3"]), seen_with_it=len(at["f3"]),
                seen_after_1e8=len(late["f3"]), counted_from_the_symmetry=sum(mirror.home_colourings_count(rule.count("R"), rule.count("L"))))


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        slow = [pool.submit(critical, "RRLL", 5 * 10 ** 9), pool.submit(critical, "RRRRLLLL", 10 ** 10)]
        pairs = list(pool.map(one, PAIRS))
        long_pair = pool.submit(matched, *LONG).result()
        seen = dict(zip(COLOURINGS, pool.map(colourings, COLOURINGS)))
        out = dict(reference_steps=REFERENCE_STEPS, pairs={mirror.dilate(r, k): p for (r, k), p in zip(PAIRS, pairs)},
                   long_pair=dict(shorter=LONG[0], times=LONG[1], **long_pair),
                   critical=dict(RRLL=slow[0].result(), RRRRLLLL=slow[1].result()), colourings=seen)
    (pathlib.Path(__file__).parent / "data" / "dilation.json").write_text(json.dumps(out, indent=1) + "\n")
    print("| longer rule | shorter rule, times | laps compared | every lap repeated | steps | at home | returns | distinct cells | all exact |\n|---|---|---|---|---|---|---|---|---|")
    rows = list(out["pairs"].items()) + [(mirror.dilate(*LONG[:2]), out["long_pair"])]
    for longer, p in rows:
        m = p.get("matched", p)
        f = lambda v: f"{v[0]:,} and {v[1]:,}"
        print(f"| `{longer}` | `{p['shorter']}`, {p['times']} | {p.get('laps_compared', '')} | {p.get('every_lap_repeated', '')} | {f(m['steps'])} | {f(m['home'])} | {f(m['returns'])} | {f(m['cells'])} | {m['exact']} |")
    print("\n| rule | colourings around home, stated | step of the last new one, stated | seen before that step | with it | after 10^8 steps | counted from the symmetry |\n|---|---|---|---|---|---|---|")
    for rule, v in out["colourings"].items():
        print(f"| `{rule}` | {v['stated']} | {v['last_new_step']:,} | {v['seen_before_it']} | {v['seen_with_it']} | {v['seen_after_1e8']} | {v['counted_from_the_symmetry']} |")
    c = out["critical"]
    print(f"\nRRLL after {c['RRLL']['steps']:,} steps: {c['RRLL']['returns']:,} returns, {c['RRLL']['cells']:,} distinct cells")
    print(f"RRRRLLLL after {c['RRRRLLLL']['steps']:,} steps: {c['RRRRLLLL']['returns']:,} returns, {c['RRRRLLLL']['cells']:,} distinct cells")


if __name__ == "__main__":
    main()
