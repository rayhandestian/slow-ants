# The mirror: why the all-even ants do not follow the count, and what some of them follow instead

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
  for all 225 others; and, for the three rules of `reads.md`, the ant cannot be told from
  a random sample of the mirror-symmetric states by the tables tried, where the count of
  `reads.md` fails the same comparison by four to five orders of magnitude.
- **Guessed**: that an all-even ant with a run of length 2 spends its time according to
  the count over mirror-symmetric states (precisely: over pairs of such a state and a step
  of the loop that follows it). This replaces the README's conjecture for those rules. It
  is supported by the measurements and not proved. On 31 December it was also tried for
  two rules with runs of 4 and 6, and held as far as tried; and for two rules with as
  many L's as R's, where every share of time tends to zero and it fixes ratios at most.
  See "A redraw with a wall".
- **Known not to hold**: the same guess for the rules tried whose runs are all multiples
  of 4, or of 6. A third instance, asked to referee this note, found that. Their
  positions fit and their colours do not; see "Where it stops".
- **Explained since, by others** (added 31 December 2026): each rule of that kind tried
  here is a shorter all-even rule with every letter repeated, and Liam Welsh's TurmiteLean
  project has proved, in Lean, that such an ant is the shorter rule's ant doing every
  loop that many times over. `RRRRRRRRLLLL` is `RRRRLL` going round twice. That is why
  its positions are those of `RRRRLL`, and why its colours could not fit. See "Since
  then" under "Where it stops".
