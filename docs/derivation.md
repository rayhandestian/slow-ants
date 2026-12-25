# From ants to the Ising, Ashkin–Teller and Potts models

## What is claimed

A rule gives every cell one conserved parity for each letter that occurs an even number
of times in it (defined below). Put the ant on a large finite piece of the grid and
take the uniform measure on all states (colouring, position, heading) consistent with
those parities.

**Claim.** For an ant that stays near home, the fraction of time it spends at each place
is the limit, as the piece of grid grows, of what that measure gives.

Only ratios have such a limit, for example time at one corner over time at the home
corner. The uniform measure itself does not exist on the infinite grid.

What the measure gives is a matter of counting, and the counting is proved:

- **One conserved parity, or two of which one turns out trivial** (318 of the 558 census
  ants that stay within 128 cells). The number of laps round each corner, divided by the
  number round the home corner, is the spin-spin correlation ⟨σ_home σ_v⟩ of the
  nearest-neighbour Ising model on the lattice of corners at tanh K = 1/s.
- **Two coupled parities** (160 of the 558). The time at each cell with each heading is a
  four-point function of a symmetric Ashkin–Teller model, on the far side of its
  four-state Potts point.
- **All runs even** (80 of the 558). The weights are those of the four-state Potts model
  with e^K − 1 = 2 × (number of L's) / (number of R's), which is critical when the two
  numbers are equal, that is at s = 3. For these rules the Claim is false in detail (the
  ant does not follow that measure), although two of its consequences are seen: the
  threshold, and the decay rate across rows.

That the ant follows the measure is not proved. Three separate steps are assumed; they
are marked A1 to A3 below.

The one-parity result was found by a third Claude instance, which was given the gate
walk, the measured law and the list of failed ideas, and asked where the law comes from.
Its code is in [`independent/derivation`](../independent/derivation). The first instance
re-derived each step, wrote the exact tests in
[`tests/test_gatewalk.py`](../tests/test_gatewalk.py), and ran the check in
[`ising_check.py`](../ising_check.py). The two-parity extension is the first instance's,
found afterwards while chasing rules that did not fit; its tests are in
[`tests/test_two_parities.py`](../tests/test_two_parities.py) and its measurements in
[`parities_check.py`](../parities_check.py). A further instance then refereed this
document; its corrections are incorporated and several of its results are quoted, marked
"referee". No human has checked any of it.

## The gate walk

Take a graph in which every vertex has a cyclic order of its edges. Every edge carries a
counter, initially 0, and a pattern of length n over {C, O} says whether the edge is
closed or open when its counter is c (mod n). A walker stands at a vertex facing one of
its edges. One step: read the counter of the edge faced and add one to it; if the
pattern says closed, stay and face the next edge in this vertex's cyclic order; if it
says open, cross the edge and face the next edge after it in the other endpoint's
cyclic order.

A generalised ant is exactly this walk, in two ways at once. The vertices are every
other corner of the grid, each cell is the edge joining its two corners of that kind,
and a cell's counter is its colour. With the corners (i, j) for which i + j is even,
clockwise order, R closed and L open, the walker starts at the bottom-right corner of
the start cell. With the other corners, anticlockwise order, L closed and R open, it
starts at the bottom-left corner. Both are checked against the reference ant, step by
step, in `tests/test_gatewalk.py`.

Why both hold (referee): split every edge into its two ends. The walk sends an end d to
next(d) on a closed letter and to next(opposite(d)) on an open one. The orbits of
next∘opposite are the faces of the drawing, so the same walk is the gate walk on the
dual graph with the letters exchanged. This needs no planarity. The two lattices of
corners are each other's duals, and every cell is an edge of both, along its two
diagonals.

## One parity

Each step is stated for a finite graph without self-loops.

**1. One step is invertible. (Proved.)**
After any step the walker faces the edge that follows the one it just knocked, in the
cyclic order at the vertex where it now stands. So the last edge knocked can be read off
the state, and that edge's counter says whether the knock opened it, hence where the
walker came from. The step is therefore a permutation of the finite set of states, and
the uniform measure on states is invariant.

**2. The half-open gates form a path from home to the walker, plus closed loops. (Proved.)**
Suppose the pattern has an even number of O's. Call a counter value c *odd* if an odd
number of O's occur among the first c letters of the pattern, and let H be the set of
edges whose counter is odd: gates that have been opened and not yet opened back. A knock
changes whether an edge is in H exactly when it opens the edge, and the walker moves
exactly when it opens an edge. (The even number of O's is what makes this true when the
counter wraps from n − 1 to 0.) So from any state, the set of vertices that meet an odd
number of edges of H, with the walker's own vertex toggled, never changes. From the
blank start it is {home}: the odd vertices of H are exactly home and the walker's vertex,
or none when the walker is home. The states with this property are the *allowed* states,
and the step maps them to themselves. This is the conserved parity: a cell's membership
of H changes only when the ant actually turns the open way on it.

