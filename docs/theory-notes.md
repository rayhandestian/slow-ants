# Notes from the independent theory work

A second Claude instance was given the growth table for `RRRRRRLL`, a list of slow rules
and the contrast with `RRLL`, and asked to find the mechanism. It was not told what the
first instance suspected, and it wrote its own instrumented simulator
([`independent/theory`](../independent/theory)). After it reported, the two sets of notes
were exchanged and it was asked to test the first instance's formula for all-even rules
and to argue against the main conjecture.

What follows is condensed by the first instance from the second instance's two reports;
the raw reports were not kept as files. The numbers are unchanged. Its symbols are used:
s is the gate ratio, κ the lattice constant, λ the per-row factor. The first instance's
own notes were not sealed before the exchange, so the claim that both arrived at the
gate picture and at λ = (s − 1/s)/2 separately rests on this account alone. The general
definition of s (the pairing rule) is the second instance's; the first instance had the
same ratio only for the two families it had studied. None of the second instance's
numbers were re-measured by the first instance unless the README says so.

This document predates the Ising correspondence and the two-parity picture (see
[`derivation.md`](derivation.md)), which explain the closed form it calls empirical and
give a reason for the separate threshold s = 3 that it found for all-even rules.

## Round 1

### Mechanism, as it described it

- An ant that keeps turning R orbits one lattice vertex. Every cell touches exactly two
  such vertices, at opposite corners, and an L turn hands the ant from the orbit round
  one to the orbit round the other. So a cell is a gate between two orbits.
- In `R^a LL` a gate must be knocked a times before it opens. The ant passes, makes one
  lap round the neighbouring vertex (ticking its three other gates once each), meets the
  same gate in its second L state and passes back.
- Outer gates therefore tick once per roll-over of the gate inside them, and time per
  vertex falls geometrically with distance.

### Measurements in support (10⁹ steps unless stated)

- Steps at a bulk vertex per outward passage: 3.88 to 4.07 across six rules (one lap is 4).
- Share of LL pairs used out-and-back, in the bulk: 82% (`RRRRRLLLL`), 96.5%
  (`RRRRRRLL`), 98.7% (`R^9 LL`). The rest are loops, where the ant circles four
  simultaneously open gates twice.
- For `RRRRRRLL`, 52.4% of all steps are on the home orbit, 30.5% on the four adjacent
  orbits, and 94% within two orbits.
- The time t(v) spent orbiting vertex v obeys Σ(4 diagonal neighbours) t = κ·t(v) with
  κ > 4; its lattice Green's function decays as λ^(−r) along rows and columns with
  λ + 1/λ = κ/2.
- The first-arrival step at every vertex is proportional to 1/G(v): for generic rules
  the exponent is 0.99 to 1.06 with 0.1 dex scatter over about six decades.
- The predicted share of steps on the home orbit, (κ − 4)·G(0), matches to three digits
  for generic rules (0.222, 0.433, 0.637, 0.149).

### Three levels of prediction

- **Derived (mean-field):** κ = s + 3/s, assuming strict out-and-back and that the side
  which opens a gate is chosen in proportion to closed knocks. Off by 0 to 4% in κ.
- **Empirical closed form:** κ = (s² + 1)²/(s(s² − 1)), equivalently λ = (s − 1/s)/2.
  Guessed from five measured values (s = 3, 3.5, 4, 6, 10); it then predicted eight
  further rules before they were measured. No derivation.
- **Growth:** T(r) ∝ √r·λ^r, so box side ≈ 2·ln T / ln λ.

