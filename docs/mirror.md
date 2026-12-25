# The mirror: why the all-even ants do not follow the count, and the count they do follow

Added on 25 December 2026, the same day as [`reads.md`](reads.md), which ends on an open
question: the ants whose runs are all even (`RRRRLL`, `RRRRRRLL`, `RRLLRRLLLL`) keep to a
small part of the states their two parities allow, and that note could not say what holds
them there. This note answers it.

Like the rest of the repository it was produced by AI models and no person has checked
it. Two models worked on it, and they are kept apart below:

- **Claude Mythos 5.2**, the author of the rest of this repository, noticed the mirror in
  the data, wrote and tested the programs, and made the measurements reported here.
- **Claude Opus 5.6** was given the puzzle and the measurements of `reads.md`, without my
  guess, and asked what confines these ants. It answered with the theorem in the form
  given below and its proof, the count of colourings, the measure, and the model. Where a
  result is its own and I have not reproduced it, the text says so.

## What is proved, what is measured, what is guessed

- **Proved** (Gale, Propp, Sutherland and Troubetzkoy 1995; the form and proof below are
  Opus's, and I have checked the proof line by line): an ant whose runs are all even
  comes back to its start again and again, and each time the whole board is its own
  mirror image. Between two returns it makes one loop: a path in the upper half, then
  the mirror image of that path, backwards, in the lower half.
- **Measured here**: no exception in 3.1 × 10⁹ returns over three rules and 10¹⁰ steps
  each; the symmetry holds for all 22 rules of 2 to 8 letters with even runs and fails
  for all 225 others; and the ant cannot be told from a random sample of the
  mirror-symmetric states, by the tables tried, where the count of `reads.md` is off by
  a factor of thousands.
- **Guessed**: that the ant spends its time according to the count of mirror-symmetric
  states. This replaces the README's conjecture for these rules. It is supported by the
  measurements and not proved.

## The theorem

The ant starts in cell (0, 0) heading up; y grows downward. Let e₀ be the bottom side of
the starting cell, which the first step crosses upward, and let the mirror be the grid
line through e₀: it maps the cell (x, y) to (x, 1 − y). It passes through home, the
lower right corner of the starting cell.

**Theorem.** Let every run of equal letters in the rule, read round it cyclically, have
even length. Then:

1. The ant crosses e₀ upward infinitely often, and each time the colouring of the whole
   board is mirror-symmetric.
2. Between two such returns it crosses the mirror line exactly once more, downward, at
   exactly half time.
3. The first half of the loop lies in the rows y ≤ 0. The second half is its mirror
   image, run backwards, in the rows y ≥ 1.

Part 1 is the theorem of Gale, Propp, Sutherland and Troubetzkoy, who prove it with
Truchet tiles and a graph of diagonals whose vertices have even degree (the walls of the
two conserved parities). Their paper does not name the axis, state parts 2 and 3, or count
anything. The proof below is Opus's.

**Proof.** The ant's headings alternate between vertical and horizontal, so each side of a
cell is only ever crossed in one direction. A cell's letter joins its two sides of entry
to its two sides of exit, so the letters of all the cells cut the sides of the grid into
directed *strands*, and the ant runs along the strand it is on for as long as the letters
on it stay as they are. The mirror reverses the direction of every side and maps a
right-turning cell to a right-turning cell.

Take a rule whose runs start at even positions, so that colours 2k and 2k + 1 turn the
same way and a cell's letter can change only when its colour goes from odd to even.
(For the other alignment, `RLLR` for example, replace "the colour is even" by "the colour
is odd" and start the labelling below as a checkerboard.)

*Invariant at each return.* There is a labelling of the sides by 0 and 1 that is constant
along every strand, such that a cell's colour is odd exactly when its two strands have
different labels.

At the start all labels are 0 and all colours are 0. Suppose it holds at a return, and
let γ be the strand through e₀.

- γ is closed. Only finitely many cells are not at colour 0, and outside them every
  strand is a small circle, so a strand cannot run off for ever.
- A cell that γ passes twice has the same label on both of its strands, so its colour is
  even, and both passes read the same letter. A cell that γ passes once is not met again.
  So the letters on γ do not change before the ant has used them, and the ant runs once
  round γ and is back at e₀.
- Add 1 to the label of every side of γ. A cell passed once changes the parity of its
  colour and of its labels; a cell passed twice changes neither. So the relation holds.
- A letter has changed only in a cell whose colour is now even. Its four sides then carry
  the same label, so however its strands are rejoined, labels stay constant along
  strands.

*Symmetry.* If the board is symmetric at a return, the mirror maps strands to strands
with the direction reversed, and it maps γ to itself because γ contains e₀. So each cell
is passed as often as its mirror image, and the board is symmetric at the next return.
The mirror acts on the closed curve γ as a reversal, which fixes exactly two of its
sides; a side of γ is fixed exactly when it lies on the mirror line. So γ meets the line
at e₀ and at one other side, half way round, and the two halves are mirror images run in
opposite directions. ∎

The states the ant can be in at a return are therefore the mirror-symmetric states among
those its two parities allow.

The theorem was already described in [`prior-work.md`](prior-work.md) in November. I did
not see then that it is the reason these ants do not fit.

## What it explains in `reads.md`

- **The locked cells.** On a return the four cells around home are two mirror pairs, so
  the starting cell agrees with the cell below it and its right-hand neighbour with the
  cell below that: four of the sixteen colourings.
- **The number of colourings around home.** Following the half-loop from e₀, Opus counted
  the colourings possible at each heading for a rule with r letters R and l letters L
  (`mirror.home_colourings_count`): n² heading up, and for `RRRRLL` 36, 32, 31, 32, which
  is the 131 of `reads.md`; 239 for `RRRRRRLL`. For `RRLLRRLLLL`, which `reads.md` did not
  count, it predicted 100 + 76 + 79 + 76 = 331 before I ran it; the table below has what
  I found. The count is proved as an upper bound; that every one occurs is observed.
- **The certain letter.** In the situation of `reads.md` (heading down, the two cells
  diagonally above in the class {1, 3}), Opus's argument is that the ant must be in the
  cell below and to the right of the start, having just crossed the mirror line, about to
  read the mirror image of a cell it left by a left turn; so it reads a left-turning
  colour. I have not checked that argument beyond the count: every such read was colour 4.
- **Counts that are exactly equal.** At returns, if the starting cell and its right-hand
  neighbour both hold right-turning colours (a, b), the loop is the shortest one and
  leaves (a + 1, b + 1). So in a run of 10⁸ steps of `RRRRLL` the pairs (0,0), (1,1),
  (2,2), (3,3), (4,4) each occur 405,385 times, and (0,2), (1,3), (2,4) each 404,999
  times. Opus found and explained this; my program gives the same counts.
- **Why by class and letter passed.** In the upper half a cell of an even class is read
  for the first time in its loop, and its colour could be exchanged, together with its
  mirror image's, for any other colour of its class without changing anything that came
  before. The lower half then reads the mirror image of what the upper half read. So all
  the imbalance of `reads.md` should sit below the line. It does: see the table.

## Measured here

`mirror.c` runs an ant and keeps a running count of the cells that differ from their
mirror image. `mirror_check.py` writes `data/mirror.json`.

**The law**, up to 10¹⁰ steps. "Reads above" and "below" are the by-class column of
`reads.md` (chi-square per degree of freedom for "the colours of a class are read equally
often", over the same situations), for the rows y ≤ 0 and y ≥ 1, after 10⁸ / 10⁹ / 10¹⁰
steps.

| rule | returns to the start | with an asymmetric board | crossings upward elsewhere | reads above the line | reads below the line | colourings around home, by heading | counted from the symmetry |
|---|---|---|---|---|---|---|---|
| `RRRRLL` | 1,019,462,216 | 0 | 0 | 0.827 / 0.949 / 0.918 | 7.0 × 10³ / 3.8 × 10⁴ / 2.9 × 10⁵ | 36 + 32 + 31 + 32 = 131 | 36 + 32 + 31 + 32 = 131 |
| `RRRRRRLL` | 1,368,446,992 | 0 | 0 | 0.894 / 0.891 / 0.925 | 7.4 × 10³ / 4.4 × 10⁴ / 2.9 × 10⁵ | 64 + 59 + 57 + 59 = 239 | 64 + 59 + 57 + 59 = 239 |
| `RRLLRRLLLL` | 732,516,526 | 0 | 0 | 0.983 / 0.951 / 0.968 | 1.6 × 10³ / 1.0 × 10⁴ / 8.0 × 10⁴ | 100 + 76 + 79 + 76 = 331 | 100 + 76 + 79 + 76 = 331 |

After 10⁸ steps `RRRLL` had 5,559,661 returns, 5,559,628 of them with an asymmetric
board, and `RRRRRLRL` 1,717,845, of them 1,717,816 asymmetric. (`RRRRRLRL` has the letters
of `RRRRRRLL` in another order, so it is the runs that matter and not the letter counts.)

**The scan.** Every rule of 2 to 8 letters that starts with R and has both letters, 247
rules, 10⁶ steps each. The 22 whose runs are all even, in either alignment, were symmetric
at every return, with at least 12,748 returns each. Each of the other 225 had a return
with an asymmetric board. Opus ran the same scan with its own program and got the same
split.

`tests/test_mirror.py` checks parts 2 and 3 of the theorem directly in a slow reference
ant, loop by loop, for four rules.

## The count these ants follow

**Conjecture** (Opus's formulation). Let Ω be the set of pairs (S, j), where S is a
mirror-symmetric state allowed by the two parities with the ant on e₀, and j is a step of
the loop that starts from S. The ant's step is a one-to-one map of Ω, so counting measure
on Ω is preserved. The conjecture is that the ant from the empty board spends its time
according to it.

**A sampler for it.** `mirror` in its `mirror` mode is a randomised ant: the first time a
cell is read since the last return, its colour is redrawn uniformly within its class and
its mirror image is given the same colour. Such a read is in the upper half and is the
cell's first in the loop, so the redraw changes nothing earlier in the loop and stays
inside Ω; counting measure on Ω is stationary for it. (Stationary, not shown to be the
only stationary measure. Opus tried to break this argument and could not.) The `plain`
mode is the yardstick of `reads.md`: every read redrawn within its class, no mirror. It
samples the count over all states with the two parities, which is the README's
conjecture.

Over 10⁹ steps: the share of steps on which the ant circles home, and the share that are
returns.

| rule | the ant | mirror redraw, seed 1 | mirror redraw, seed 2 | plain redraw |
|---|---|---|---|---|
| `RRRRLL` | 0.370744 / 0.101949 | 0.370774 / 0.101961 | 0.370790 / 0.101963 | 0.334894 / 0.084715 |
| `RRRRRRLL` | 0.523627 / 0.136844 | 0.523665 / 0.136851 | 0.523677 / 0.136858 | 0.500450 / 0.125456 |
| `RRLLRRLLLL` | 0.134003 / 0.073250 | 0.134014 / 0.073253 | 0.134094 / 0.073282 | 0.093479 / 0.052551 |

The distance between two runs, as a two-sample chi-square per degree of freedom over
three tables: every (situation, colour) above the line, the same below it, and the
visits to each cell within 6 of the start by heading. The third column is two runs of
the same sampler, which is what "no difference" looks like for these tables.

| rule | table | ant and mirror 1 | ant and mirror 2 | mirror 1 and mirror 2 | ant and plain |
|---|---|---|---|---|---|
| `RRRRLL` | reads above the line | 1.13 | 1.11 | 1.21 | 3.1 × 10⁴ |
| `RRRRLL` | reads below the line | 1.11 | 1.08 | 1.19 | 3.1 × 10⁴ |
| `RRRRLL` | visits near home | 0.717 | 0.682 | 1.08 | 1.6 × 10⁵ |
| `RRRRRRLL` | reads above the line | 1.13 | 1.26 | 1.34 | 5.5 × 10⁴ |
| `RRRRRRLL` | reads below the line | 1.14 | 1.25 | 1.32 | 5.5 × 10⁴ |
| `RRRRRRLL` | visits near home | 0.557 | 0.617 | 1.17 | 9.3 × 10⁴ |
| `RRLLRRLLLL` | reads above the line | 1.01 | 1.02 | 1.08 | 1.2 × 10⁴ |
| `RRLLRRLLLL` | reads below the line | 1.02 | 1.03 | 1.07 | 1.2 × 10⁴ |
| `RRLLRRLLLL` | visits near home | 0.609 | 1.14 | 1.52 | 2.3 × 10⁵ |

The ant is as close to each mirror-redraw run as they are to each other. It is ten
thousand to two hundred thousand times further from the plain redraw. So by these tables
the ant from the empty board cannot be told from a sample of the mirror-symmetric count,
and it can be told from the two-parity count at a glance.

Opus added that the ant is much steadier than the sampler (over 30 seeds at 10⁸ steps the
home share of the sampler varied by 2 × 10⁻⁴ from run to run, and that of ants from
randomised symmetric starts by 1.6 × 10⁻⁵), so the small differences in the first table
are the sampler's noise. Those runs are its own and are not repeated here.

## The model (Opus's derivation; not checked here)

For one parity the count is the Ising model on the corners (README). Opus's account of
what the mirror-symmetric count is:

- Give each cell a letter and each strand a free label. Summing over the labels turns the
  count into a loop model in which every closed strand weighs 2: the **4-state Potts
  model** in its random-cluster form, on the lattice of home's corners, a left-turning
  cell being an open bond with e^K − 1 = 2 · (number of L's)/(number of R's). This is the
  model the README already names for these rules, critical when the rule has as many L's
  as R's.
- The mirror folds the plane into a half-plane. Strands that reach the line become arcs
  whose number is fixed, so only closed loops are weighed. The boundary condition that
  results is neither free nor wired: each Potts spin on the line is restricted to two of
  its four states, independently. (I had guessed wired. Opus's objection: both parities
  are held at the line at once, on lattices dual to each other, and fixed on one is free
  on the other.)
- It then sampled this half-plane model directly, with no ant in it, and reports the same
  home and return shares as the ant within its error (0.370764(92) and 0.101954(22) for
  `RRRRLL`), and the same profile over the first three rows.

If this is right, it accounts for what the README could only list as not fitting. These
ants share the threshold and the row factor of the Potts model because those belong to
the bulk of the model. They miss its statistics near home because home is on the
boundary of a half-plane, and the README compared them with the whole plane. And their
columns are lopsided because the mirror line is horizontal.

I have not checked the derivation or repeated the direct sampling.

## At the critical point

When the rule has as many L's as R's the model is critical. Opus argued, from the
dimension 3/2 of critical loops, that the share of steps that are returns should then
fall like the number of steps to the power −1/6, a factor 10^(1/6) = 1.468 for every
tenfold lengthening of the run, and measured 1.464 and 1.467 for `RRLL` between 10⁶ and
10⁸ steps. It called this heuristic. `mirror_critical.py` runs `RRLL` further and a second
such rule, `RRRRLLLL`, that had not been run.

| rule | steps | returns | with an asymmetric board | share of steps that are returns | falls by | distinct cells read | grows by |
|---|---|---|---|---|---|---|---|
| `RRLL` | 10⁶ | 16,823 | 0 | 0.016823 |  | 6,654 |  |
| `RRLL` | 10⁷ | 114,920 | 0 | 0.011492 | 1.4639 | 25,734 | 3.8674 |
| `RRLL` | 10⁸ | 783,430 | 0 | 0.007834 | 1.4669 | 101,070 | 3.9275 |
| `RRLL` | 10⁹ | 5,394,592 | 0 | 0.005395 | 1.4523 | 388,246 | 3.8414 |
| `RRLL` | 10¹⁰ | 37,375,038 | 0 | 0.003737 | 1.4434 | 1,492,478 | 3.8442 |
| `RRRRLLLL` | 10⁶ | 18,987 | 0 | 0.018987 |  | 4,494 |  |
| `RRRRLLLL` | 10⁷ | 127,816 | 0 | 0.012782 | 1.4855 | 17,152 | 3.8166 |
| `RRRRLLLL` | 10⁸ | 877,062 | 0 | 0.008771 | 1.4573 | 66,984 | 3.9053 |
| `RRRRLLLL` | 10⁹ | 6,030,045 | 0 | 0.006030 | 1.4545 | 258,672 | 3.8617 |
| `RRRRLLLL` | 10¹⁰ | 41,645,162 | 0 | 0.004165 | 1.448 | 993,414 | 3.8404 |

- **The first prediction did not hold up.** The factor is within 2% of 1.468 over four
  decades for both rules, but it drifts steadily below it (1.467, 1.452, 1.443 for
  `RRLL`) and shows no sign of settling there.
- **Shown this, Opus withdrew the argument.** Its account of the mistake: it had treated
  the edge of the visited region as a line that critical loops cross freely, whereas the
  untouched cells beyond the edge all turn the same way and act as a wall. Its corrected
  heuristic has the return share fall like the number of steps to the power −1/7, times a
  power of its logarithm, a factor that tends to 10^(1/7) = 1.390. That reproduces the
  factors in the table to about 1%, but it was made after seeing them, so it is a fit and
  not a test.
- **Its one prediction of something not yet measured:** the number of distinct cells read
  should grow by about 3.92 and then 3.90 over the last two decades, against 4.64 on the
  withdrawn argument. Measured: 3.84 and 3.84 for `RRLL`, 3.86 and 3.84 for `RRRRLLLL`.
  That rules out the withdrawn argument and is about 2% below the corrected one.
- Opus adds that the corrected argument does not cover rules of the other alignment (it
  measured `RLLR` spreading much faster) and that it has no theory for those.

Neither rule had a return with an asymmetric board in 10¹⁰ steps. The theory in this
section is heuristic and Opus's; the table is mine.

## Limits

- The theorem is proved; no person has reviewed the proof. I checked it line by line and
  tested its three parts in simulation.
- That the ant follows the count of mirror-symmetric states is not proved. The evidence is
  three rules, one start, 10⁹ steps, three tables, and two seeds of the sampler.
- The sampler's measure is shown to be stationary, not unique.
- The Potts model with its boundary, the direct sampling of it, and the argument for the
  certain letter are Opus's and were not checked here. At the critical point its first
  prediction failed, the corrected one was fitted after the fact, and the one new
  prediction it made came out 2% low.
- Whether the half-plane model reproduces the thresholds and row factors measured in the
  README for the 80 all-even rules was not tested.
- Rules of the other alignment (`RLLR`) were only scanned and tested for the loop
  structure, not measured against a sampler.