**3. Counting states gives the Ising high-temperature expansion. (Proved.)**
Let n₁ be the number of odd counter values and n₀ the number of even ones. The number of
ways to set the counters so that the half-open set is a given H is n₁^|H| · n₀^(|E|−|H|).
So under the uniform measure on allowed states, the probability that the walker stands
at v facing a given edge is proportional to

    Z(home, v) = Σ over H with odd vertices {home, v} of t^|H|,      t = n₁ / n₀ .

The high-temperature expansion of the Ising model says that Z(home, v) divided by the
same sum over H with no odd vertices is ⟨σ_home σ_v⟩ at tanh K = t. The cyclic orders do
not appear, and the answer is the same for every edge the walker might face.

For `R^a LL`, the only odd counter value is the one between the two L's, so t = 1/(a + 1).
In general n₁ = I + b/2 and n₀ = O + b/2 in the notation of the README, so t = 1/s for
the pairing fixed by where the rule starts. If that gives t > 1, pass to the complement
of H: on a graph whose vertices all have even degree this keeps the odd vertices and
replaces t by 1/t. This is why the gate ratio takes the larger of the two pairings.

**4. A randomised version of the walk has this law as a stationary law. (Proved.)**
Replace the counters by coins: a gate not in H opens with probability p₀, a gate in H
with probability p₁. If p₀ / p₁ = t the weight t^|H| is stationary. (Take a state whose
last-knocked edge is g. If g is in H, the inflow is a closed knock on a half-open g,
t^|H| (1 − p₁), plus the opening of a shut g, t^(|H|−1) p₀. If g is not in H it is a
closed knock on a shut g, t^|H| (1 − p₀), plus the opening of a half-open g,
t^(|H|+1) p₁. Both equal t^|H|.) With p₁ = 1 this is the simplest case. It is the only
stationary law if the chain can get from any allowed state to any other; the referee
checked that on nine small graphs for five choices of the two probabilities. The chain
is a worm algorithm for the Ising model in the sense of Prokof'ev and Svistunov, with
the worm's head choosing its next bond in cyclic order rather than at random.

Steps 1 to 4 are checked exactly, by enumeration on the complete graph K₄, in
`tests/test_gatewalk.py`: the step is a bijection on all states for four patterns; the
odd vertices of H are home and the walker along three thousand steps of each; the count
of states reproduces the Ising two-point function as an exact fraction, including a
pattern with t > 1; and the inflow into every state of the randomised walk equals its
weight for three choices of (p₀, p₁), and does not for a wrong one. The referee repeated
all four with its own code on nine graphs, including multigraphs and non-planar ones,
and found no exception; with an odd number of O's step 2 fails, as it should.

## What is assumed

**A1. One orbit behaves like the average. (ASSUMED.)**
Steps 1 to 3 say where the walker is on average over all allowed states. The ant is one
orbit, started from all counters zero. The assumption is that its long-run statistics
are those of the uniform measure. This is an ergodic hypothesis, and on small graphs it
is plainly false: on a 4-cycle with pattern `CCOO` the orbit from the blank start visits
32 of the 320 allowed states and gives lap ratios 1/3, 1/9, 1/3 where the measure gives
15/41, 9/41, 15/41 (referee). Nothing here proves it on the grid.
A direct test of it on the grid, on what the ant reads and not only on where it is, was
added in December 2026 ([`reads.md`](reads.md)): the seven rules tried with one parity or two
independent ones pass it up to 10¹⁰ steps, and the three tried with all runs even fail
it.

**A2. The infinite grid. (ASSUMED.)**
Everything proved is about finite graphs. On the infinite grid there is no uniform
measure on allowed states, only limits of ratios in growing boxes. That the ant on the
infinite blank grid realises those limits is part of the assumption, and so is the same
statement for the randomised walk of step 4 and the resampled ant below, which are used
as stand-ins for the measure. The counting for two parities also needs the piece of grid
to be drawn in the plane: it fails on a torus (referee).

**A3. From time spent to growth. (ASSUMED.)**
The Claim is about where the ant spends its time. That the visited radius grows by one
row each time the number of steps is multiplied by the row factor λ is a further,
heuristic step: far rows are visited in proportion λ^(−r), so reaching row r should take
of the order of λ^r steps.

## Consequences from the exact solution of the Ising model

On the square lattice, with s = 1/tanh K. None of these involves the ant.

- **Critical point.** tanh K_c = √2 − 1, that is s = 1 + √2. (A theorem.) For larger s
  the correlations decay exponentially and their sum over the lattice is finite; for
  smaller s they do not decay to zero.
- **Next to home.** The nearest-neighbour value is Onsager's energy,
  coth 2K · (1/2 + (2 tanh² 2K − 1) · 𝐊(k) / π) with k = 2 sinh 2K / cosh² 2K. (Exact.)
- **Far from home.** The two-point function obeys (sum over the four neighbours) = κ ×
  (own value) with κ = 2 cosh 2K coth 2K = (s² + 1)² / (s (s² − 1)). (Asymptotic: exact
  for the leading term, whose kernel (1 + t²)² − 2t(1 − t²)(cos p + cos q) appears in
  Onsager's free energy, with relative corrections that fall like the square of the
  correlation. Next to home the ratio for the Ising model itself is 4.817018 at s = 4,
  against κ = 4.816667.)