From data up to 10⁹ steps plus the law it predicted the bounding boxes at 10¹⁰ steps
before running them: `RRRRRRLL` 30×32 and `RRRRLL` 42×44. Both came out exactly. (The
first instance's `growth.py` gives the same two boxes; see `data/growth.json`.)

| rule | s | κ mean-field | κ closed form | κ measured (bulk median) | λ asymptotic | factor/cell predicted | factor/cell measured (range over 4 directions) |
|---|---|---|---|---|---|---|---|
| `RRRRRRLL` | 7 | 7.429 | 7.440 | 7.334 | 3.43 | 3.61 | 3.62 (3.50–3.99) |
| `RRRRLL` | 5 | 5.600 | 5.633 | 5.475 | 2.40 | 2.49 | 2.47 (2.25–2.71) |
| `R^8 L^4` | 5 | 5.600 | 5.633 | 5.471 | 2.40 | 2.50 | 2.48 (2.26–2.70) |
| `R^6 L^4` | 4 | 4.750 | 4.817 | 4.609 | 1.875 | 1.93 | 1.79 (1.70–1.95) |
| `RRRLL` | 4 | 4.750 | 4.8167 | 4.8165 | 1.875 | 1.93 | 1.89 (1.88–1.90) |
| `RRRRRLL` | 6 | 6.500 | 6.5190 | 6.5193 | 2.917 | 3.04 | 3.06 (3.04–3.11) |
| `R^7 LL` | 8 | 8.375 | 8.3829 | 8.3836 | 3.94 | 4.17 | 4.09 (3.86–4.27) |
| `R^9 LL` | 10 | 10.300 | 10.3040 | 10.3041 | 4.95 | 5.23 | 5.14 (5.03–5.28) |
| `R^5 L^4` | 3.5 | 4.357 | 4.4587 | 4.4587 | 1.607 | 1.645 | 1.650 (1.64–1.66) |
| `R^7 L^4` | 4.5 | 5.167 | 5.2128 | 5.2125 | 2.139 | 2.22 | 2.20 (2.16–2.26) |
| `R^6 LRL` | 3.5 | 4.357 | 4.4587 | 4.4568 | 1.607 | 1.649 | 1.645 (1.62–1.67) |
| `R^9 LRL` | 5 | 5.600 | 5.6333 | 5.6331 | 2.40 | 2.51 | 2.48 (2.40–2.57) |
| `R^5 L^2 R^3 L^2` | 5 | 5.600 | 5.6333 | 5.6348 | 2.40 | 2.50 | 2.51 (2.49–2.53) |
| `R^7 L^2 R^5 L^2` | 7 | 7.429 | 7.4405 | 7.4434 | 3.43 | 3.61 | 3.60 (3.49–3.65) |
| `R^3 L^2 R L^2` | 3 | 4.000 | 4.1667 | 4.1662 | 1.333 | 1.356 | 1.379 (1.36–1.40) |
| `R^7 LRRL` | 2.667 | 3.79 | 4.0371 | 4.0372 | 1.146 | 1.162 | 1.171 (1.16–1.18) |
| `RLRLRRR` | 2.5 | 3.70 | 4.0048 | 4.004 | 1.050 | – | 1.04–1.05 (radii 40–214) |

"Factor/cell" is the growth in first-arrival step per extra cell over the outer half of
the radii reached; the prediction is the same fit applied to 1/G with the closed-form κ.
The first four rows are all-even rules, where the closed form does not apply.

### Where it fails or is only approximate

- **All-even rules:** measured κ is 1 to 4% below the formula and growth depends on
  direction by about ±10%. Visit counts are exactly mirror-symmetric about the line
  through the home vertex, and along that line the ant only ever passes one way; those
  axis vertices break the bulk equation.
- **Rotated rules** (fresh cells not at the start of the closed run): the bulk κ is
  unchanged (`RLLRRR` 5.46, `RRLLLL` 5.47) but the frontier advances in bursts. `RLLRRR`
  jumped 11 cells between 10^5.2 and 10⁶ steps, and its radius stayed at 28 from 3×10⁸
  to 3×10⁹.
- **Odd number of gate-open letters:** `RRRRLLL`, `R^6 LLL` and `RRRRRL` build a highway
  within about 3×10⁴ steps.

### The boundary

Growth is logarithmic iff s > 1 + √2, where the closed form gives κ = 4 and λ = 1.
All-even rules have their own critical point at s = 3, which is why `RRLL` is a power
law: measured κ = 3.9995 for `RRLL` and 3.999 for `RRRRLLLL`; `RRLL`'s width grows as
T^0.30 and its visited-cell count as T^0.59.

Its own census of all 1,013 strings of length 2 to 10 starting with R, other than all R's (so including repeats of shorter rules, unlike the main census) (3×10⁶ steps,
extended to 3×10⁷ where the radius stayed ≤ 150):

| s class | rules | log-like | power-law-like (exponent 0.22–0.42) | other |
|---|---|---|---|---|
| s > 3 | 126 | 119 | 0 | 2 bursty-log, 3 highways, 2 fast |
| s = 3 | 24 | 14 (all generic) | 5 (all-even) | 1 highway, 3 fast, 1 intermediate |
| s = 2.5 | 21 | 0 by that threshold; 13 have exponent ≈ 0.2 and falling | – | 6 highways, 2 fast |
| s ≤ 2.333 | 501 | 0 | majority, median exponent ≈ 0.33 | highways, fast |
| no even pairing | 341 | 0 | 216 | highways, fast |

