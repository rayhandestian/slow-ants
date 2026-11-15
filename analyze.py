"""Headline numbers from the uniform census (tiers A+B, plus the one big-grid confirmation X)."""
import collections
import json
import math
from math import gcd

from look import cyc_even, hcn, key, load

R = {r["rule"]: r for r in load("A")}
R.update({r["rule"]: r for r in load("B")})
R.update({r["rule"]: r for r in load("X")})
assert len(R) == 4015
hw = [r for r in R.values() if r["highway"]]
nh = [r for r in R.values() if not r["highway"]]
print(f"ants {len(R)}  highways {len(hw)} ({100 * len(hw) / len(R):.1f}%)  others {len(nh)}")
assert all(r["steps"] == 200_000_000 or r["escaped"] for r in nh), "every non-highway ant ran the full budget"
print("non-highway ants that hit the grid edge:", [r["rule"] for r in nh if r["escaped"]])

print("\nby number of colours: n, ants, highways")
by = collections.defaultdict(lambda: [0, 0])
for r in R.values():
    by[r["n"]][0] += 1
    by[r["n"]][1] += r["highway"]
for n in sorted(by):
    print(f"  {n:2d} {by[n][0]:5d} {by[n][1]:4d}  {100 * by[n][1] / by[n][0]:.0f}%")

print("\nhighways by decade of onset (10^k <= onset < 10^(k+1)):")
dec = collections.Counter(int(math.log10(max(r["onset"], 1))) for r in hw)
cum = 0
for k in sorted(dec):
    cum += dec[k]
    print(f"  10^{k}: {dec[k]:4d}   cumulative {cum}")

fam = collections.defaultdict(list)
for r in hw:
    fam[key(r)].append(r)
print("\nhighway rules grouped by the letters they ever read:", len(fam), "groups; largest:",
      [(k, len(v), v[0]["period"]) for k, v in sorted(fam.items(), key=lambda kv: -len(kv[1]))[:4]])

per = collections.Counter(r["period"] for r in hw)
print("distinct periods:", len(per), " most common:", per.most_common(5), " shortest:", min(per), " longest:", max(per))
print("odd periods:", sorted(p for p in per if p % 2))
print("longest five:", sorted(((r["period"], r["rule"], (r["dx"], r["dy"]), r["onset"]) for r in hw), reverse=True)[:5])
print("latest five onsets:", sorted(((r["onset"], r["rule"], r["period"]) for r in hw), reverse=True)[:5])

nd = sorted([r for r in hw if abs(r["dx"]) != abs(r["dy"])], key=lambda r: (r["n"], r["rule"]))
print("\nnon-diagonal highways:", len(nd), " by colours:", collections.Counter(r["n"] for r in nd))
slopes = collections.Counter()
for r in nd:
    a, b = sorted((abs(r["dx"]), abs(r["dy"])))
    g = gcd(a, b)
    slopes[(a // g, b // g)] += 1
print("  reduced directions:", sorted(slopes.items()))
print("  shortest rule:", [(r["rule"], r["period"], (r["dx"], r["dy"]), r["onset"]) for r in nd if r["n"] == nd[0]["n"]])
print("  highways with fewer than", nd[0]["n"], "colours:", sum(r["n"] < nd[0]["n"] for r in hw), "all diagonal")

speed = sorted(hw, key=lambda r: max(abs(r["dx"]), abs(r["dy"])) / r["period"])
f = lambda r: (r["rule"], r["period"], (r["dx"], r["dy"]), round(r["period"] / max(abs(r["dx"]), abs(r["dy"])), 1))
print("\nslowest roads (steps per cell):", [f(r) for r in speed[:3]], " fastest:", [f(r) for r in speed[-3:]])

print("\nR^k L family: k, period, onset")
for k in range(1, 12):
    r = R["R" * k + "L"]
    print(f"  {k:2d} {r['period']:4d} {r['onset']:6d}  drift {(r['dx'], r['dy'])}  formula 16k+4={16 * k + 4}, 24k+7={24 * k + 7}")

sym = [r for r in R.values() if cyc_even(r["rule"])]
print("\neven-run (provably symmetric) ants:", len(sym), " highways among them:", sum(r["highway"] for r in sym))
rad = lambda r: max(abs(v) for v in r["bbox"])      # exact: farthest cell ever visited (rmax is only sampled)
slow = [r for r in nh if rad(r) <= 128]
tidy = [r for r in nh if hcn(r) < 0.05]
assert not {r["rule"] for r in slow} & {r["rule"] for r in tidy}
print("never more than 128 cells from home:", len(slow), " of which even-run:", sum(cyc_even(r["rule"]) for r in slow))
m = min(rad(r) for r in nh)
print("  never more than 16:", sum(rad(r) <= 16 for r in nh), " smallest radius:", m,
      [(r["rule"], r["bbox"]) for r in nh if rad(r) == m])
print("tidy pavers (conditional entropy < 5% of maximum):", len(tidy))
print("the rest:", len(nh) - len(slow) - len(tidy))
C = load("C")
newhw = sorted((r["onset"], r["rule"], r["period"]) for r in C if r["highway"])
unresolved = [r for r in C if R[r["rule"]]["rule"] not in {x["rule"] for x in slow} and hcn(R[r["rule"]]) >= 0.05]
print(f"\ntier C (2e9 steps, up to 8 colours): {len(C)} ants with no highway at 2e8, of which {len(unresolved)} were neither slow nor pavers;")
print(f"  {len(newhw)} built highways before 2e9 steps:", newhw)
print("  RLR at 2e9 steps:", [("highway" if r["highway"] else "no highway", r["steps"]) for r in C if r["rule"] == "RLR"])