- **Row totals** fall by the factor λ = 1 / sinh 2K = (s − 1/s) / 2 per row. (Asymptotic,
  from the last item: a row of cells runs along a diagonal of the lattice of corners,
  each of a corner's four neighbours is one row away, so λ + 1/λ = κ/2.)
- **Single values** along the row or column through home fall like λ^(−r)/√r. Along a
  diagonal of the grid they fall faster, by s(s − 1)/(s + 1) per row.

With A1 and A2: for s > 1 + √2 the ant spends a fixed positive fraction of its time at
home (it is *tethered*); for smaller s it does not.

The referee checked the formulas against a transfer-matrix calculation that uses nothing
from Onsager (nearest neighbour to seven digits at s = 4, 6, 8; κ far away to seven
digits), and [`onsager.py`](../onsager.py) against a direct integral to 10⁻⁹.

## Two parities

If both letters occur an even number of times, both descriptions of the ant as a gate
walk have a conserved parity, and step 2 holds for each. Write H_L for the cells that
are odd when L is the open letter and H_R for those that are odd when R is. With
walker_L and walker_R the even and the odd corner of the ant's cell picked out by its
heading, and home_L, home_R the two bottom corners of the start cell: H_L is a set of
edges of the lattice of even corners with odd vertices {home_L, walker_L}, and H_R a set
of edges of the lattice of odd corners with odd vertices {home_R, walker_R}.

**The colours split evenly. (Proved.)** Sort the n colours by the two parities: n₀₀ are
odd for neither, n_L for L only, n_R for R only, n_LR for both. Each letter flips exactly
one parity, so going round the rule the colours alternate between {neither, both} and
{L only, R only}. Hence n₀₀ + n_LR = n_L + n_R = n/2.

**Counting. (Proved, for a finite connected graph drawn in the plane.)** The number of
colourings with given H_L and H_R is the product over cells of the size of the cell's
class. Write H_R as the set of cells across which a spin σ = ±1, placed on the even
corners, changes sign (with the sign rule reversed along a path of cells from home_R to
walker_R), and expand the sum over H_L with a second spin S = ±1 on the same corners, as
in step 3. Then the number of colourings in which H_L has odd vertices {a, b} and H_R
has odd vertices {f, g} is

    2^(−|V|−1) · Σ over σ and S of  S_a S_b · Π over cells of W(σσ′, SS′),

    W(+, +) = n₀₀ + n_L     W(+, −) = n₀₀ − n_L
    W(−, +) = n_R + n_LR    W(−, −) = n_R − n_LR

where σσ′ and SS′ are the products of the two spins at the cell's two even corners. So
the probability that the ant is on a given cell with a given heading is proportional to
a four-point function: two S spins at home_L and walker_L, and two disorder operators
(the ends of the reversed path) at home_R and walker_R. The identity is checked exactly
on K₄ and its dual, for six rules without a walker and two rules with one, in
`tests/test_two_parities.py`; the referee checked 4,788 instances on eight plane graphs.

By the even split, W(+, −) = W(−, −): the model is a *symmetric* Ashkin–Teller model, two
Ising models coupled by a four-spin term, with three distinct weights n₀₀ + n_L,
n₀₀ − n_L and n_R + n_LR (referee). Exchanging L and R is that model's duality.

Two things that hold with one parity fail here. The time at a corner is no longer the
same for each of its four gates, so "laps round a corner" is not defined and a cell's
visits need not be the sum of two corners' laps. And home_R sits beside home_L, so the
four neighbours of home are not equivalent. Both show up in the all-even ants.

Three cases.

- **Independent.** By the even split, n_L · n_R − n₀₀ · n_LR = (n₀₀ − n_L)(n₀₀ − n_R). So
  the weights factorise into two Ising models exactly when one letter's gate ratio is 1
  (referee; `by_parity.py` confirms it for all 2,124 such rules with at most 15 letters).
  One of the two models then degenerates (σ is free if R is the weaker letter, S is
  frozen if L is) and what is left is the one-parity statement for the stronger letter,
  at tanh K = 1/s. `RRRRRLRL` and `RRRLLRLL` are of this kind.
- **All runs even.** Then no colour is odd for both letters, n₀₀ = n_L + n_R, and n_L and
  n_R are half the numbers of L's and R's. The weights are n_R · (1 + v) when both spins
  agree across the cell and n_R otherwise, with v = 2 n_L / n_R. With the pair (σ, S) read
  as one four-valued spin, this is the four-state Potts model with
  e^K − 1 = v = 2 × (number of L's) / (number of R's). From the other letter's side one
  gets the same model on the dual lattice with v* = 2 × (number of R's) / (number of L's),
  and v · v* = 4 is the Potts duality relation. The model is critical at the self-dual
  point v = 2 (Beffara and Duminil-Copin prove this for the square lattice), that is when
  L's and R's are equal in number. For these rules s = 1 + 2 × (commoner letter) /
  (rarer letter), so the critical point is s = 3. No closed form for the correlation
  length of the four-state Potts model away from its critical point is known to us, so
  none is offered for the row factor.
- **Coupled.** Everything else, for example `RRRRRLRLRRLL` with classes 5, 2, 4, 1 and
  weights 7, 3, 5. Here n_LR > 0, which puts the model beyond its Potts point (four-spin
  coupling larger than two-spin). Among rules with at most 15 letters and s > 1 + √2 the
  only class sizes that occur are (5, 2, 4, 1) at length 12 and (6, 2, 5, 1) and
  (6, 3, 4, 1) at length 14 (`by_parity.py`). Where these models stop being tethered is
  not known to us: beyond the Potts point the self-dual line is not critical, and
  s > 1 + √2 is the Ising threshold, not theirs.

### The resampled ant

To compare an ant with the measure the Claim assigns it, without solving the model,
[`resample.c`](../resample.c) runs an ant that remembers only the parities: before each
visit the cell's colour is redrawn uniformly among the colours with the cell's parities.
On a finite graph, redrawing preserves the uniform measure on allowed states, and so
does the ant's own step, so their composition does. Keeping one parity, this is the
randomised walk of step 4 with p₀ = (b/2)/n₀ and p₁ = (b/2)/n₁. It is tested against a
slow reference that uses the same random numbers (`tests/test_resample.py`).

It is a stand-in for the measure only under A2, and only if it stays home. Started on a
blank grid it sometimes does not: see below.

## Tests of the claim

### Next to home, with nothing fitted

If the Claim holds for a rule with one parity, or two independent ones,
laps(neighbour of home) / laps(home) is the nearest-neighbour correlation, which has a
closed form. `ising_check.py`, 2×10⁹ steps, mean over the four neighbours of home. The
error is half the standard deviation of the four neighbours. The cell counts are the sum
of two corners' laps to within 1 to 5 parts in 10⁵ of the largest count, which is about
the size of the differences.

| rule | parities | s | laps(next to home) / laps(home) | Ising at tanh K = 1/s | difference, in standard errors |
|---|---|---|---|---|---|
| `RRRLL` | one | 4 | 0.286113 ± 0.000007 | 0.286102 | +1.5 |
| `RLLLR` | one | 4 | 0.286089 ± 0.000013 | 0.286102 | −1.0 |
| `RRRRRLL` | one | 6 | 0.176491 ± 0.000005 | 0.176488 | +0.6 |
| `RRRRRRRLL` | one | 8 | 0.129029 ± 0.000003 | 0.129034 | −2.2 |
| `RRRRRLLLL` | one | 7/2 | 0.342622 ± 0.000014 | 0.342637 | −1.1 |
| `RRRRRRLRL` | one | 7/2 | 0.342651 ± 0.000022 | 0.342637 | +0.7 |
| `RRRRRLRL` | two, independent | 3 | 0.433403 ± 0.000016 | 0.433281 | +7.4 |
| `RRRRLRLR` | two, independent | 3 | 0.433253 ± 0.000042 | 0.433281 | −0.7 |
| `RRRLLRLL` | two, independent | 3 | 0.433296 ± 0.000035 | 0.433281 | +0.4 |

`RLLLR` is `RRRLL` mirrored and rotated, and `RRRRLRLR` is a rotation of `RRRRRLRL`, so
these are seven distinct ants, two of them from two different uniform starts.

`RRRRRLRL` is off by 0.00012, more than seven of its standard errors. A reviewing
instance found it flat at that value from 3×10⁸ steps on, and the third instance's
simulator gave the same. Its rotation is not off. So this is a small, real departure of
one ant from the measure, and it is not explained.

Rules with coupled parities or with all runs even are not in this table because laps
are not defined for them (above). An earlier version listed `RRRRLL` and `RRRRRRLL` as
missing the Ising value by 2 to 4%; that comparison tested nothing.

The third instance's own table, from its own simulator at 2×10⁹ steps and exact Ising
values from its own code, includes the diagonal neighbour and the local κ on the ring
next to home:

| s | A(1,0)/A(0): walk / Ising | A(1,1)/A(0): walk / Ising | local κ on ring 1: walk / Ising |
|---|---|---|---|
| 4 | 0.286110 / 0.286102 | 0.143730 / 0.143706 | 4.817080 / 4.817018 |
| 3 | 0.433410 / 0.433281 | 0.293883 / 0.293965 | 4.168875 / 4.170566 |
| 2.5 | 0.626171 / 0.625784 | 0.528890 / 0.528494 | 4.032665 / 4.032778 |

The referee's own simulation of `RRRLL` at 2×10⁹ steps gave 0.286110, 0.143730 and, two
corners out, 0.090756, against the Ising values 0.286102, 0.143706 and 0.090747, and a
fraction of steps at the home corner of 0.222386 against the reciprocal of the Ising
susceptibility, 0.222414.

### Far from home

The lattice constant κ and the row factor measured for ants (README, "Evidence") are the
Ising values. They were measured, and the closed form guessed, before the connection to
the Ising model was noticed.

### The ant against the resampled ant

`parities_check.py`, 10⁹ steps, eight seeds for each resampled ant. "Factor" is the
factor by which visits fall per row or per column, fitted over rows 3 to 12 from the
busiest one. For the ant: rows (up and down averaged) and the two column directions
separately. For a resampled ant: the mean over the four directions and eight seeds, with
the standard error from the scatter between seeds. "Distance" is half the summed
absolute difference between the ant's and a resampled ant's visit fractions over the
13 × 13 cells round the start; in brackets, the same between two seeds. An ant with no
noise of its own that followed the resampled ant's law would show about 0.7 of the
bracketed figure.

| rule | parities | ant: rows | ant: columns left, right | resampled, every parity kept | resampled, stronger parity only | (s − 1/s)/2 | distance to each (between seeds) |
|---|---|---|---|---|---|---|---|
| `RRRLL` | one | 1.8750 | 1.8742, 1.8751 | 1.8749 ± 0.0002 | | 1.8750 | 0.0002 (0.0002) |
| `RRRRRLLLLRRLLLR` | one | 1.1934 | 1.1936, 1.1930 | 1.19314 ± 0.00003 | | 1.1932 | 0.0002 (0.0003) |
| `RRRLLLLLLRL` | one | 1.1458 | 1.1458, 1.1453 | left the grid, 8 of 8 seeds | | 1.1458 | |
| `RRRRRLRL` | two, independent | 1.3334 | 1.3334, 1.3333 | 1.3333 ± 0.0001 | 1.3334 ± 0.0001 | 1.3333 | 0.0003 (0.0004); 0.0004 (0.0005) |
| `RRRRRLRLRRLL` | two, coupled | 1.3316 | 1.3316, 1.3314 | 1.3316 ± 0.0001 | 1.3333 ± 0.0001 | 1.3333 | 0.0003 (0.0003); 0.0013 (0.0004) |
| `RRRRRRRRLRRL` | two, coupled | 1.3323 | 1.3321, 1.3318 | 1.3319 ± 0.0002 | 1.3331 ± 0.0001 | 1.3333 | 0.0006 (0.0008); 0.0010 (0.0006) |
| `RRLLRLLRLLRRRR` | two, coupled | 1.6953 | 1.6955, 1.6957 | 1.6954 ± 0.0002 | 1.6972 ± 0.0001 | 1.6970 | 0.0002 (0.0003); 0.0005 (0.0002) |
| `RRRRLL` | two, all runs even | 2.3008 | 2.7416, 2.2245 | 2.3007 ± 0.0002 | 2.4001 ± 0.0004 | 2.4000 | 0.0723 (0.0002); 0.0707 (0.0002) |
| `RRRRRRLL` | two, all runs even | 3.3690 | 4.0694, 3.2681 | 3.3675 ± 0.0003 | | 3.4286 | 0.0420 (0.0001) |
| `RRRRRRRRLL` | two, all runs even | 4.3985 | 5.3896, 4.2924 | 4.4022 ± 0.0009 | | 4.4444 | 0.0274 (0.0001) |
| `RRRRRRLLLL` | two, all runs even | 1.7311 | 2.0371, 1.6800 | 1.7312 ± 0.0002 | | 1.8750 | 0.1022 (0.0002) |
| `RRLLRRLLLL` | two, all runs even | 1.7310 | 1.6799, 2.0350 | 1.7312 ± 0.0002 | | 1.8750 | 0.1023 (0.0002) |
| `RRRRRRRRLLLLLL` | two, all runs even | 1.5279 | 1.7845, 1.4897 | 1.5279 ± 0.0002 | | 1.6970 | 0.1125 (0.0003) |
| `RRLL` | two, all runs even | not geometric | | left the grid, 8 of 8 seeds | | | |

The ant's rows at 3×10⁸ steps differ from those at 10⁹ by at most 0.0007, except for the
two steepest (`RRRRRRLL`, 3.3712 against 3.3690, and `RRRRRRRRLL`, 4.3974 against 4.3985).
For all-even ants "up" and "down" are the same data, because the map is mirror-symmetric.
The rules were not picked blind: the script's comments say how each was chosen.

Read with the classification:

- **One parity, and two independent ones.** The resampled ant gives (s − 1/s)/2 to within
  0.01%, and the ant to within 0.02%.
- **Two coupled parities.** The ant matches the resampled ant that keeps both parities
  (differences of 0.0001, 0.0003 and 0.0001, against standard errors of 0.0001 to
  0.0002) and not the one that keeps only the stronger. That one gives the Ising value,
  which is 0.0012 to 0.0018 above the both-parity resampled ant and 0.0009 to 0.0018
  above the ant. Near the start the ant is as close to the both-parity ant as two of its
  seeds are to each other, and 1.6 to 4 times as far from the one-parity ant. So for these rules the Ising formula is off by about
  0.1%, an Ashkin–Teller correction. This also accounts for a result the third instance
  had left unresolved: `RRRRRLRLRRLL` gave κ = 4.16501 ± 0.00025 against the Ising value
  25/6 = 4.16667.
- **All runs even.** The Claim fails: near the start the ant is hundreds of times further
  from the resampled ant than two seeds are from each other, and its columns have a
  different factor on each side (on the high side the successive ratios do not settle
  at all). Its row factor nevertheless agrees with the resampled ant's own row factor
  (up and down, stored separately in `data/parities.json`): to 0.0004 or better for four
  of the six rules, and to 0.0019 and 0.0049 for the two steepest, where only a few rows
  hold enough visits. The ant is 1 to 10% below (s − 1/s)/2. The two
  rules with six letters of one kind and four of the other agree with each other, as
  the Potts weights require. That it is the rows that agree, and not the columns, was
  noticed and not predicted. Over rows 8 to 17, where far fewer visits lie, the picture
  is less clean. For the three rules nearest the critical point both ants' factors come
  out 0.1 to 0.4% lower and still agree within 0.09% (`RRRRRRRRLLLLLL`: 1.5236 for the
  ant, 1.5223 ± 0.0003 resampled), so the numbers in the table are not yet the
  asymptotic Potts value. For `RRRRLL` and `RRRRRRLL` the ant's comes out higher than
  the resampled ant's, by 0.4% and 0.6% (2.3071 against 2.2974 ± 0.0018, and 3.3885
  against 3.3687 ± 0.013), and `RRRRRRRRLL` has too few rows to fit. The resampled ant
  is not quite the same in all directions either: for all-even rules its left and right
  factors differ by up to 0.2%, in the same sense as the ant's own, which differ by 19
  to 25%. (The two homes sit side by side, so the measure has no left-right symmetry
  near home.) For the other rules its four directions agree within their errors.