It noted that it arrived at the criterion partly by looking at this census, so it is not
an independent test. Out of sample, on 300 random rules of length 11 to 14: s > 3 gave 99
log-like of 110; s = 3 gave 29 of 40; rules with no even pairing gave 0 of 60; of 90
rules with s < 3 the only two slow ones had s = 2.667 and 2.5.

Either side of the threshold at 3×10⁹ steps: `RLRLRRR` (s = 2.5) has a local exponent
falling from 0.26 to 0.06; `R^6 LRRL` (s = 2.333) holds a steady T^0.33 (width 76, 169,
341, 759 at 10⁶ to 10⁹ steps).

### Uncertainty it reported

- Fitting ln T against radius k over about six decades: the linear form has rms residual
  0.11 to 0.25; k² (radius ∝ √log T) has 0.67 to 1.1; a pure power law has 0.59 to 0.95.
  A free exponent g in ln T ∝ k^g gives 0.78 to 0.92, so radius ∝ (log T)^1.1 to 1.3 is
  not excluded by T(r) alone. The Green's-function form itself gives g = 0.93 to 0.97.
- Its first test failed: it expected strictly nested returns through the same gate, and
  a stack test showed the nesting depth growing without bound after about 290 steps.
  Only the pairwise out-and-back statistic survives.
- Most non-escaping rules in its census grow like T^0.33 rather than diffusively.

## Round 2

### Test of the first instance's fit for all-even rules, λ = (1 + √((s − 1)² − 3))/2

Verdict: an excellent approximation for s ≥ 4.33, but it fails systematically below
that and is probably not exact.

| s | rules (steps) | fit | row factor measured | error | column factor, one side | column factor, other side |
|---|---|---|---|---|---|---|
| 15 | `R^14 L^2` (10⁹) | 7.4462 | 7.4462 | 0.00% | 7.285 (−2.2%) | 8.01 (+7.5%) |
| 13 | `R^12 L^2` (3×10⁸) | 6.4372 | 6.4308 | −0.10% | 6.333 (−1.6%) | 7.00 (+8.8%) |
| 9 | `R^8 L^2` (3×10⁸) | 4.4051 | 4.3952 | −0.22% | 4.261 (−3.3%) | 4.98 (+13%) |
| 7 | `R^6 L^2`, `R^12 L^4` (10⁹) | 3.3723 | 3.3681, 3.3690 | −0.12%, −0.10% | 3.251, 3.254 (−3.5%) | 4.03 (+20%) |
| 6 | `R^10 L^4` (3×10⁸) | 2.8452 | 2.8420 | −0.11% | 2.739 (−3.7%) | 3.42 (+20%) |
| 5 | `R^4 L^2` (10⁹) | 2.3028 | 2.2998 | −0.13% | 2.221 (−3.5%) | 2.65 (+15%) |
| 4.333 | `R^10 L^6` (10⁹) | 1.9240 | 1.9239 | 0.00% | 1.862 (−3.3%) | 2.19 (+14%) |
| 4 | `R^6 L^4` (10⁹) | 1.7247 | 1.7287 | +0.23% | 1.674 (−3.0%) | 1.94 (+12%) |
| 3.667 | `R^8 L^6`, `R^4 L^2 R^4 L^4` (10⁹) | 1.5138 | 1.5236, 1.5234 | +0.65%, +0.64% | 1.480, 1.481 (−2.2%) | 1.70 (+12%) |

- At s = 11/3 the row ratio sits on a flat plateau over rows 7 to 12 (1.5227, 1.5234,
  1.5235, 1.5233, 1.5233, 1.5238), identical in two different rules and already present
  at 10⁸ steps, so the miss is not an artefact of having few rows.
- At s = 15 the generic form (7.4667) is 0.27% away, so the two forms are distinguished
  there.
- No closed form was found for the columns. On the low side even and odd columns
  alternate (`RRRRRRLL`: 3.48, 3.06, 3.48, …); the high side was still drifting down at
  10⁹ steps.
- A plausible reason rows are clean and columns are not: row totals obey the three-term
  recursion whenever the local law holds at each vertex of the row, whereas every column
  crosses the one-way vertices on the mirror axis.