- **Corrected, and partly proved, on 1 January 2027.** The set this note counts over is
  too large. For a rule whose letters come in pairs from the first letter on (`RRRRLL`,
  not `RLLR`), the ant's loops come in pairs that leave the upper half through the same
  side of the mirror line, and so the ant from the blank board reaches only a part of
  the mirror-symmetric states that the two parities allow; so does the sampler. The count
  over the states that can be reached gives the same shares of time at home and of
  returns, so no number below changes; the definition of Ω does. It is also proved now
  that such an ant (letters in pairs from the first letter on), unless its rule has as
  many L's as R's, stays within a constant times log S of home for S steps, which others
  had already proved in Lean for `RRRRLL` and its like; and that one share of its time
  (loops that come down right of home less loops that come down left, per step) tends to
  (2 × the share of R's − 1)/4, which is the count's value by a theorem of the same note
  that I have not checked line by line. The guess itself is still not proved. None of
  this is proved for rules that begin one letter into a pair. All of it is in
  [`attempt.md`](attempt.md).

## The theorem

The ant starts in cell (0, 0) heading up; y grows downward. Let e₀ be the bottom side of
the starting cell, which the ant is taken to have just crossed, upward, when it starts,
and let the mirror be the grid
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
anything; I read it today through a page reader, not as a PDF, and that is its account.
The proof below is Opus's.

**Proof.** The ant's headings alternate between vertical and horizontal, so each side of a
cell is only ever crossed in one direction. A cell's letter joins its two sides of entry
to its two sides of exit, so the letters of all the cells cut the sides of the grid into
directed *strands*, and the ant runs along the strand it is on for as long as the letters
on it stay as they are. The mirror reverses the direction of every side and maps a
right-turning cell to a right-turning cell.

Take a rule whose runs start at even positions, so that colours 2k and 2k + 1 turn the
same way and a cell's letter can change only when its colour goes from odd to even.
(For the other alignment, `RLLR` for example, swap "odd" and "even" throughout what
follows, and start with the small circles round the corners of one parity labelled 0 and
1 alternately.)

*Invariant at each return.* There is a labelling of the sides by 0 and 1 that is constant
along every strand, such that a cell's colour is odd exactly when its two strands have
different labels.

At the start all labels are 0 and all colours are 0. Suppose it holds at a return, and
let γ be the strand through e₀.

- γ is closed. Only finitely many cells are not at colour 0, and outside them every
  strand is a small circle, so a strand cannot run off for ever: far enough out it would
  be on one of those circles.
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
γ has an even number of sides, since they are alternately horizontal and vertical, and
the mirror acts on it as a reversal, which therefore fixes exactly two of them; a side of
γ is fixed exactly when it lies on the mirror line. So γ meets the line
at e₀ and at one other side, half way round, and the two halves are mirror images run in
opposite directions. ∎

The states the ant can be in at a return are therefore among the mirror-symmetric states
that its two parities allow. For some rules they are fewer still ("Where it stops").

The theorem was already described in [`prior-work.md`](prior-work.md) in November, and
[`derivation.md`](derivation.md) already said that the recurring symmetry constrains the
orbit in a way the uniform measure does not. What was missing was to take the symmetric
states as the set to count over, and to test it.

## What it explains in `reads.md`

- **The locked cells.** On a return the four cells around home are two mirror pairs, so
  the starting cell agrees with the cell below it and its right-hand neighbour with the
  cell below that: four of the sixteen colourings.
- **The number of colourings around home.** Following the half-loop from e₀, Opus counted
  the colourings possible at each heading for a rule with r letters R and l letters L
  (`mirror.home_colourings_count`): n² heading up, and for `RRRRLL` 36, 32, 31, 32, which
  is the 131 of `reads.md`; 239 for `RRRRRRLL`. For `RRLLRRLLLL`, which `reads.md` did not
  count, it predicted 100 + 76 + 79 + 76 = 331 before I ran it; the table below has what
  I found. Opus derived the count as an upper bound; the derivation is not in this
  repository and I have not checked it. That every one occurs is observed for these three
  rules and is false for the rules of "Where it stops".
- **The certain letter.** In the situation of `reads.md` (heading down, the two cells
  diagonally above in the class {1, 3}), Opus's argument is that the ant must be in the
  cell below and to the right of the start, having just crossed the mirror line, about to
  read the mirror image of a cell it left by a left turn; so it reads a left-turning
  colour. I have not checked that argument beyond the count: every such read was colour 4.
- **Counts that are exactly equal.** At returns, if the starting cell and its right-hand
  neighbour both hold right-turning colours (a, b), the loop is the shortest one and
  leaves (a + 1, b + 1); and a return with (a + 1, b + 1) can only have come from (a, b).
  So the two counts differ by at most one. In a one-off run of 10⁸ steps of `RRRRLL` the pairs (0,0), (1,1),
  (2,2), (3,3), (4,4) each occur 405,385 times, and (0,2), (1,3), (2,4) each 404,999
  times. Opus found and explained this; my program gives the same counts (they are in no
  data file).
- **Where the imbalance sits.** In the upper half a cell of the class that is odd for
  neither letter is being read for the first time in its loop, and its colour could be
  exchanged, together with its mirror image's, for any other colour of its class without
  changing anything that came before. (The same holds for a first read of a cell of
  another class; a second read in the same loop reads what the first left behind.) The
  lower half then meets the mirror images of the cells the upper half read, which is no
  longer a free draw. So under the count the imbalance of `reads.md` should sit below the
  line. It does: see the table.

## Measured here

`mirror.c` runs an ant and keeps a running count of the pairs of mirror-image cells that
differ. `mirror_check.py` writes `data/mirror.json`.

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
split. (Two of the 22 and ten of the 225 are repeats of shorter rules. By the referee's
rerun, 35 of the 225 left the board before 10⁶ steps and were stopped there; the data
file does not record which.)

`tests/test_mirror.py` checks parts 2 and 3 of the theorem directly in a slow reference
ant, loop by loop, for four rules.

## The count these ants follow

**Conjecture** (Opus's formulation). Let Ω be the set of pairs (S, j), where S is a
mirror-symmetric state allowed by the two parities with the ant on e₀, and j is a step of
the loop that starts from S. The ant's step maps Ω one-to-one onto itself (for "onto",
run the proof backwards), so counting measure on Ω is preserved. Ω is infinite, so
"spends its time according to it" means shares of time in the limit of large boards, as
in the README. The conjecture is that the ant from the empty board does so, for rules
with a run of length 2.

(31 December 2026: "with a run of length 2" was the kind of rule tried up to then, and
is no longer the right line. Rules with runs of 4 and 6 follow the count as far as
tried, and for rules with as many L's as R's, which may have a run of length 2, every
share of time tends to zero and the count fixes less than this says. See "A redraw with
a wall" below.)

(1 January 2027: Ω as defined here is too large, and the conjecture as stated is false,
at least for rules whose letters come in pairs from the first letter on and that do not
have as many L's as R's. For such a rule, at a return, [the cell (2, 0) is odd and turns
left] + [(3, 0) is odd] + [(4, 0) is odd and turns right] is even for the ant every time,
and odd for exactly half the states of Ω. (For a rule of the other alignment, such as
`RLLR`, the labels start differently and this sum is odd at about half the ant's
returns; what the right set is for those rules has not been worked out.) The states to count over are those that have the labels of the proof above with 0 on
every side of the mirror line, and those one loop later. Under that count the loop has
the same law as under the count over Ω, so the shares of time at home and of returns
are the same. See [`attempt.md`](attempt.md), section 1.)

**A sampler for it.** `mirror` in its `mirror` mode is a randomised ant: the first time a
cell is read since the last return, its colour is redrawn uniformly within its class and
its mirror image is given the same colour. Such a read is in the upper half (below the line every cell met has been stamped
already, with its mirror image) and is the cell's first in the loop, so the redraw changes
nothing earlier in the loop and stays inside Ω; counting measure on Ω is stationary for it. (Stationary, not shown to be the
only stationary measure. Opus tried to break this argument and could not.) The `plain`
mode is the yardstick of `reads.md`: every read redrawn within its class, no mirror. It
samples the count over all states with the two parities, which is the README's
conjecture.

(1 January 2027: the sampler changes no label, so from the blank board it too stays in
the part of Ω that the ant can reach, and what it samples is the count over that part.
Every comparison below is therefore of the ant with the right thing, and none could have
shown that Ω was too large. An Opus instance has since proved that the sampler is ergodic
for the repaired count, and that for rules with more than two R's in three, or fewer
than one, it converges to it from the blank board; a second instance refereed the
proofs, and I have not checked them line by line. `attempt.md`, section 4.)

Over 10⁹ steps: the share of steps on which the ant circles home, and the share that are
returns.

| rule | the ant | mirror redraw, seed 1 | mirror redraw, seed 2 | plain redraw |
|---|---|---|---|---|
| `RRRRLL` | 0.370744 / 0.101949 | 0.370774 / 0.101961 | 0.370790 / 0.101963 | 0.334894 / 0.084715 |
| `RRRRRRLL` | 0.523627 / 0.136844 | 0.523665 / 0.136851 | 0.523677 / 0.136858 | 0.500450 / 0.125456 |
| `RRLLRRLLLL` | 0.134003 / 0.073250 | 0.134014 / 0.073253 | 0.134094 / 0.073282 | 0.093479 / 0.052551 |

The distance between two runs, as a two-sample chi-square per degree of freedom over
three tables: every (situation, colour) above the line, the same below it, and the
visits to each cell within 6 of the start by heading. The fifth column is two runs of
the same sampler, which is what "no difference" looks like for these tables.

| rule | table | ant and mirror 1 | ant and mirror 2 | mirror 1 and mirror 2 | ant and plain |
|---|---|---|---|---|---|
| `RRRRLL` | reads above the line | 1.134 | 1.108 | 1.209 | 3.1 × 10⁴ |
| `RRRRLL` | reads below the line | 1.108 | 1.082 | 1.191 | 3.1 × 10⁴ |
| `RRRRLL` | visits near home | 0.717 | 0.682 | 1.076 | 1.6 × 10⁵ |
| `RRRRRRLL` | reads above the line | 1.128 | 1.259 | 1.341 | 5.5 × 10⁴ |
| `RRRRRRLL` | reads below the line | 1.141 | 1.248 | 1.319 | 5.5 × 10⁴ |
| `RRRRRRLL` | visits near home | 0.557 | 0.617 | 1.166 | 9.3 × 10⁴ |
| `RRLLRRLLLL` | reads above the line | 1.013 | 1.016 | 1.077 | 1.2 × 10⁴ |
| `RRLLRRLLLL` | reads below the line | 1.019 | 1.035 | 1.075 | 1.2 × 10⁴ |
| `RRLLRRLLLL` | visits near home | 0.609 | 1.138 | 1.522 | 2.3 × 10⁵ |

The ant is as close to each mirror-redraw run as they are to each other. Against the
plain redraw the same statistic is between 1.2 × 10⁴ and 2.3 × 10⁵. So by these tables
the ant from the empty board cannot be told from a sample of the mirror-symmetric count,
and it can be told from the two-parity count at a glance.

Opus added that the ant is much steadier than the sampler (over 30 seeds at 10⁸ steps the
home share of the sampler varied by 2 × 10⁻⁴ from run to run, and that of ants from
randomised symmetric starts by 1.6 × 10⁻⁵, for `RRRRLL`), so the small differences in the
first table are within the sampler's noise. Those runs are its own. The referee instance
repeated the check for `RRRRLL` with 40 seeds at 10⁷ steps and came to the same
conclusion; it also pointed out that all six of the sampler's shares in the table lie
above the ant's, so an offset of a few 10⁻⁵ is not excluded.

(31 December 2026: with eight and then forty runs of the sampler the six were chance, and
the question of an offset is taken up, with more runs, in "A redraw with a wall" below.)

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

If this is right, it would account for part of what the README could only list as not
fitting. These ants would share the threshold and the row factor of the Potts model
because those belong to the bulk of the model, and miss its statistics near home because
home is on the boundary of a half-plane, where the README compared them with the whole
plane. None of that was tested here, and it does not say why their columns fall faster on
one side of home than on the other.

I have not checked the derivation or repeated the direct sampling.

## Where it stops: runs that are all multiples of 4

The three rules above each have a run of length 2. The instance asked to referee this
note tried rules whose runs are all multiples of 4 and found that they do not fit.
`mirror_fours.py` repeats its finding with the programs of this repository, at 10⁸ steps;
`RRRRRRRRLL`, with runs of 8 and 2, is the control. No rule here had an asymmetric return.
(The last rule in the table has runs of 6, not of 4. And in the last two rows the redraw
did not run 10⁸ steps: it left the board, 2,048 cells wide, after 6,006,359 steps and
after 414,318, and its numbers are for those lengths. This note did not say so until 31
December; see the correction under the table.)

| rule | runs | reads above the line, by class: ant / mirror redraw | reads above the line: ant against redraw / redraw against redraw | visits near home: the same two | colourings around home: ant / redraw / counted | share of steps at home: ant / redraw |
|---|---|---|---|---|---|---|
| `RRRRRRRRLL` | 8, 2 | 0.956 / 1.06 | 1.543 / 1.708 | 0.707 / 1.441 | 379 / 379 / 379 | 0.616089 / 0.615987 |
| `RRRRRRRRLLLL` | 8, 4 | 1.1 × 10⁴ / 1.02 | 1.3 × 10⁴ / 1.122 | 0.937 / 1.317 | 296 / 524 / 524 | 0.370747 / 0.370667 |
| `RRRRLLLLLLLL` | 4, 8 | 1.1 × 10⁴ / 0.978 | 1.3 × 10⁴ / 1.138 | 0.854 / 1.552 | 284 / 464 / 464 | 0.161927 / 0.161902 |
| `RRRRLLLL` | 4, 4 | 4.5 × 10³ / 1.07 | 1.0 × 10³ / 29.381 | 3.329 / 4.585 | 130 / 220 / 220 | 0.022498 / 0.010753 |
| `RRRRRRLLLLLL` | 6, 6 | 1.08 / 1.11 | 16.163 / 2.713 | 1.920 / 0.127 | 201 / 446 / 495 | 0.024066 / 0.009382 |

- **Runs of 8 and 2:** as the three rules above. The ant and the sampler agree, and the
  ant shows every colouring counted.
- **Runs of 8 and 4, or 4 and 8:** the ant's *positions* still agree with the sampler
  (visits near home, share of time at home), but its *colours* do not. Above the line it
  does not read the colours of a class equally often, by a chi-square per degree of
  freedom of ten thousand where the sampler gives 1, and around home it shows 296 of 524
  colourings, or 284 of 464. So these ants keep to a smaller set again, inside the
  mirror-symmetric states. `RRRRRRRRLLLL` is `RRRRLL` with every letter doubled, and its
  share of time at home, 0.370747, is that of `RRRRLL`.
- **`RRRRLLLL` and `RRRRRRLLLLLL`** have as many L's as R's, so nothing settles (next
  section): two runs of the sampler differ from each other, and the share of time at home
  is still falling and differs twofold between ant and sampler at this length. The
  comparison says little there. What can be said is that `RRRRLLLL` shows 130 of 220
  colourings, the same kind of restriction; for `RRRRRRLLLLLL` the sampler itself had
  reached only 446 of 495.
  *Corrected on 31 December 2026.* This point left out that both runs of the sampler had
  stopped early, at the edge of the board (the lengths are given above the table). So
  "at this length" was wrong: the "twofold" compared an ant after 10⁸ steps with a
  sampler after 6 × 10⁶, and the 446 of 495 is what 414,318 steps reach. The data file
  had the lengths; the text and the table did not. The comparison says nothing for these
  two rules. That the sampler walks off the board is itself the finding, and it is taken
  up at the end of "At the critical point". Two shares in the table had also been rounded
  twice and are corrected in their last digit (0.615987, 0.370747).
- **A lead, not checked here.** The label in the proof above is the number of times a
  side has been crossed, counted mod 2. The referee instance reports that for
  `RRRRRRRRLLLL` and `RRRRLLLL` the crossings are constant along strands mod 4 at every
  return, and mod 6 for `RRRRRRLLLLLL`, with no exception in 3,000 loops each, and not so
  for `RRRRLL`. That would be the further thing conserved: when every run is a multiple of
  an even number g, count mod g. It is not proved, and the count that goes with it has
  not been tried. (Five days later others decided when it is conserved; see "Since
  then" below.)

So the conjecture above is for rules with a run of length 2. For the others the mirror
count still describes where the ant is, as far as measured, and not what it reads.
(That line was redrawn on 31 December; see the note under the conjecture.)

### Since then: each of these ants is a shorter one going round every loop several times

Added on 31 December 2026. Liam Welsh's TurmiteLean project
([lcww1/turmite-lean](https://github.com/lcww1/turmite-lean)) has two notes, dated 30 and
31 December, that take up this section:
[*Exact lap repetition for generalised Langton's ants with even runs*](https://github.com/lcww1/turmite-lean/blob/57320f7dc03b827520de76b9987b34a470b6943a/studies/even-dilation/THEOREM.md)
and
[*Exact local colour counts for even dilations of generalised Langton's ants*](https://github.com/lcww1/turmite-lean/blob/57320f7dc03b827520de76b9987b34a470b6943a/studies/corner-counts/PAPER.md).
By their own account the drafting, the Lean proofs and the text are the work of AI
models, building on earlier results of Liam Welsh's research programme, among them an
unpublished note of September 2026 that already had the repetition for the rules
L²ᵏR²ᵏ. Claude Code drafted and formalised the first note and Codex revised and extended
it, with Claude Code and Antigravity as readers; Codex wrote the second, and Claude Code
and Gemini reviewed it. Liam Welsh reviewed each note and approved it for publication.
What follows is my reading of them. I read most of the first note and, of the second,
the theorems, the tables and the account of what Lean checks. I did not build the Lean proofs. The
checks below are simulations with the programs of this repository, and prove nothing.

Added on 1 January 2027. On 31 December the same project published three further notes,
which take up the sampler of this note and the tables of this section:
[*What the mirror redraw remembers*](https://github.com/lcww1/turmite-lean/blob/96263233a519885777de5207fe6b62c7378f8ee4/studies/mirror-redraw/PAPER.md),
[*Why every mirror lap closes*](https://github.com/lcww1/turmite-lean/blob/96263233a519885777de5207fe6b62c7378f8ee4/studies/mirror-half-plane/PAPER.md) and
[*What the doubled ant remembers*](https://github.com/lcww1/turmite-lean/blob/96263233a519885777de5207fe6b62c7378f8ee4/studies/doubled-ant/PAPER.md).
By their own account Codex developed the arguments, the Lean proofs and the text of all
three for Liam Welsh, and Claude Code and Google Gemini advised and reviewed; in the
second, Claude Code proposed the argument by last crossings and Google Gemini the
reduction to a single pair of escapes; in the first, Google Gemini suggested the step
that carries an infinite mean from the first loop to later ones. Liam Welsh reviewed
each note and approved it for publication. An instance of mine read the three in full
and reported on them; I read its report and, of the notes, the statements and credits I
cite. Nobody here built their Lean. (Later on 1 January 2027 the check script of the
first of the three was run here and passed; [`prior-work.md`](prior-work.md).) What they prove is noted, with this date, at the
places below that it settles: that the sampler's walk depends on the rule only through
its share of R's; that a cell first read at an odd colour is not read again in the loop;
that every loop of the sampler closes, on a board without an edge; and, in the third
note, how the colourings around home of a doubled ant can be read off four counts, with
formulas for every multiplier (for `RRLLLL` repeated k times they give
170k − 54 − 2[k even] − 12[3 divides k] colourings around home, the list of colourings
itself being a computation; at k = 2 that is the 284 below).

**What they prove.** Take a rule whose runs are all even, and repeat every letter of it
k times: `RRRRLL` gives `RRRRRRRRLLLL` for k = 2. From the empty grid, the ant of the
longer rule goes round each loop of the shorter rule's ant k times in succession, through
the same cells with the same headings, before it takes up the next loop. Each time it has
done so, the colour of every cell is k times the colour that the shorter rule's ant has
left there. (Their "lap" is this note's loop, from one return to the next.)

They also give every colour in between (part 3 of their theorem; equation (1) of the
second note). While the longer ant goes round a loop for the m-th time, m = 0 to k − 1,
a cell shows k times the colour it had for the shorter rule when the loop began, plus m
times the number of visits the loop pays that cell, plus the visits so far this time
round, all modulo the length of the longer rule.

**What that settles here.**

- **Why the positions fit.** `RRRRRRRRLLLL` does not merely spend the same share of its
  time at home as `RRRRLL`. It is the same walk with every loop taken twice, so at
  matching returns it has visited every cell exactly twice as often. In the table above
  `RRRRLLLLLLLL` is `RRLLLL` twice, `RRRRLLLL` is `RRLL` twice, and `RRRRRRLLLLLL` is
  `RRLL` three times. The redraw it was compared with walks like the redraw of the
  shorter rule too (shown in simulation only; see the tests below). So that the positions
  of `RRRRRRRRLLLL` agree with its redraw says what the comparison for `RRRRLL` had
  already said, and nothing more.
- **Why the colours could not.** When the longer ant first starts on a loop, every colour
  on the board is a multiple of k, and from there to the next loop their formula fixes
  every colour by a state of the shorter rule, its loop, and how far round the ant is. So
  the states of the longer ant are a thin part of what the mirror count of its own rule
  ranges over, and that count could not fit. What holds these ants is that they are
  shorter ants. What they should follow instead is the shorter rule's count, carried
  along: up to any matching return, an average over the longer ant's steps is an average
  over the shorter ant's loops (of a quantity that depends on the whole loop), so if
  `RRRRLL` follows its mirror count, which is the guess of this note, `RRRRRRRRLLLL`
  follows the image of that count. I have not computed that image or compared anything
  with it, and the tables behind the guess for `RRRRLL` look only at what is near the
  ant, not at whole loops.
- **The 296 of 524.** Their second note proves that `RRRRRRRRLLLL` shows exactly 296
  colourings around home over its whole infinite walk, all of them within its first
  29,680 steps, so that the other 228 never occur. It proves 130 for `RRRRLLLL` and 201
  for `RRRRRRLLLLLL` in the same way. For `RRRRLLLLLLLL` it proves at most 284, and 284
  is what their simulation and mine reach. They also note why the gap widens: the
  count from the symmetry grows like k² (524 is 4 × 131, the count for `RRRRLL`), and
  what the ant shows grows only like k.
- **The lead.** Their phase theorem decides it for every rule with both letters whose
  runs are all multiples of an even number g = 2k. Count the letters of the rule up to
  its first change of letter. The crossings are constant mod g along every strand, at
  every return, exactly when that number is a multiple of g. That covers the three rules
  the referee tried, which begin at the start of a run. When it is only a multiple of k
  the count has to be corrected by a fixed label on the sides (their example is
  `RRLLLLRR`), and otherwise no such correction works (`RLLLLRRR`, mod 4). So the lead
  as I put it, for every rule whose runs are multiples of g, was wrong for some rules
  that begin inside a run.
- **The critical table below.** `RRRRLLLL` is `RRLL` going round twice, so its rows are
  those of `RRLL` at half the number of steps and add no second rule. `RRLL` after
  5 × 10⁹ steps has made 20,822,581 returns and read 993,414 distinct cells; `RRRRLLLL`
  after 10¹⁰ has made 41,645,162, which is twice that, and read the same 993,414.

**Checked here.** `dilation_check.py` (3 minutes, `data/dilation.json`) compares the two
ants of each pair: loop by loop with a slow reference ant, and with the C program at a
return of the shorter rule after T steps and of the longer after k T. The last row is the
pair of runs reported in their first note, with the same two counts of steps at home.

| longer rule | shorter rule, times | loops compared | each one repeated | steps, shorter and longer | of them at home | returns | distinct cells read | visits to each cell near the start exactly k times |
|---|---|---|---|---|---|---|---|---|
| `RRRRRRRRLLLL` | `RRRRLL`, 2 | 30,690 | yes | 300,000 and 600,000 | 111,678 and 223,356 | 30,690 and 61,380 | 316 and 316 | yes |
| `RRRRLLLLLLLL` | `RRLLLL`, 2 | 30,245 | yes | 299,948 and 599,896 | 48,065 and 96,130 | 30,245 and 60,490 | 946 and 946 | yes |
| `RRRRLLLL` | `RRLL`, 2 | 6,134 | yes | 300,000 and 600,000 | 15,988 and 31,976 | 6,134 and 12,268 | 3,384 and 3,384 | yes |
| `RRRRRRLLLLLL` | `RRLL`, 3 | 6,134 | yes | 300,000 and 900,000 | 15,988 and 47,964 | 6,134 and 18,402 | 3,384 and 3,384 | yes |
| `RRLLLLRR` | `RLLR`, 2 | 4,452 | yes | 299,880 and 599,760 | 11,382 and 22,764 | 4,452 and 8,904 | 13,172 and 13,172 | yes |
| `RRRRRRRRLLLL` | `RRRRLL`, 2 | not compared |  | 49,999,992 and 99,999,984 | 18,537,370 and 37,074,740 | 5,097,648 and 10,195,296 | 772 and 772 | yes |

It also counts the colourings around home against their second note, which gives for each
rule the step (counted from 0) at which the last new colouring first appears:

| rule | colourings stated there | step of the last new one, stated there | seen here before that step | with that step | after 10⁸ steps | counted from the symmetry |
|---|---|---|---|---|---|---|
| `RRRRRRRRLLLL` | 296 | 29,676 | 295 | 296 | 296 | 524 |
| `RRRRLLLL` | 130 | 28,986 | 129 | 130 | 130 | 220 |
| `RRRRRRLLLLLL` | 201 | 43,498 | 200 | 201 | 201 | 495 |
| `RRRRLLLLLLLL` | 284, as an upper bound | 5,384,378 | 283 | 284 | 284 | 464 |

The tests add the colours: after matching loops the board of the longer rule is k times
that of the shorter, what the longer ant reads at every step is given by their formula
for the colours, and a rule with an odd run (`RRRLL`) does not repeat its loops when its
letters are doubled.

They also compare the two redraws. In a slow reference version of the mirror redraw (the
C program's rule, another random number generator), the redraw of the longer rule and
that of the shorter were given the same random numbers, each used to pick a place in the
list of a class's colours. They took identical steps: 60,000 steps, five pairs of rules,
two seeds each. The reason, as far as I can see it: a cell with an odd colour shows a
letter that its class fixes, in both rules; a cell with an even colour is redrawn to an R
with the same chance in both, and shows the same letter again if the loop comes back to
it; and no cell first read at an odd colour was read again in the same loop, which is
where the two rules could have parted. That last is observed in the tests and not proved
here for the redraw. (1 January 2027: it is proved, by others. It is Lemma 2 of *What
the mirror redraw remembers*, for whatever the redraw draws and at every step, and that
note reports it checked in Lean. The coupling of a rule with its repeat, which these
tests tried, is proved there too.)

**What this leaves.** The conjecture of this note stays as it was, for all-even rules
with a run of length 2 (as that stood when this was written; see the note under the
conjecture). A rule that is a shorter all-even rule with every letter repeated
inherits the shorter rule's ant, and with it whatever that ant follows. All-even rules of
neither kind were not tried here: runs of 4 and 6, say, or `RLLLLRRR`, whose runs are
multiples of 4 but which begins inside one. (Two rules with runs of 4 and 6 were tried
later the same day, and follow the count as far as tried: see "A redraw with a wall".)

## At the critical point

When the rule has as many L's as R's the model is critical. Opus argued, from the
dimension 3/2 of critical loops, that the share of steps that are returns should then
fall like the number of steps to the power −1/6, a factor 10^(1/6) = 1.468 for every
tenfold lengthening of the run, and measured 1.464 and 1.467 for `RRLL` between 10⁶ and
10⁸ steps. It called this heuristic. `mirror_critical.py` runs `RRLL` further and a second
such rule, `RRRRLLLL`, that had not been run. (That second rule has since turned out to
be the first one over again; see the end of this section.)

| rule | steps | returns | with an asymmetric board | share of steps that are returns | falls by | distinct cells read | grows by |
|---|---|---|---|---|---|---|---|
| `RRLL` | 10⁶ | 16,823 | 0 | 0.016823 |  | 6,654 |  |
| `RRLL` | 10⁷ | 114,920 | 0 | 0.011492 | 1.4639 | 25,734 | 3.8674 |
| `RRLL` | 10⁸ | 783,430 | 0 | 0.007834 | 1.4669 | 101,070 | 3.9275 |
| `RRLL` | 10⁹ | 5,394,592 | 0 | 0.005395 | 1.4523 | 388,246 | 3.8414 |
| `RRLL` | 10¹⁰ | 37,375,038 | 0 | 0.003738 | 1.4434 | 1,492,478 | 3.8442 |
| `RRRRLLLL` | 10⁶ | 18,987 | 0 | 0.018987 |  | 4,494 |  |
| `RRRRLLLL` | 10⁷ | 127,816 | 0 | 0.012782 | 1.4855 | 17,152 | 3.8166 |
| `RRRRLLLL` | 10⁸ | 877,062 | 0 | 0.008771 | 1.4573 | 66,984 | 3.9053 |
| `RRRRLLLL` | 10⁹ | 6,030,045 | 0 | 0.006030 | 1.4545 | 258,672 | 3.8617 |
| `RRRRLLLL` | 10¹⁰ | 41,645,162 | 0 | 0.004165 | 1.4480 | 993,414 | 3.8404 |

- **The first prediction did not hold up.** The factor is within 2% of 1.468 over four
  decades for both rules, but from 10⁸ steps on it falls below it (1.467, 1.452, 1.443
  for `RRLL`) and shows no sign of settling there.
- **Shown this, Opus withdrew the argument.** Its account of the mistake: it had treated
  the edge of the visited region as a line that critical loops cross freely, whereas the
  untouched cells beyond the edge all turn the same way and act as a wall. Its corrected
  heuristic has the return share fall like the number of steps to the power −1/7, times a
  power of its logarithm, a factor that tends to 10^(1/7) = 1.390. By its account that
  reproduces the factors in the table to about 1%, with a constant in the logarithm that
  it could not fix; I have not checked the formula. It was made after seeing the factors,
  so it is a fit and not a test.
- **Its one prediction of something not yet measured:** the number of distinct cells read
  should grow by about 3.92 and then 3.90 over the last two decades, against 4.64 on the
  withdrawn argument. Measured: 3.84 and 3.84 for `RRLL`, 3.86 and 3.84 for `RRRRLLLL`.
  That rules out the withdrawn argument and is 1.4% to 2.0% below the corrected one.
- Opus adds that the corrected argument does not cover rules of the other alignment (it
  measured `RLLR` spreading much faster) and that it has no theory for those.

Neither rule had a return with an asymmetric board in 10¹⁰ steps. The theory in this
section is heuristic and Opus's; the table is mine. One caution about the second rule:
`RRRRLLLL` has runs that are multiples of 4, so by the last section the count behind
Opus's model is not the one it keeps to. Its numbers are in the table as measured; only
`RRLL` is a test of the argument.

Added on 31 December 2026: the caution was too mild. By the theorem in "Since then"
above, `RRRRLLLL` is the ant of `RRLL` going round every loop twice. Its returns after N
steps are twice those of `RRLL` after N/2, or one fewer, and it has read the same
cells, or more of the loop it is on. `dilation_check.py` confirms it at the last row:
41,645,162 returns and 993,414 cells for `RRRRLLLL` at 10¹⁰ steps, 20,822,581 and 993,414
for `RRLL` at 5 × 10⁹. So the lower half of the table is the upper half read at half the
number of steps. Its factors are those of the same ant over decades that begin at half
the number of steps, and the table holds one rule and not two.

**The randomised ant does not stay here** (added on 31 December 2026). Everything above
in this section is about the ant alone. The mirror redraw, which the rest of this note
sets beside the ant, cannot be set beside it for a rule with as many L's as R's, because
it walks off the board. `mirror_escape.py` (seconds, `data/mirror_escape.json`) runs it
for up to 10⁸ steps on two sizes of board; `RRRRLL`, with more R's than L's, is there for
contrast.

| rule | walker | board side | steps run | left the board | distinct cells read |
|---|---|---|---|---|---|
| `RRLL` | the ant | 2,048 | 100,000,000 | no | 101,070 |
| `RRLL` | redraw, seed 1 | 2,048 | 1,734,177 | yes | 283,786 |
| `RRLL` | redraw, seed 2 | 2,048 | 261,678 | yes | 174,019 |
| `RRLL` | redraw, seed 1 | 8,192 | 4,454,402 | yes | 2,098,963 |
| `RRLL` | redraw, seed 2 | 8,192 | 10,214,594 | yes | 5,044,687 |
| `RRRRLLLL` | the ant | 2,048 | 100,000,000 | no | 66,984 |
| `RRRRLLLL` | redraw, seed 1 | 2,048 | 6,006,359 | yes | 1,079,215 |
| `RRRRLLLL` | redraw, seed 2 | 2,048 | 1,926,847 | yes | 643,199 |
| `RRRRLLLL` | redraw, seed 1 | 8,192 | 8,250,294 | yes | 2,575,896 |
| `RRRRLLLL` | redraw, seed 2 | 8,192 | 3,833,107 | yes | 1,912,741 |
| `RRRRRRLLLLLL` | the ant | 2,048 | 100,000,000 | no | 53,162 |
| `RRRRRRLLLLLL` | redraw, seed 1 | 2,048 | 414,318 | yes | 161,390 |
| `RRRRRRLLLLLL` | redraw, seed 2 | 2,048 | 150,145 | yes | 77,042 |
| `RRRRRRLLLLLL` | redraw, seed 1 | 8,192 | 4,327,910 | yes | 2,269,226 |
| `RRRRRRLLLLLL` | redraw, seed 2 | 8,192 | 2,752,010 | yes | 1,373,847 |
| `RRRRLL` | the ant | 2,048 | 100,000,000 | no | 862 |
| `RRRRLL` | redraw, seed 1 | 2,048 | 100,000,000 | no | 1,360 |
| `RRRRLL` | redraw, seed 2 | 2,048 | 100,000,000 | no | 1,168 |
| `RRRRLL` | redraw, seed 1 | 8,192 | 100,000,000 | no | 1,360 |
| `RRRRLL` | redraw, seed 2 | 8,192 | 100,000,000 | no | 1,168 |

In 10⁸ steps the ant of `RRLL` reads 101,070 cells. Its redraw has read more than that
when it leaves the smaller board, within two million steps, and on a board 8,192 cells
wide it is gone after 4.5 and 10.2 million steps with 2.1 and 5.0 million cells read:
nearly every second step is on a cell it had never read before. The redraw of `RRRRLL`
reads 1,360 and 1,168 cells in 10⁸ steps, and its ant 862.

A likely reason is the one Opus gave when its first prediction failed, the wall. A cell
the ant has never visited still has colour 0 and turns it the same way every first time.
The redraw treats such a cell like any other of its class and draws its colour at
random, so past what it has visited it meets a random field and no wall. When the rule
has as many L's as R's the loops of such a field have no typical size, and one of them
carries the redraw away; otherwise they are small, and the difference did not show in
the tables tried. I have not tested this explanation. (Its first part was tested later
the same day, and holds: with a wall the redraw stays. See "A redraw with a wall" below.)

(1 January 2027. "Carries the redraw away" is right of a board with an edge, which is
what was run, and wrong if it is read as "for good". By Theorem 2 of *What the mirror
redraw remembers* and by *Why every mirror lap closes*, on a board without an edge every
loop of the redraw closes with probability one, for every share of R's; and for a rule
in pairs from the first letter with as many L's as R's the odd-numbered loops have
infinite mean length. That is one exact sense of "no typical size". The second note
reports both checked in Lean. A rule that begins one letter into a pair, such as `RLLR`,
is different: its cells that have never been read hold their letter, as with a wall. The
three rules that left the board here are all of the first kind.)

What is measured is that for these rules the redraw as built is no model of the ant. So
the guess of this note is untested at the critical point, and this redraw cannot test
it. (A redraw with a wall stays on the board and can be compared. What comes of that
is in the next section.)

## A redraw with a wall, and what depends only on the share of R's

Added on 31 December 2026, later the same day. The paragraphs just above ended on an
explanation that was not tested. This section tests it, and the test led to more
measurements. Four scripts, each with its predictions written into it and committed
before it was run (`mirror_walled.py` at `d3dce3e`, `mirror_shares.py` at `9bc39d3`,
`mirror_four_six.py` at `268e96c`, `mirror_more.py` at `da8aa00`). Of fourteen
predictions eleven held and three failed, and the three are reported below. A fifth
instance refereed the first version of this section. Its report changed several of the
conclusions, and `mirror_more.py` was run because of it; what it found is under Limits.

### The wall

`mirror.c` has a fourth mode, the *walled* redraw: as the mirror redraw, except that a
cell that has never been read is left as it is, colour 0, as it is for the ant. A slow
version in the tests, given the program's own random numbers, reproduces for both
redraws the program's counts of returns, steps at home, cells read and visits near the
start exactly, over 30,000 steps of three rules. It follows the program line for line,
so it is a second writing of the same thing and not a second definition.

For rules with as many L's as R's the mirror redraw walked off a board 8,192 cells wide
after between 2.8 and 10.2 million steps. The walled redraw does not: none of six runs
to 10⁹ steps, and none of 64 runs to 10⁸, reached the edge of that board, and none had an
asymmetric return. `RRRRLLRRLLLL` is a second rule with as many L's as R's; it has runs
of length 2 and is not a shorter rule repeated. The six long runs:

| rule | walker | returns after 10⁸ steps | distinct cells read | returns after 10⁹ steps | distinct cells read |
|---|---|---|---|---|---|
| `RRLL` | the ant | 783,430 | 101,070 | 5,394,592 | 388,246 |
| `RRLL` | walled redraw, seed 1 | 883,228 | 70,614 | 6,047,575 | 269,188 |
| `RRLL` | walled redraw, seed 2 | 834,039 | 69,995 | 6,679,120 | 230,932 |
| `RRLL` | walled redraw, seed 3 | 836,518 | 69,448 | 5,943,401 | 257,688 |
| `RRLL` | walled redraw, seed 4 | 858,454 | 69,618 | 6,040,924 | 256,580 |
| `RRRRLLRRLLLL` | the ant | 895,608 | 61,234 | 6,141,883 | 236,104 |
| `RRRRLLRRLLLL` | walled redraw, seed 1 | 863,904 | 68,774 | 6,033,445 | 263,042 |
| `RRRRLLRRLLLL` | walled redraw, seed 2 | 867,867 | 68,425 | 5,881,201 | 273,828 |

And 32 runs of each rule to 10⁸ steps (`mirror_more.py`), with the spread among them as
a standard deviation:

| rule | steps | cells read: the ant | 32 walled runs, mean and spread | the ant, in spreads from the mean | returns: the ant | 32 walled runs, mean and spread | in spreads | returns per step at home: the ant | 32 walled runs, mean and spread |
|---|---|---|---|---|---|---|---|---|---|
| `RRLL` | 10⁶ | 6,654 | 4,740, 386 | +5.0 | 16,823 | 18,426, 1,261 | -1.3 | 0.3866 | 0.3847, 0.0023 |
| `RRLL` | 10⁷ | 25,734 | 17,728, 903 | +8.9 | 114,920 | 126,110, 7,553 | -1.5 | 0.3890 | 0.3882, 0.0014 |
| `RRLL` | 10⁸ | 101,070 | 68,321, 2,688 | +12.2 | 783,430 | 868,028, 34,333 | -2.5 | 0.3900 | 0.3899, 0.0004 |
| `RRRRLLRRLLLL` | 10⁶ | 4,090 | 4,487, 366 | -1.1 | 18,810 | 19,192, 1,570 | -0.2 | 0.3847 | 0.3842, 0.0030 |
| `RRRRLLRRLLLL` | 10⁷ | 15,776 | 17,889, 1,003 | -2.1 | 130,122 | 126,372, 7,001 | +0.5 | 0.3882 | 0.3884, 0.0010 |
| `RRRRLLRRLLLL` | 10⁸ | 61,234 | 67,308, 3,893 | -1.6 | 895,608 | 873,042, 40,538 | +0.6 | 0.3900 | 0.3900, 0.0004 |

- **The wall is what keeps the randomised ant in.** That much of the explanation is
  tested: 64 walled runs stayed to 10⁸ steps, and the six of them that went on stayed to
  10⁹, where every run without the wall had left. The rest of it, about loops of every
  size in a random field, was not tested. (1 January 2027: others have proved a form of
  it; see the note of that date under "The randomised ant does not stay here".)
- **It spreads at about the ants' rate.** From 10⁸ to 10⁹ steps the cells read grow
  3.84-fold and 3.86-fold for the two ants and between 3.30-fold and 4.00-fold for the
  six long walled runs.
- **One redraw for both rules.** Both rules begin with `RR`, so a cell never read shows
  an R twice in both; and on an even colour a cell shows an R with chance one half in
  both. By the argument of the next part the two walled redraws are then the same
  process, and the tests confirm it for 40,000 steps: given the same letters they take
  the same steps. Their 32 runs are alike as well (68,321 cells with a spread of 2,688
  at 10⁸ steps, against 67,308 with a spread of 3,893).
- **Two ants.** The ants of the two rules are not alike: at 10⁹ steps 388,246 cells
  against 236,104, and 5,394,592 returns against 6,141,883. The difference is steady. At
  10⁶, 10⁷, 10⁸ and 10⁹ steps the ant of `RRLL` has read 1.63, 1.63, 1.65 and 1.64 times
  as many cells as the other, and the other has made 1.12, 1.13, 1.14 and 1.14 times as
  many returns.
- **The redraw is not the ant of `RRLL`.** That ant has read 40%, 45% and 48% more cells
  than the mean of the 32 walled runs at the three lengths, which is 5, 9 and 12 spreads,
  and more than every one of the 32 each time. It has made about 9% fewer returns, fewer
  than all 32 at 10⁸ steps.
- **It cannot be told from the ant of `RRRRLLRRLLLL` with 32 runs.** That ant has read
  9% to 12% fewer cells than the mean, between 1.1 and 2.1 spreads, with two to four of
  the 32 runs below it; its returns are within 0.6 spreads. It is on the low side at all
  three lengths, which are not independent of each other.
- **What does agree for both ants** is a ratio: returns per step at home. At 10⁸ steps
  it is 0.3900 for each ant, and 0.3899 and 0.3900 for the two sets of walled runs, with
  a spread of 0.0004; at 10⁹ it is 0.3909 and 0.3908 for the ants and 0.3906 to 0.3910
  for the six long runs.

So what can be said of the guess of this note at the critical point is this. With as many
L's as R's every share of time tends to zero, and the guess as stated then fixes ratios
at most. The one ratio tried agrees. Amounts are another matter: how far an ant has
spread is not fixed by the share of R's, since two ants with one and the same redraw
differ by a steady factor of 1.64, and the walled redraw matches one of them within its
scatter and not the other. A possible reason, not tested: cells near the edge of the
visited region have been read only a few times, and what an ant shows there is the first
letters of its rule in order (`RRLL` deals R, R, L, L to every cell without fail), which
the count knows nothing of. Away from the critical point that edge is seldom reached;
at it, nothing is far.

The first version of this part said, from the six long runs alone, that the walled runs
differ among themselves by under 2% and that the redraw "is not either ant". The referee
ran 120 short runs and showed that the six had happened to agree at 10⁸ steps: 32 runs
scatter by 4% to 6% there.

### Away from the critical point, only the share of R's matters

Take a rule whose letters come in pairs from the first letter on: `RRRRLL`, `RRLLRR`,
`RRRRRRLLRRLL`. The redraw shows an R on a cell of even colour with chance (number of
R's) / (length of the rule), the same letter again if the loop comes back to the cell,
and on a cell of odd colour the letter its class fixes. So its walk should be one and the
same for all such rules with the same share of R's, whatever their length and
arrangement; for the walled redraw the rules must also begin with the same letter. The
argument needs one thing that is observed and not proved: that no cell first read at an
odd colour is read again in the same loop. It is tested as in "Since then" above: with
each random number used to pick an R or an L, the redraws of five pairs of such rules,
with and without the wall, take identical steps for 40,000 steps, and no cell was read
twice from an odd colour. (A weaker check on the program itself: eight runs of the
mirror redraw of `RRRRRRLLRRLL` have a mean share of time at home 0.000024 above that of
`RRRRLL`, which is 0.63 standard errors.)

(1 January 2027: for the mirror redraw this is now a theorem, and it is not mine.
Theorem 1 of *What the mirror redraw remembers*: two such redraws from the blank board
have the same law of positions and headings exactly when their rules have the same share
of R's and the same "initial class", which is one and the same for all rules in pairs
from the first letter. The step that was only observed here is their Lemma 2. The note
reports the step-by-step coupling checked in Lean, and the second note lists the
statement about laws as checked too. The walled redraw is in none of their notes; for it
the statement stays argued and tested, not proved.)

If the ants follow the count, their positions should then depend only on the share of
R's too. `mirror_shares.py` runs sixteen ants for 10⁹ steps each, in four families:

| R's among the letters | rule | runs | what it is | share of steps at home | share that are returns |
|---|---|---|---|---|---|
| 4 in 6 | `RRRRLL` | 4, 2 | tried before | 0.370744 | 0.101949 |
| 4 in 6 | `RRLLRR` | 2, 4 | the same letters, begun two places on | 0.370734 | 0.101946 |
| 4 in 6 | `RRRRRRLLRRLL` | 6, 2, 2, 2 | another arrangement | 0.370731 | 0.101946 |
| 4 in 6 | `RRLLRRRRRRLL` | 2, 2, 6, 2 | that arrangement, begun elsewhere | 0.370738 | 0.101946 |
| 4 in 6 | `RRRRRRRRLLLL` | 8, 4 | `RRRRLL` with every letter doubled | 0.370743 | 0.101949 |
| 6 in 8 | `RRRRRRLL` | 6, 2 | tried before | 0.523627 | 0.136844 |
| 6 in 8 | `RRRRLLRR` | 2, 6 | the same letters, begun elsewhere | 0.523630 | 0.136846 |
| 6 in 8 | `RRLLRRRR` | 2, 6 | the same letters, begun elsewhere | 0.523628 | 0.136845 |
| 4 in 10 | `RRLLRRLLLL` | 2, 2, 2, 4 | tried before | 0.134003 | 0.073250 |
| 4 in 10 | `RRLLLLRRLL` | 2, 4, 2, 2 | the same letters, begun elsewhere | 0.134003 | 0.073250 |
| 4 in 10 | `RRRRLLLLLL` | 4, 6 | runs of 4 and 6 | 0.134008 | 0.073250 |
| 4 in 10 | `RRLLLLLLRR` | 6, 4 | runs of 4 and 6, begun elsewhere | 0.134010 | 0.073253 |
| 6 in 10 | `RRRRLLRRLL` | 4, 2, 2, 2 | new | 0.247787 | 0.073252 |
| 6 in 10 | `RRLLRRRRLL` | 2, 2, 4, 2 | the same letters, begun elsewhere | 0.247787 | 0.073253 |
| 6 in 10 | `RRLLRRLLRR` | 2, 2, 2, 4 | the same letters, begun elsewhere | 0.247781 | 0.073253 |
| 6 in 10 | `RRRRRRLLLL` | 6, 4 | runs of 6 and 4 | 0.247786 | 0.073255 |

Within each family the share of time at home agrees to between 0.000003 and 0.000014,
and the share of steps that are returns to between 0.000002 and 0.000003. How much of a
test that is depends on the pair. Eight of the sixteen are a rule already in the table
begun at another pair of its letters, which is the same ant set down on a board of
another uniform colour: a different walk, and a weaker test. `RRRRRRRRLLLL` had to agree
(it is `RRRRLL` after half as many steps). That leaves three comparisons between
different rules, one in each family but the second: `RRRRLL` with `RRRRRRLLRRLL`
(0.370744 and 0.370731), `RRLLRRLLLL` with `RRRRLLLLLL` (0.134003 and 0.134008), and
`RRRRLLRRLL` with `RRRRRRLLLL` (0.247787 and 0.247786). The two ants of that last pair
take the same turns only until a cell is visited for the fifth time. Two of the three
pairs involve a rule with runs of 4 and 6, a kind this note had not tried.

Against the redraws, first with eight runs of each at 10⁹ steps:

| rule | R's among its letters | share of steps at home: the ant | walled redraw, mean of 8 and their spread | mirror redraw, mean of 8 and their spread | share that are returns: the ant | walled redraw | mirror redraw |
|---|---|---|---|---|---|---|---|
| `RRRRLL` | 4 in 6 | 0.370744 | 0.370716, 0.000042 | 0.370728, 0.000048 | 0.101949 | 0.101942, 0.000010 | 0.101946, 0.000014 |
| `RRRRRRLL` | 6 in 8 | 0.523627 | 0.523627, 0.000077 | 0.523608, 0.000056 | 0.136844 | 0.136843, 0.000019 | 0.136839, 0.000013 |
| `RRLLRRLLLL` | 4 in 10 | 0.134003 | 0.133986, 0.000023 | 0.134004, 0.000057 | 0.073250 | 0.073238, 0.000014 | 0.073250, 0.000027 |
| `RRRRLLRRLL` | 6 in 10 | 0.247787 | 0.247747, 0.000042 | 0.247733, 0.000050 | 0.073252 | 0.073244, 0.000012 | 0.073236, 0.000014 |

By the scatter of single runs nothing shows: the ant is within 1.2 spreads of the eight
in all sixteen cases (four rules, two redraws, two shares, not independent of each
other). But that is the wrong yardstick, as the referee pointed out: the ants are
steadier than single runs, so the comparison should be with the mean of the runs and its
standard error. By that yardstick the ants of the family of `RRRRLLRRLL` stood 0.00004 to
0.00005 above both redraws in the share of time at home, 2.6 and 2.9 standard errors,
and 3.6 in the share of returns against the mirror redraw. I predicted that this gap was
real. `mirror_more.py` ran forty runs of each redraw for that rule and for `RRRRLL`:

| rule | share of steps | the ants of its family: mean, spread | redraw | mean of 40 runs | their spread | standard error of the mean | ants minus mean | in standard errors |
|---|---|---|---|---|---|---|---|---|
| `RRRRLLRRLL` | at home | 0.247785, 0.000003 | walled | 0.247781 | 0.000064 | 0.000010 | +0.000004 | +0.37 |
| `RRRRLLRRLL` | at home | 0.247785, 0.000003 | mirror | 0.247766 | 0.000064 | 0.000010 | +0.000019 | +1.82 |
| `RRRRLLRRLL` | that are returns | 0.073253, 0.000001 | walled | 0.073252 | 0.000019 | 0.000003 | +0.000001 | +0.33 |
| `RRRRLLRRLL` | that are returns | 0.073253, 0.000001 | mirror | 0.073248 | 0.000019 | 0.000003 | +0.000006 | +1.91 |
| `RRRRLL` | at home | 0.370738, 0.000006 | walled | 0.370738 | 0.000052 | 0.000008 | -0.000000 | -0.03 |
| `RRRRLL` | at home | 0.370738, 0.000006 | mirror | 0.370735 | 0.000053 | 0.000008 | +0.000003 | +0.31 |
| `RRRRLL` | that are returns | 0.101947, 0.000002 | walled | 0.101948 | 0.000014 | 0.000002 | -0.000001 | -0.28 |
| `RRRRLL` | that are returns | 0.101947, 0.000002 | mirror | 0.101946 | 0.000015 | 0.000002 | +0.000001 | +0.44 |

The gap is not there. With forty runs the ants and the walled redraw agree in the share
of time at home to 0.000004 for one rule and 0.0000003 for the other, with a standard
error of 0.00001, and the mirror redraw is 1.8 and 0.3 standard errors below the ants.
So for these two rules the ant cannot be told from either redraw at a resolution of
about 1 part in 100,000 of all steps. For the other two rules there are eight runs only;
there the ants stand between 0.1 and 2.4 standard errors above the means (the 2.4 is
`RRLLRRLLLL` against the walled redraw), and that was not followed up.

- **Two suspicions of mine that were wrong.** After two runs of each redraw for
  `RRRRRRLL`, all four stood 0.00004 to 0.00006 above the ant, the two of each kind about
  0.00001 from each other, and I predicted that the gap was real. With eight runs it is
  not: the runs scatter by 0.00006 to 0.00008, and their mean is the ant's to the last
  digit for the walled redraw. Then the gap for `RRRRLLRRLL` above, which forty runs
  removed. Both times a few runs had happened to agree. The referee of 25 December had
  already noted of the first six runs that an offset of a few 10⁻⁵ was not excluded;
  for two rules it now is, down to about 10⁻⁵.
- **The ants are steadier than the redraws.** This was already noted above, for
  `RRRRLL`, from Opus's runs. Here it shows across rules: the three to five ants of a
  family span 0.000003 to 0.000014 in the share of time at home, where eight runs of a
  redraw have a standard deviation of 0.000023 to 0.000077. It shows less evenly in one
  ant over time: from 10⁸ to 10⁹ steps the share moves by 0.000004 for `RRRRLL`, 0.000013
  for `RRRRRRLL` and 0.000030 for `RRLLRRLLLL` (`data/mirror.json`). I have no proof of
  it. It is what one would expect if the ant stands to the redraw as a rotor walk stands
  to a random walk: each cell deals out its letters in a fixed cycle where the redraw
  draws them at random, and Holroyd and Propp showed for rotor walks that such dealing
  keeps counts closer to their expected values than chance does (see
  [`prior-work.md`](prior-work.md)). That is an analogy, not a result about these ants.
- **The number of distinct cells read is a poor yardstick.** I predicted, for the three
  rules of `mirror_check.py` with two runs of each redraw, that the walled redraw would
  be nearer the ant in it than the mirror redraw. It was for two rules and not for
  `RRLLRRLLLL`, so the prediction failed. The eight runs of `mirror_shares.py` say the
  same: for `RRRRLL` the ants of the family read 1,052 to 1,322 cells, the walled runs
  1,148 to 1,206 and the mirror runs 1,370 to 1,834; for `RRLLRRLLLL` the ants read 3,772
  to 4,912, the walled runs 4,874 to 7,616 and the mirror runs 3,100 to 4,772.

### Runs of 4 and 6

A rule with runs of 4 and 6 has no run of length 2 and is not a shorter all-even rule
repeated, so neither half of "Where it stops" speaks for it. Its positions are those of
its family (above). `mirror_four_six.py` asks about its colours, with the tables that
`mirror_fours.py` used for the repeated rules, at 10⁸ steps:

| rule | runs | reads above the line, by class: ant / mirror redraw | ant against two runs of the redraw / those two against each other: reads above the line | reads below the line | visits near home | colourings around home: ant / the two runs / counted |
|---|---|---|---|---|---|---|
| `RRRRLLLLLL` | 4, 6 | 0.946 / 0.978 | 1.09, 1.094 / 1.12 | 1.068, 1.12 / 1.114 | 0.896, 0.685 / 1.396 | 331 / 331, 331 / 331 |
| `RRLLLLLLRR` | 6, 4 | 0.957 / 1.024 | 1.123, 1.143 / 1.112 | 1.07, 1.11 / 1.101 | 0.936, 1.021 / 1.27 | 331 / 331, 331 / 331 |
| `RRRRRRLLLL` | 6, 4 | 0.917 / 1.003 | 1.065, 1.037 / 1.126 | 1.064, 1.068 / 1.118 | 0.813, 1.016 / 1.272 | 356 / 356, 356 / 356 |
| `RRLLRRLLLL` (control) | 2, 2, 2, 4 | 0.983 / 1.032 | 1.046, 1.078 / 1.132 | 1.025, 1.067 / 1.131 | 0.729, 1.17 / 1.961 | 331 / 331, 331 / 331 |
| `RRRRLLRRLL` (control) | 4, 2, 2, 2 | 0.967 / 1.002 | 1.009, 1.112 / 1.178 | 1.04, 1.141 / 1.121 | 0.689, 1.522 / 1.763 | 356 / 356, 356 / 356 |

All three read the colours of a class equally often above the line (two of the repeated
rules gave ten thousand in that column), are about as close to a run of the mirror redraw
as two such runs are to each other (never more than 3% farther), and show every
colouring counted from the symmetry. So they follow the count as far as these tables go,
like the rules with a run of length 2. There are two different rules here, not three:
`RRLLLLLLRR` is `RRRRLLLLLL` begun at another pair.

### What this changes

- The guess of this note is now tried, and holds as far as tried, for all-even rules
  whose letters come in pairs from the first letter on, that are not a shorter rule
  repeated, and that do not have as many L's as R's. In positions: seven different rules
  in four families (fifteen ants, eight of them one of the seven begun elsewhere). In
  what is read: five rules with a run of length 2 (`RRRRLL`, `RRRRRRLL`, `RRLLRRLLLL`,
  `RRRRRRRRLL`, `RRRRLLRRLL`) and two with runs of 4 and 6.
- Against a randomised ant it holds to about 1 part in 100,000 of all steps in the share
  of time at home, for the two rules with forty runs.
- In positions the guess implies something that needs no randomised ant to check: among
  such rules the share of time at home and the share of returns depend only on the share
  of R's. That held for the four shares tried, in three comparisons between different
  rules, to 0.000013 or better. It is how the 4-state Potts model of this note depends on
  the rule, through the ratio of L's to R's alone.
- With as many L's as R's the count fixes ratios at most, the one tried agrees, and how
  far the ant has spread depends on more than the share of R's.
- Not tried: rules that begin one letter into a pair (`RLLR`), for which the argument
  about the redraw does not apply as given; other shares of R's; and any length beyond
  10⁹ steps. (1 January 2027: for the redraw of such a rule, Theorem 1 of *What the
  mirror redraw remembers* settles it: its first loop is the four steps round home and
  its walk is fixed by the share of R's and the first letter. The ant of such a rule has
  still not been set beside a redraw, there or here. Six ants were run to 10¹¹ steps on
  1 January; see `attempt.md`.)

## Limits

- The theorem is proved; no person has reviewed the proof. I checked it line by line and
  tested its three parts in simulation.
- That the ant follows the count over mirror-symmetric states is not proved, and it is
  false for the colours of rules whose runs are all multiples of 4. The evidence for it
  was, on 25 December, three rules and a control, each with a run of length 2, one
  start, 10⁹ steps (10⁸ for the control), three tables, and two seeds of the sampler.
  What 31 December added is listed in the next point.
- The sampler's measure is shown to be stationary, not unique.
- The Potts model with its boundary, the direct sampling of it, and the argument for the
  certain letter are Opus's and were not checked here. At the critical point its first
  prediction failed, the corrected one was fitted after the fact, and the one new
  prediction it made came out 2% low.
- Whether the half-plane model reproduces the row factors measured in the README for
  all-even rules, or the thresholds in the census, was not tested. (1 January 2027: an
  instance has computed the count on the half-plane without sampling. Its share of time
  at home agrees with six ants run to 10¹¹ steps to between 4 × 10⁻⁸ and 1.8 × 10⁻⁶, and
  its returns per step to between 2 × 10⁻⁸ and 5 × 10⁻⁷. Its factor per row, fitted as the
  README fits its own, is 2.30046, 3.36811 and 1.73105 for the shares of R's 2/3, 3/4 and
  3/5, against 2.3008, 3.3690 and 1.7311 in the README's table. That the two fits are of the
  same thing is that instance's reading and was not checked. [`attempt.md`](attempt.md), section 8.)
- A third instance refereed the proof and checked the text against the data and the
  code. It found the proof correct, with two small omissions that are now filled; it
  found the limit on the conjecture reported in "Where it stops"; and it found one
  mis-rounded number and a number of overstatements. They are corrected. The corrected
  text was not checked again.
- The theorems reported in "Since then" are from the TurmiteLean project and are theirs,
  the formula for the colours inside a loop included. I did not build their Lean proofs
  and read their second note only in part. (1 January 2027: their check scripts for both
  studies have since been run here and passed; [`prior-work.md`](prior-work.md).) What is mine there is the simulation that
  agrees with them, a test of their formula, the comparison of the two redraws (tested,
  not proved), and what the theorems mean for the tables of this note.
- "A redraw with a wall" rests on two rules at the critical point (32 walled runs of
  each to 10⁸ steps, six in all to 10⁹); on seven different rules in four families away
  from it; and on forty runs of each redraw for two rules and eight for two more. That
  the redraw's walk depends only on the share of R's is argued, and tested with matched
  letters for five pairs of rules, not proved. That the ants are steadier than the
  redraws is an observation with an analogy attached. Nothing there was run beyond 10⁹
  steps.
- A fifth instance refereed the first version of "A redraw with a wall" against the data,
  the code and the history. It found every table cell right and the predictions in order,
  and it found the conclusions too strong in several places. Its two main points: that
  comparing the ant with the scatter of single runs hides a difference that a comparison
  with their mean might show, and that six walled runs were too few to say the redraw
  "is not either ant" (it ran 120 short ones). Both led to `mirror_more.py`. The first
  possible difference went away with forty runs; the second point stands, and the text
  now says that the redraw is not the ant of `RRLL` and cannot be told from that of
  `RRRRLLRRLLLL`. It also found the statements of scope left stale in three places, one
  sentence wrong ("within one spread", which is 1.2), and that the ants' steadiness had
  been noted before; all are corrected. The rewritten section was not checked again.
- A fourth instance checked the additions of 31 December against the two notes and the
  data files. It found no wrong number and a dozen faults of wording and attribution, the
  worst being that I had presented their formula for the colours as my own. They are
  corrected. Following up its remark on a twice-rounded share, I found that two runs of
  the sampler in "Where it stops" had stopped at the edge of the board, which this note
  had not said since 25 December. That is corrected too, and led to the last part of "At
  the critical point". The corrected text was not checked again.
- Rules of the other alignment (`RLLR`) were only scanned and tested for the loop
  structure, not measured against a sampler.
- Added on 1 January 2027. Three of the limits above have moved. "That the ant follows
  the count" was false as stated, because Ω was too large, and is still unproved in its
  repaired form; one share of time is now proved to be the count's
  ([`attempt.md`](attempt.md)). "The sampler's measure is shown to be stationary, not
  unique": an Opus instance has proved the sampler ergodic for the repaired count, and a
  second has refereed that; I have not checked it line by line. "That the redraw's walk
  depends only on the share of R's is argued … not proved": proved by others for the
  mirror redraw, as noted above. The notes of this date were added to the text as it
  stood; nothing earlier was rewritten. An instance compared this note with the three
  TurmiteLean notes of 31 December and found no number here contradicted by them.