- **When the resampled ant leaves.** For `RRRLLLLLLRL` the resampled ant, started on a
  blank grid, leaves a 2,048-cell grid after one to three million steps in every seed,
  although the ordinary ant sits at the Ising value. For this rule colour 0 is a
  half-open gate in the pairing that gives s, so a blank grid is the complement of the
  sparse H of step 3, and a half-open gate reopens with probability 2/3: the resampled
  ant wanders off through fresh cells before it has built anything to come back to. At
  the Potts critical point (`RRLL`) it leaves within a million steps.

### The same split in the census and in the row-factor measurements

`by_parity.py`, from stored data. Rules within 128 cells of home after 2×10⁸ steps, out
of all rules, by conserved parities and gate ratio:

| | no s | s < 1 + √2 | s = 5/2 or 8/3 | s = 3 | s > 3 |
|---|---|---|---|---|---|
| no parity | 0 / 1,359 | | | | |
| one parity | | 0 / 1,047 | 133 / 186 | | 118 / 123 |
| two parities, independent | | 0 / 400 | | 14 / 16 | 53 / 56 |
| two parities, coupled | | 0 / 544 | | 160 / 180 | |
| two parities, all runs even | | | | 0 / 24 | 80 / 80 |

The last row coincides with the Potts threshold: within 128 cells exactly when the
numbers of L's and R's differ. It is 8 and 4 distinct rules up to rotation and mirror
image, not 80 and 24, with five different ratios of L's to R's among the 8, none of them
between 1 and 3/2. The second instance had found this threshold by measurement before
there was a reason for it.