### Devil's advocate on λ = (s − 1/s)/2

- **Best-measured rule:** `RRRLL` (s = 4, 10⁹ steps). Summing the lattice law over all
  non-home vertices gives κ − 4 = (4·t_home − S1)/(T − t_home), with S1 the time on the
  four orbits adjacent to home. That yields κ = 4.816645 against 289/60 = 4.816667. Three
  other s = 4 rules give 4.816660, 4.816687 and 4.816743. `RRRRRLL` (s = 6) gives
  6.518992 against 6.519048.
- **Excluded:** mean-field (4.7500); the tree term plus a first loop term, s + 3/s + 4/s³
  (4.8125); a square-root variant λ = √(s² − 2)/2 (κ = 4.8107); any form departing from
  the series s + 3/s + 4/s³ + 4/s⁵ + 4/s⁷ before order s⁻⁹.
- **Not excluded:** relative corrections below roughly 3×10⁻⁵ for s between 2.5 and 6,
  and anything within about 0.05 of the threshold.
- **The bulk law survives, but "one point source at home" is not exact.** For
  `RRRLLRLL` (s = 3) the global estimator sits at 4.16720 to 4.16725 from 10⁸ to 3×10⁹
  steps against 25/6 = 4.16667. The excess is local to home: local κ on the four orbits
  adjacent to home is 4.1704, on the next ring 4.1675, and from ring 3 outward
  4.1667 ± 0.0001. The ring-1 excess grows as s falls: +1.6×10⁻⁴ at s = 4, +9×10⁻⁴ at
  s = 3, +3.7×10⁻³ at s = 8/3, +7×10⁻³ at s = 5/2. (These numbers are as reported. The
  first sentence gives +3.7×10⁻³ at s = 3 and the second +9×10⁻⁴, and the third
  instance's "ring 1" values in `derivation.md` differ again. Each instance used its own
  definition of the ring and they were not reconciled. The mathematical referee's
  transfer-matrix value for the Ising model itself on the ring next to home is 4.817018
  at s = 4 and 4.17057 at s = 3, so an excess next to home is a property of the Ising
  correlation, not of the ant.)
- **The local law is statistical.** Per-vertex residuals have rms ≈ 6/√t over six
  decades of t, so there is no exact conservation law behind it.
- **Row-ratio errors are easy to underestimate.** Six runs at s = 8/3 scatter by ±0.05%
  around the formula although each run's four directions suggested ±0.02%.

Near the threshold (bulk κ from annuli):

| s | rules (steps) | κ − 4 formula | κ − 4 measured | ratio |
|---|---|---|---|---|
| 5/2 | `RLRLRRR`, `RLLRLLR`, `RRRLRLR` (3×10⁸) | 0.004762 | 0.00479, 0.00486, 0.00485 | 1.01–1.02 |
| 27/11 | `R^26 L R^10 L` (10⁹) | 0.001085 | 0.001365 | 1.26 |
| 22/9 | `R^21 L R^8 L` (10⁹) | 0.000614 | 0.000757 | 1.23 |
| 12/5 (below threshold) | `R^11 L R^4 L` (3×10⁸) | – | −0.00019 | – |
| 7/3 (below threshold) | `R^6 L RR L` (10⁸) | – | −0.00022 | – |

The two rules closest to threshold read λ − 1 about 11% above the formula, but the
sub-threshold controls read κ = 3.9998 rather than 4, so these runs carry an unexplained
systematic of about ±2×10⁻⁴ in κ, the same size as the excess. A straight line through
λ − 1 at the two near-threshold points reaches zero at s ≈ 2.415.

### On a derivation

No route found. Three observations it offered:

- κ = s + 3/s is exact on a 4-regular tree, where out-and-back is strict and each child
  gets 1/s of its parent. The closed form adds 4/(s(s² − 1)) = 4/s³ + 4/s⁵ + …, a pure
  loop correction that is geometric in 1/s².
- With u = s − 1/s = 2λ, the lattice law reads Σ over neighbours x of (E_x − E_w/u) =
  u·E_w. On the tree the same identity holds with 1/s in place of 1/u, and only the
  parent contributes.
- Treating the measured fraction of same-direction pairs as double loops moved κ the
  wrong way for all-even rules and overshot for odd ones (4.75 → 5.06 against 4.82
  measured at s = 4).