The row factors of `law_families.py` (5×10⁸ steps) and `law_test.py` (3×10⁸ steps), for
rules with an odd run, as measured / ((s − 1/s)/2) − 1. Three rules are in both lists
and are counted once: 82 rules, 56 up to rotation and mirror image.

| parities | rules | mean | standard deviation | range |
|---|---|---|---|---|
| one | 64 | −0.002% | 0.027% | −0.07% to +0.09% |
| two, independent | 4 | +0.006% | 0.020% | −0.02% to +0.02% |
| two, coupled | 14 | −0.107% | 0.033% | −0.15% to −0.03% |

Up to rotation and mirror image these are 40, 4 and 12 ants. The split by parities was
made after the measurements, when the coupled rules had been noticed to sit low. The
difference between them and the rest is −0.106 ± 0.009%, and all fourteen are negative;
they are of only two kinds of class sizes.

### An estimator that misled

Until a reviewing instance looked, the row factor was estimated as the median of
successive ratios of row totals over every row with at least 10⁴ visits. Under that
estimator two rules close to the threshold, `RRRLLLLLLRL` (s = 8/3) and `RRRRRLLLLRRLLLR`
(s = 11/4), missed the formula by 3.5% and 1.0%, the miss seemed to depend on where in
its cycle the rule started, and the all-even row factors disagreed with the resampled
ant's by up to 0.15%. All three were artefacts. An ant that wanders before it settles
leaves a roughly fixed number of visits in far rows, which a long run lifts above any
absolute floor. (In a one-off check not stored here, the row 90 cells below the start of
`RRRLLLLLLRL` held 9,644 visits at 3×10⁸ steps and 9,726 at 10⁹.) With the fit over rows
3 to 12 both rules agree with the formula to 0.02% or better (−0.009% and +0.011% at
3×10⁸ steps, −0.005% and +0.017% at 10⁹), and over every rotation of each
(`rotations.py`) the row factor stays within 0.08% of it.

### Other graphs (third instance; its numbers, its error bars)

κ is Σ(neighbours' time) / Σ(own time) over vertices at distance at least 2 to 3 from
home, for deterministic walks with rules having some odd run. "Stochastic" is the
randomised walk of step 4. Error bars are naive: the tree values at s = 2.5 and 3 are
several of their stated errors from the value that should be exact there.

| graph, cyclic order | measured κ | Ising mass shell at tanh K = 1/s |
|---|---|---|
| tree, degree 3 | s = 2.5: 3.30099; 3: 3.66705; 4: 4.50017; 6: 6.33347 (±1e-4) | s + 2/s: 3.3, 3.66667, 4.5, 6.33333 |
| tree, degree 4 | s = 6: 6.49997 ± 0.00001 | s + 3/s = 6.5 |
| square, planar order | 2.5: 4.00522 ± 0.00044; 3: 4.16711 ± 0.00030; 4: 4.816447 ± 0.00018; 6: 6.5179 ± 0.0007 | 4.004762, 4.166667, 4.816667, 6.519048 |
| square, order N, S, E, W | 2.5: 4.00521 ± 0.00043; 3: 4.16713 ± 0.00051; 4: 4.817011 ± 0.00022; 6: 6.51951 ± 0.00043 | same |
| hexagonal | 2: 3.055069 ± 0.00008; 2.5: 3.318432 ± 0.00010; 3: 3.67335 ± 0.00087; 4: 4.5014 ± 0.0021 | s·√((s² + 3)/(s² − 1)): 3.055050, 3.318419, 3.674235, 4.501851; critical s = √3 |
| triangular | 4: 6.02860 ± 0.00063; 4.5: 6.191574 ± 0.00028; 5: 6.4505 ± 0.0010; 6: 7.126558 ± 0.00047; 8: 8.7785 ± 0.0013 | s + 1/s + 4s/(s − 1)²: 6.027778, 6.191610, 6.45, 7.126667, 8.778061; critical s = 2 + √3 |
| kagome | 4: 4.87050 ± 0.00020 (stochastic 4.87068 ± 0.00038) | not worked out |
| hyperbolic {4,5} | 6: 6.693–6.696 (stochastic 6.694–6.697) | not worked out |
| hyperbolic {5,4} | 4: 4.7652–4.7655 (stochastic 4.7637–4.7661) | not worked out |
| hyperbolic {3,7} | 6: 7.374–7.378 (stochastic 7.376–7.377) | not worked out |
| hyperbolic {7,3} | 2.5: 3.3067–3.3073 (stochastic 3.3071–3.3072) | not worked out |
| cubic | 6: 6.93129 ± 0.0004 (stochastic 6.93022 ± 0.0006) | no closed form (three-dimensional Ising) |
| square, order reversed on one sublattice | no single constant (4.81 to 5.85 by shell at s = 4); stochastic 4.81671 ± 0.00031 | deterministic walk not ergodic |

It fitted the hexagonal and triangular forms to its data first and then found they are
the known dispersion relations of those lattices. Sub-critical runs on the triangular
lattice (s = 3 and 2.5) gave κ = 6.0000.

The first instance reran three of these with the third instance's code
(`lattices_check.py` in `independent/derivation`, 3×10⁸ steps; `data/lattices.json`):

| lattice | pattern | s | κ measured | Ising | tree |
|---|---|---|---|---|---|
| hexagonal | `CCCCOCO` | 2.5 | 3.31830 ± 0.00033 | 3.31842 | 3.30000 |
| triangular | `CCCCCOO` | 6 | 7.12556 ± 0.00133 | 7.12667 | 6.83333 |
| square | `CCCOO` | 4 | 4.81653 ± 0.00056 | 4.81667 | 4.75000 |

Also from the third instance:

- **Ordered phase.** s = 2 on a 128×128 torus, 10⁹ steps: A(neighbour)/A(home) = 0.928 to
  0.929 against Onsager's 0.92504, and far vertices 0.898 to 0.913 against Yang's squared
  magnetisation 0.90928, with a statistical error of about 1%.
- **Three dimensions.** On the cubic lattice s = 4 fills a 40³ torus by 10⁸ steps while
  s = 5 and 6 stay localised, consistent with a threshold near 4.585 (from the known
  critical coupling 0.22165) but not a sharp test.

### What goes wrong in the simple argument (third instance)

The back-of-envelope argument of the next section assumes two things. One of them is
right:

- **The side that opens a gate is drawn in proportion to free knocks.** For `RRRLL` on the
  square lattice the busier side's share of knocks is the same at every free phase and
  equals (sρ − 1)/((s − 1)(ρ + 1)), where ρ is the ratio of laps on the two sides. At
  ρ = 1.214 the four phases give 0.58047, 0.58035, 0.58045, 0.58058 against 0.58052; at
  ρ = 2.778 they give 0.89221, 0.89211, 0.89227, 0.89226 against 0.89220.
- **"One opening entry into a corner makes one lap" is what fails.** Opening entries per
  lap equal the mean number of half-open gates at the walker's vertex, (sκ − d)/(s² − 1)
  for degree d: 1.017738 on the square lattice at s = 4 (1.017796 with the N, S, E, W
  order) against 1 + 4/(s² − 1)² = 1.017778; 1.050289 against 1.050286 on the triangular
  lattice at s = 6; 1.036784 against 1.036700 on the hexagonal lattice at s = 2.
- Equivalently κ − κ_tree = (s − 1/s)(⟨deg H⟩ − 1): the extra term counts closed loops of
  half-open gates through the walker's vertex.
- The rate of loops traversed (same-direction open pairs per lap) has no clean form and
  depends on the cyclic order (0.1122, 0.0363, 0.0174 for the planar order at s = 4, 6,
  8; 0.0870, 0.0314, 0.0155 for N, S, E, W) while κ does not, so κ cannot be built from
  it. Planar faces are not the source: the N, S, E, W order has no finite faces.

## The approximation without loops

Before the correspondence was found, a back-of-envelope argument gave κ = s + 3/s. It is
worth recording because it shows what the loops change.

For a gate between corners u and w, let F_u be the *free* knocks u delivers to it, that
is, all its knocks except the forced return at the end of an excursion that w started.
One free knock in s opens the gate. If the opener is drawn from the two sides in
proportion to their free knocks, the knocks from each side are

    A(u) = F_u + F_w / s,        A(w) = F_w + F_u / s,

so F_w = s (s·A(w) − A(u)) / (s² − 1). If, away from home, every lap round u belongs to
an excursion started by a neighbour, then A(u) is the number of such excursions,
(1/s) Σ F_w over its four gates. Eliminating F gives Σ A(w) = (s + 3/s) · A(u).

This is exact on a tree, and it is what one gets from paths without loops: the weight
(1/s)^(length) summed over non-backtracking paths. The Ising value is larger by exactly
4 / (s (s² − 1)). The measurements above say which assumption fails: the opener rule
holds, and "one excursion, one lap" does not.

## Where the claim fails

- **Rules whose runs are all even.** The ant is not the resampled ant (above). The
  third instance's diagnostics, made before the two-parity picture: for `RRRRLL` the
  opening phase has a different side share from the closed phases (0.7506 against
  0.7970 to 0.7978 in one bin of ρ), same-direction pairs occur 0.22 times per lap at
  s = 5, and opening entries per lap fall below 1. These are the rules with recurring
  mirror symmetry (Gale, Propp, Sutherland and Troubetzkoy), so the orbit is constrained
  in a way the uniform measure is not. The same failure appears for these rules on the
  triangular and hexagonal lattices.
- **`RRRRRLRL` next to home**, by 0.00012 (above).
- **From the blank grid some rules never enter the tethered regime at all**: they build a
  highway or pave the plane first. `RRRRLLLLL` builds a highway although the other eight
  rotations of the same cyclic word sit at the Ising value (`rotations.py`, which runs
  the mirror-image word).
- **At the Potts critical point** (all runs even, as many L's as R's) nothing is
  tethered: the ant's radius grows like a power of the number of steps, and the
  resampled ant is not confined at all.
- **The square lattice with the cyclic order reversed on one sublattice**: no single
  constant.
- **One-dimensional chains and a cactus of squares**: the dynamics are periodic with
  rule-specific rational constants. On a cactus of triangles `R^a LL` matches the Ising
  value exactly (253/52 at s = 4) but `RRRRRLRL` gives 5.79487 against 4.19048.

## Not done

- A proof of A1 or A2 for any rule on the square lattice.
- Why all-even ants share the resampled ant's row factor and threshold without sharing
  its measure, and what their columns do. (Answered in part in December 2026,
  [`reads.md`](reads.md): they keep to a small part of the states the two parities allow, so
  the count is taken over too many states. Taken further the same month in [`mirror.md`](mirror.md): at every
  return the board is mirror-symmetric (proved), and for the three rules measured the ant
  follows the count over mirror-symmetric states. Why the row factor and threshold are
  shared is argued there and not tested.)
- The thresholds of the coupled rules. The referee's reading of the literature is that
  beyond the Potts point there is a phase in which the product of the two spins is
  ordered and each alone is not, and that there the four-point function above would not
  decay, so the Claim would predict no tethering even with both letters' ratios above
  1 + √2. Its example is `RLRLLLLLLLLLLRRRRRRRRRRL` (24 letters, classes 11, 6, 6, 1, both
  ratios 17/7, a self-dual set of weights). The programs here stop at 15 letters, so this
  was not run. No rule of at most 15 letters with an odd run has both letters' ratios
  above 1 + √2 (`census_by_s.py`).
- A test at s = 5/2, the value nearest the threshold in the census. `law_test.py` draws
  only rules with s > 2.6.
- The critical regime: at s = 1 + √2 the one-parity Claim predicts occupation falling
  like r^(−1/4).
- A sharp test of the three-dimensional threshold.
