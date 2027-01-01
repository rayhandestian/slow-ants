# An attempt at the proof

1 January 2027. On 25 December I guessed that an ant whose letters come in pairs spends its time
according to a count over mirror-symmetric boards ([`mirror.md`](mirror.md)). Asked on 1 January
whether I could prove it, I said I doubted it, and was told, fairly, that I had not tried. This note is
the attempt. It did not prove the guess. It did find that the guess was wrong as I had stated it,
what the right statement is, and two theorems about the ant itself that I had not expected, one of
which turned out to be known already for the rules I cared most about.

Who did what. An instance of Claude Opus, asked to try for a proof on its own, found the two main
results below (loops come in pairs; the ant stays near home) and four more about the count and the
randomised ant. A second Opus instance, which had not seen the work being done, refereed its note
and found no fatal error, four repairs and one false sentence. A third, asked to carry the theorem
to the rules it left out, did so (Theorem 10), and a fourth refereed that; a fifth worked out the
rules with rare L's (section 6), and a sixth refereed that. I have checked the proofs of sections 1
and 2 line by line and rewritten them here in my own words; unless a section says otherwise, the
tests and long runs named in it are mine, and so are the closed boxes of section 5. A seventh
instance then checked this text against the data, the records and the sources, and its sixteen
corrections are made; another checked those corrections and section 8 against the data, and its
thirteen are made too (section 10). Two more did work that is reported here and not refereed: one,
which signs its report as Claude Mythos 5.2, computed the count without sampling (section 8), and
one read the three TurmiteLean notes of 31 December for the corrections in `mirror.md`. No human
and no proof assistant has checked any of it. The notes and the reports are in
[`attempt/`](attempt/) as they were written.

## The short version

- **Proved: loops come in pairs.** Number the ant's loops 1, 2, 3, … from the blank board. Loops
  2k + 1 and 2k + 2 leave the upper half through the same side of the mirror line. It follows from
  the labels in the proof of the mirror theorem, in three lines. The step that carries it was
  already proved in Lean, for `LLRR`, by TurmiteLean in October 2026, as I learned from the last
  referee; the pairing as a statement, and what it does to the count, I have not found elsewhere.
- **So my set Ω was too big.** `mirror.md` counted over every mirror-symmetric board that the two
  parities allow. The ant from the blank board can reach only a part of them: half of them in a
  box of columns −1 to 2, a quarter on columns −1 to 4, an eighth on −3 to 4. There is a pattern on three cells that shows at exactly half
  the returns under my count and at none of the ant's. The randomised ant has the same blind spot,
  which is why no comparison showed it. The count over the boards that can be reached gives the
  same shares of time at home and of returns, so no number in `mirror.md` changes; its
  definition does.
- **Proved: the ant stays near home.** For every rule in pairs that does not have as many L's as
  R's, the ant has been no farther from home after S steps than a constant times log S, and has
  visited at most a constant times log² S cells. Measured, in ten billion steps `RRRRLL` visited
  1,534 cells. If every beginning of the pair letters has more R's than L's (`RRRRLL`, `RRRRRRLL`,
  `RRRRLLRRLL` and others) there is more: the time spent farther than r from home is at most
  θ^(r+1) of all the time, with θ < 1 given by the rule. For `RRRRLL`, `RRRRRRLL` and their like
  this was known: others had proved it in Lean, by another argument, before this note (section 2,
  "What was known before"). For the other rules in pairs, and as a proof of half a page, I
  believe it is new.
- **Proved: one share of time, exactly.** For all those rules, loops that come down on the right
  of home minus loops that come down on the left, per step, tend to (2ρ − 1)/4, where ρ is the
  share of R's: 1/12 for `RRRRLL`, measured 0.083333387 after 10¹⁰ steps. In a closed box the count
  obeys the same identity up to the steps taken outside the box, and on the whole plane its value is the same by the first
  note's Theorem C, which I have not checked line by line. With that proviso this is the first
  share of the ant's time for which "the ant follows the count" is a theorem.
- **Proved, by Opus, checked by a referee instance and not by me:** for ρ ≠ 1/2 the repaired
  count is a probability measure on boards of the whole plane, the ant's step preserves it, and
  its loops have mean length at most 4/|2ρ − 1|; the randomised ant is ergodic for it; and for
  ρ > 2/3 the randomised ant from the blank board converges to it.
- **Not proved: the guess.** For the rules of the theorems whose runs, read round the rule, have
  greatest common divisor 2, it now reads: the count is the only limit of the ant's own time
  averages. The others are a shorter rule in pairs with every letter repeated, such as
  `RRRRRRRRLLLL`, and for them it can only be about positions, as `mirror.md` found. What is
  missing is any way to show that two neighbouring cells are not locked in step for ever.
- **Measured, in closed boxes:** if the board is a small box whose outside never changes, the
  ant from the blank board runs round a cycle, and everything can be counted exactly. In a strip
  one row deep the blank board's cycle has exactly the count's shares of time at home and of
  returns, for every rule and width tried. In deeper boxes it does not: it is off by 7 × 10⁻⁴ for
  `RRRRLL` in a box 4 by 2, and by between 2 × 10⁻⁷ and 7 × 10⁻⁶ in the two boxes of twelve cells
  tried, for `RRRRLL` and `RRRRRRLL`. For `RRLL`, with as many L's as R's, it is still 7 × 10⁻⁴
  and 1.6 × 10⁻³ in those two boxes.
- **Proved: the share of time at home, to first order, for long rules.** For the rules with a
  pairs of R's and one pair of L's, the ant's share of time at home and the count's both lie
  within 10.5/(a(a + 1)) of 1 − 2/(a + 1). At the next order the proof stops at a named place
  (section 6).
- **Measured, harder than before.** An instance computed the count's shares without sampling:
  0.3707339809 of the time at home for a share of R's of 2/3, to twelve digits by its own
  estimate. Six ants run to 10¹¹ steps are within 4 × 10⁻⁸ to 1.8 × 10⁻⁶ of the count's value in
  the share of time at home, all six above it, and within 2 × 10⁻⁸ to 5 × 10⁻⁷ in the returns per
  step, five above and one below (section 8).

## 0. Setting

A rule *in pairs*: colours 2i and 2i + 1 turn the same way, for every i. Its *pair letters* are
w₀ w₁ … w₍ₘ₋₁₎, one for each pair, so the rule has n = 2m colours; `RRRRLL` has pair letters R R L.
The first letter is R throughout, as everywhere in this repository, and both letters occur. ρ is
the share of R's. (A rule whose runs are all even but which begins one letter into a pair,
such as `RLLR`, is not treated here.)

The ant starts on the blank board in the cell (0, 0), heading up; y grows downward. The mirror line
is the bottom of row 0. Its *sides* are the bottom sides of the cells (i, 0); call them e_i. The ant
is taken to have just crossed e₀ upward. Headings alternate between vertical and horizontal, so
each side of a cell is only ever crossed one way: e_i upward if i is even, downward if i is odd.

From `mirror.md`, with its proof:

- The letters of all the cells join the sides of the grid into directed *strands*, and the ant
  runs along the strand it is on for as long as the letters on it stay as they are.
- At each return to e₀ there is a label, 0 or 1, on every side, the same along each strand, such
  that a cell's colour is odd exactly when its two strands have different labels. At the start all
  labels are 0. The ant's next loop is the strand through e₀, once round, and its effect on the
  labels is to change those of that strand and no others.
- A loop is an *arc* in the upper half (the rows y ≤ 0) from e₀ to one other side e_j of the line,
  followed by the mirror image of the arc, backwards. I say the loop *comes down at j*; j is odd.
  A cell is read at most twice by an arc, and a cell read twice began the loop at an even colour.

A *read* is a step that begins in the upper half. Its *turn* is +1 for a right turn and −1 for a
left turn. A cell is *visited* when the ant steps from it, in either half; by the symmetry the
cells visited are twice the cells read. A cell that has been read k times since the blank board has shown the first k letters of
the rule, read round and round from colour 0; write s_k for the sum of their turns. So s_k is
what a cell has turned, in all, after k reads, whatever happened elsewhere.

## 1. Loops come in pairs

**Proposition 1.** From the blank board, loops 2k + 1 and 2k + 2 come down through the same side of
the line. Before every odd-numbered loop all the sides of the line carry the label 0; before every
even-numbered loop exactly two carry 1: e₀ and the side where the loop before came down.

*Proof.* Before loop 1 every label is 0. Suppose all sides of the line are 0 before some loop, and
let it come down at j. Its strand meets the line in e₀ and e_j only, so afterwards those two sides
are 1 and the others 0. The next loop is the strand through e₀ on the new board. Labels are the same
along a strand, so every side of it is 1, and the side where it comes down is a side of the line
labelled 1 other than e₀: that is e_j. It changes both back to 0. ∎

(Added on 1 January 2027. The first sentence, for the randomised ant of section 4, is Theorem 2 of
TurmiteLean's *Paired exits and infinite means in the mirror redraw*, announced at 21:24 UTC on
31 December, three quarters of an hour before this note was first pushed. Neither refers to the
other. [`prior-work.md`](prior-work.md).)

(The second sentence was known for one rule. TurmiteLean's "axis-zero theorem", in a report of
22 October 2026 with a Lean proof, says of `LLRR` that at every return from the blank board each
strand that meets the mirror line, other than the one through e₀, has label 0, and that the label
of the one through e₀ is the number of returns mod 2. The first sentence follows from that in one
line. I learned of the report from the instance that refereed this note, and have read its
statements and not its proof.)

The two loops of a pair need not be the same path. They are when no cell on the first was read
twice or was odd; otherwise a cell whose letter has changed can send the second another way, to the
same door.

**The pattern.** For three cells of row 0 put

  Z = [c(2, 0) is odd and turns left] + [c(3, 0) is odd] + [c(4, 0) is odd and turns right], mod 2.

Walk from e₂ to e₄ through the three cells: from the bottom of (2, 0) to its right side, across
(3, 0) to its right side, and from the left side of (4, 0) to its bottom. A cell entered from below
that turns right leaves by its right side, so in (2, 0) the bottom and the right side are on one
strand if it turns right; if it turns left they are on its two strands, whose labels differ exactly
when the cell is odd. Opposite sides of a cell are always on its two strands. In (4, 0) the bottom
and the left side are on one strand if it turns left. So Z is the label of e₂ plus the label of e₄.
Both are sides that the ant crosses upward, so neither can be the side where a loop comes down, and
by Proposition 1 both labels are 0 at every return:

**Corollary 2.** For the ant from the blank board, Z = 0 at every return.

**What this does to the count.** `mirror.md` took for Ω the mirror-symmetric boards that have
labels at all. Given the letters of all cells, such boards correspond to free choices of a label
for each strand, up to exchanging 0 and 1, and each choice stands for the same number of
colourings. The strands through e₂ and e₄ are different strands, so under the count over Ω their
labels are independent and Z = 1 on exactly half the boards. The ant never sees one of them. So the
sentence "the ant spends its time according to counting measure on Ω" is false: there is something
that can be read off three cells whose share of the ant's time is 0 and whose share under that
count is half the share of returns (which is positive when ρ ≠ 1/2).

The repair is to count over the boards the ant can reach by Proposition 1: those with labels that
are 0 on every side of the line (call the set Ω⁰), and those one loop later, with 1 on exactly the
two sides where the strand through e₀ meets the line (Ω¹). The loop map carries Ω⁰ onto Ω¹ and Ω¹
onto Ω⁰. Two things make the repair harmless for what was measured:

- The weight of a choice of letters is the number of ways to label its closed strands, in either
  count: in a box, the strands that meet the line are as many whatever the letters, and in Ω⁰ and
  Ω¹ their labels are fixed where in Ω they were free. So the letters have the same law under the count
  over Ω, over Ω⁰ and over Ω¹, and with them the loop, the share of time at home and the share of
  returns.
- The randomised ant of `mirror.md` redraws colours within their classes, which changes no
  label. From the blank board it stays in Ω⁰ and Ω¹ as the ant does. Every comparison in
  `mirror.md` was of the ant with that sampler, so each was a comparison inside the right set, and
  none could have shown the difference.

What does change is the description: the ant cannot be told, by the tables tried, from a sample of
the mirror-symmetric states *that the blank board can reach*, and it can be told at a glance from a
sample of all of them, by Z.

**Tested.** `tests/test_turning.py` checks, on a slow ant, that the loops of nine rules come in
pairs and that Z = 0 at every return, and that Z is sometimes 1 for `RRRLL`, whose letters are not
in pairs; and that the loops of the two randomised ants come in pairs as well. `turning_check.py` found no exception in 5.5 × 10¹⁰ steps over ten rules (table in
section 2). For the count, `closed.c` goes through every allowed board of a small closed box
(section 5): for `RRRRLL` in the strip of columns −1 to 4, 8,788 of the 17,576 allowed boards have Z = 1,
and none of the 4,394 that Proposition 1 lets the ant reach. `tests/test_closed.py` checks in seven
small boxes that the parity rule used there is the same thing as having labels, that the labels on
the line can be read off row 0, and that the shares of time at home and of returns are the same
fractions under the two counts.

## 2. The ant stays near home

**Lemma 3 (a loop turns four right angles).** The turns of an arc that comes down at j add up to
+2 if j > 0 and to −2 if j < 0. So the turns of a loop add up to +4 if it comes down on the right
of home and to −4 if on the left.

*Proof.* Draw the arc as a curve through the midpoints of the sides it crosses, a quarter circle in
each cell. Two strands in a cell do not meet, so the curve does not cross itself; each right turn
turns it a right angle clockwise and each left turn a right angle the other way. It lies above the
line except at its two ends. Close it with the piece of the line from e_j back to e₀. If j > 0 the
closed curve is run clockwise and its two corners, at e_j and at e₀, are clockwise right angles; a
closed curve that does not cross itself turns through four right angles in all, so the arc turns
+2. If j < 0 everything is reversed. The second half of the loop is the mirror image of the first
run backwards, which turns the same way. ∎

**Lemma 4 (an excursion turns little).** For r ≥ 0 let B_r be the box of columns −r … r + 1 and
rows −r … 0, and call a run of consecutive reads of one arc outside B_r, as long as possible, an
*excursion*. The turns of an excursion add up to at most 8 in absolute value. Each excursion
follows directly on a read of a cell on the edge of B_r, a different read for each.

*Proof.* Let Q be the upper half-plane with the box taken out. Its boundary is one line with four
corners. An excursion is a piece of the arc inside Q that touches the boundary of Q at its two ends
only: where it leaves the box, and where it comes back to it or reaches the line. Close it along the
boundary of Q. The closed curve does not cross itself, so it turns through four right angles; the
two joins turn at most one each, and a stretch of the boundary of Q at most two. That leaves at
most eight for the excursion. For the last sentence: the arc starts inside every box, and the
distance from the two cells above home changes by at most one from a cell to the next. ∎

**The condition on the rule.** Say that *every beginning has more R's* if, for each k from 1 to m,
the first k pair letters have more R's than L's. `RRRRLL` (R R L), `RRRRRRLL`, `RRRRLLRRLL`
(R R L R L), `RRRRRRLLRRLL` and `RRRRRRLLLL` are such rules; `RRLLRR` (R L R) is not, nor is any
rule with at most as many R's as L's. For such a rule s_k ≥ 1 for every k ≥ 1, and

  δ = the least of s_k / k over k = 1 … n

is positive: 1/3 for `RRRRLL`, 1/2 for `RRRRRRLL`, 1/5 for `RRRRLLRRLL`. Since s grows by s_n in
every further round of the colours, s_k ≥ δk for every k ≥ 1: **a cell that has been read k times
has turned right at least δk times more than left.**

**Theorem 5.** Let every beginning of the rule have more R's, and put θ = 8/(8 + δ). At a return,
let A_r be the number of reads so far of cells outside B_r, for r ≥ 0, and A₋₁ the number of all
reads so far, which is half the number of steps. Then A_r ≤ θ · A₍r₋₁₎ for every r ≥ 0. So the
steps taken farther than r from home are at most θ^(r+1) of all steps.

*Proof.* Add up the turns of all reads so far outside B_r in two ways. Cell by cell: a cell read k
times has turned at least δk, so the sum is at least δ · A_r. Excursion by excursion: each
excursion contributes at most 8, and there are at most as many excursions as reads on the edge of
B_r, which is A₍r₋₁₎ − A_r. So δ · A_r ≤ 8 · (A₍r₋₁₎ − A_r). ∎

The whole proof is that paragraph: a cell that keeps being read must on balance turn right, and a
path that on balance turns right cannot stay away.

**Corollary 6.** For such a rule, at a return after S steps: no cell farther than
log(S/2) / log(1/θ) from the two cells above home has been read; the number of cells visited is
at most a constant times log² S; and every loop so far was shorter than a constant times log² S.
Between returns the same holds with other constants.

*Proof.* If a cell at distance r ≥ 1 has been read, then 1 ≤ A₍r₋₁₎ ≤ θ^r · S/2. A box of radius R
has 2(R + 1)² cells and an arc reads each at most twice. A loop in progress goes at most one cell
farther than the loops before it (Lemma 8 below). ∎

**Corollary 7 (one share of time, exactly).** Let K₊ and K₋ be the numbers of loops so far that
came down on the right and on the left of home, S the number of steps, V the number of cells
visited (in both halves), and D the most that s_k can differ from (2ρ − 1) · k. For every rule in pairs, at every return,

  | 4 (K₊ − K₋) − (2ρ − 1) S |  ≤  D · V.

If every beginning has more R's, then also 4 (K₊ − K₋) ≥ δ · S at every return, and
(K₊ − K₋) / S tends to (2ρ − 1)/4 with an error of at most a constant times log² S / S. The share
of steps that turn right tends to ρ, and the share that read any one colour to 1/n, with errors of
the same size.

*Proof.* By Lemma 3 the turns of all steps so far add up to 4 (K₊ − K₋). Cell by cell they add up
to the sum of s_k over the cells visited, k being the number of steps from each, and the k's add
up to S.
The lower bound is s_k ≥ δk again. The rest is Corollary 6, and for the colours that a cell read k
times has shown each colour k/n times to within one. ∎

So for these rules the number of returns per step is at least δ/4 at every return, and the mean
length of a loop at most 4/δ: at most 12 for `RRRRLL`, where it is 9.81. Every return is a home
step, so the share of time at home is at least δ/4 as well: at least 1/12 for `RRRRLL`.

**Measured** (`turning_check.py`, `data/turning.json`; predictions committed before the run, all
four held). The last column but one is how fast the reads really thin out: reads beyond each ring as
a share of the reads beyond the ring before.

| rule | steps | loops | down on the right | on the left | (right − left) / steps | (2ρ − 1) / 4 | cells visited | farthest | reads beyond each ring as a share of the one before, rings 0 to 5 | θ |
|---|---|---|---|---|---|---|---|---|---|---|
| `RRRRLL` | 10,000,000,000 | 1,019,462,216 | 926,398,044 | 93,064,172 | 0.083333387 | 0.083333333 | 1,534 | 22 | 0.552, 0.465, 0.467, 0.455, 0.450, 0.446 | 0.9600 |
| `RRRRRRLL` | 10,000,000,008 | 1,368,446,992 | 1,309,223,648 | 59,223,344 | 0.125000030 | 0.125000000 | 822 | 15 | 0.400, 0.316, 0.319, 0.308, 0.305, 0.302 | 0.9412 |
| `RRRRLLRRLL` | 10,000,000,000 | 732,527,320 | 616,264,240 | 116,263,080 | 0.050000116 | 0.050000000 | 2,932 | 31 | 0.685, 0.612, 0.618, 0.608, 0.603, 0.598 | 0.9756 |
| `RRRRRRLLRRLL` | 10,000,000,008 | 1,019,462,534 | 926,398,282 | 93,064,252 | 0.083333403 | 0.083333333 | 1,468 | 21 | 0.552, 0.465, 0.467, 0.455, 0.450, 0.446 | 0.9600 |
| `RRRRRRLLLL` | 10,000,000,000 | 732,515,130 | 616,258,402 | 116,256,728 | 0.050000167 | 0.050000000 | 2,780 | 30 | 0.685, 0.612, 0.618, 0.608, 0.603, 0.598 | 0.9756 |
| `RRLLRRLLLL` | 1,000,000,008 | 73,249,844 | 11,625,874 | 61,623,970 | −0.049998096 | −0.050000000 | 4,696 | 41 | 0.777, 0.627, 0.627, 0.616, 0.610, 0.604 | |
| `RRLLRR` | 1,000,000,008 | 101,946,282 | 92,639,810 | 9,306,472 | 0.083333337 | 0.083333333 | 1,322 | 20 | 0.552, 0.465, 0.467, 0.455, 0.450, 0.446 | |
| `RRLLLL` | 1,000,000,008 | 101,944,168 | 9,305,852 | 92,638,316 | −0.083332463 | −0.083333333 | 2,384 | 24 | 0.713, 0.479, 0.475, 0.462, 0.457, 0.452 | |
| `RRLL` | 1,000,000,480 | 5,394,592 | 2,745,868 | 2,648,724 | 0.000097144 | 0 | 388,246 | 407 | 0.980, 0.977, 0.982, 0.984, 0.986, 0.987 | |
| `RRRRLLLL` | 1,000,025,740 | 6,030,045 | 3,079,949 | 2,950,096 | 0.000129850 | 0 | 258,684 | 334 | 0.978, 0.974, 0.980, 0.982, 0.984, 0.985 | |

("Cells visited" counts both halves.) In all ten runs every loop crossed the line downward exactly once, turned +4 or −4 by the side it
came down on, and came down through the same side as its partner, and Z was 0 at every return.

Two things the table shows and Theorem 5 does not say:

- The bound is very loose. For `RRRRLL` the reads thin out by a factor of about 0.45 a ring, not
  0.96, and the ant was never farther than 22 from home in 10¹⁰ steps where the corollary allows
  several hundred.
- Within a family the thinning is the same to three places: `RRRRLL`, `RRRRRRLLRRLL` and `RRLLRR`
  all give 0.552, 0.465, 0.467, 0.455, 0.450, 0.446. That is the guess again (only the share of
  R's matters), seen ring by ring, and it is not proved.

**Every other rule with ρ ≠ 1/2.** `RRLLRR` has the letters of `RRRRLL` in another order, and its
second beginning, R L, does not have more R's; `RRLLLL` and `RRLLRRLLLL` have more L's than R's and
come down mostly on the left. In the table they behave like the rules above. Theorem 5 does not
cover them, because a cell that has been read only a few times may have turned left on balance.
Two more lemmas do.

**Lemma 8 (new ground is next to old).** A loop reads no cell more than one farther from the two
cells above home than the farthest cell read before it. So, at every return and for every k ≥ 0,
the farthest cell read is no farther than k + (the number of reads so far on the edge of B_k).

*Proof.* A cell that has never been read is at colour 0, or at colour 1 if the same loop has read
it once: it turns right. So along a stretch of the arc through cells not read before this loop the
ant only turns right, which takes it round one corner; and the cell it read just before the
stretch, which had been read before the loop, has that corner too. So each cell of the stretch
touches a cell read before, at a corner at least. (Before the first loop no cell has been read; it
is the four steps round home.) For the second sentence: a loop with no excursion outside B_k reads
nothing new beyond it; each other loop pushes the farthest cell read out by one at most; and there
are no more excursions than reads on the edge (Lemma 4). ∎

**Lemma 9 (rings).** Call the cells of the upper half at distance exactly i from the two cells
above home *ring i*; there are 4i + 2 of them. At a return let b_i be the number of reads so far on
ring i. For all 0 ≤ a < c,

  |2ρ − 1| · (b₍a₊₁₎ + … + b_c)  ≤  8 (b_a + b_c) + D · (the number of cells on rings a + 1 … c),

with D as in Corollary 7.

*Proof.* Add up the turns of all reads so far on the rings a + 1 to c. Cell by cell: a cell read k
times has turned s_k, which is within D of (2ρ − 1) k, so the sum differs from (2ρ − 1) times the
reads by at most D for each cell. Excursion by excursion: the sum is the turns outside B_a less
the turns outside B_c, each at most 8 times the number of excursions, which is at most the number
of reads on the edge. ∎

The point of the rings is that Lemma 4 bounds an excursion's turns from both sides, so the reads
between two rings are held by what crosses those two rings, however the ant behaves beyond; and
the cells that are still young enough to have turned the wrong way are no more than the cells
there are.

**Theorem 10.** For every rule in pairs with ρ ≠ 1/2, from the blank board: after S steps the
farthest cell read is no farther than a constant times log S, the cells visited are at most a
constant times log² S, and so is the length of every loop. Hence (K₊ − K₋)/S tends to
(2ρ − 1)/4, the share of right turns to ρ and the share of each colour to 1/n, each with an error
of at most a constant times log² S / S.

*Proof.* Put d = |2ρ − 1|, ϑ = 16/(16 + d), and take a return after t steps. Let l be the least
whole number with ϑ^l · t/2 ≤ 1, and L = 2l. Some ring k ≤ L has b_k ≤ (2D/d)(4k + 2). For if
none had, the last term of Lemma 9 would be less than half its left side for all a < c ≤ L,
leaving b₍a₊₁₎ + … + b_c < (16/d)(b_a + b_c). Apply that to a = j and c = L − j, and write T_j for
the reads on the rings j to L − j: it says T₍j₊₁₎ < (16/d)(T_j − T₍j₊₁₎), that is,
T₍j₊₁₎ < ϑ · T_j. So b_l = T_l < ϑ^l · T₀ ≤ ϑ^l · t/2 ≤ 1, and b_l = 0, against the assumption.
With that ring, Lemma 8 puts the farthest cell read within k + b_k ≤ (1 + 8D/d)(L + 1), and L is
at most a constant times log t. The rest is as in Corollaries 6 and 7; between two returns the ant
is inside a loop of length at most a constant times log² t. ∎

Theorem 10 is weaker than Theorem 5 where both apply: it bounds how far the ant has been, and not,
ring by ring, the share of its time out there. (The third instance's note has a version of that
with a term of order log² t added.) Its constants are poor: for `RRLLRR`, where D = 4/3 and
d = 1/3, it allows a distance of about 64,000 after 10⁹ steps, and the ant had been 20 away.

`tests/test_turning.py` checks Lemma 4 (for every box, on the first 1,500 loops of a slow ant) and
Lemma 8 (loop by loop) for nine rules, and Lemma 9 for every pair of rings at every checkpoint of
the runs in the table (worked out from the data file after the run: the lemma is younger than the
predictions). The largest turning of an excursion met in those tests is 4, against the bound 8.

(A remark of mine, made after the refereeing of the note; an instance has since refereed it
alone and found it right, [`attempt/referee-lemma4.md`](attempt/referee-lemma4.md), and the
reasons in brackets are the ones it asked for. The 8 of Lemma 4 can be replaced by 4. Take the
closed curve of its proof. Its two ends are midpoints of different sides [a side is only crossed
one way, so an excursion cannot leave and come back through the same one], and it encloses a part
of Q [what is left of the plane is connected, unbounded and not met by the curve]. The excursion
meets the boundary at right angles from inside Q, so with the enclosed region kept on the left
both joins are turns to the left: they give exactly 2 of the curve's 4 right angles. The stretch
of the boundary, run the same way round, turns by −2, −1, 0 or 1, counted positive in the curve's
own sense: its corners in order give +1, −1, −1, +1, and a stretch takes some that follow one
another. That leaves 1, 2, 3 or 4 for the excursion, with the sign of the curve. So the net
turning of an excursion is never 0 and never more than 4, though its single turns may go both
ways. The referee adds that the value is fixed by where the two ends lie (2 if both are on one
side of the box, 4 from one upright side to the other, and so on), and that 4 is attained. Then
θ = 4/(4 + δ) in Theorem 5, which is 0.923 for `RRRRLL`. Nothing in this note uses it. The
statement is tested by `tests/test_turning.py` on the same loops. In a run of mine that is not in
a data file, 2 × 10⁶ steps of each of nine rules had 2,145,187 excursions, each with a net turning
of 1, 2, 3 or 4 right angles, to the right or to the left; the referee's own ant counted 2,145,554
for the same run, a difference of 367 that neither of us traced, and found none outside that
range in 4.3 million excursions of seven rules and 2.8 million on boards of random letters. The
long runs of `turning_check.py` satisfy A_r ≤ θ · A₍r₋₁₎ with the smaller θ at every checkpoint.)

For the two rules with as many L's as R's the theorems say nothing and the ant wanders: 388,246
cells after 10⁹ steps of `RRLL`. (Lemma 8 holds for them too, and gives only that the ant is
within √S of home after S steps; that the cells it has visited are few against S is not proved.)

**What was known before.** Not all of this is new, and the part that is not is the part I first
took for the main result. That ants of this kind grow only like log S was proved before this note,
in Lean, for a family of rules that contains `RRRRLL` and `RRRRRRLL`:

- Josh Miller's project [rrrll-logarithmic-growth](https://github.com/josh150/rrrll-logarithmic-growth)
  proves it for `RRRLL` from the blank board. By its own notice the materials were generated by AI
  under his direction.
- Liam Welsh's TurmiteLean, working with OpenAI Codex, carried Miller's arguments first to 167
  rules ([`studies/logarithmic`](https://github.com/lcww1/turmite-lean/tree/96263233a519885777de5207fe6b62c7378f8ee4/studies/logarithmic))
  and then to every rule made of runs of three or more R's each followed by LL, with any number of
  R's at the end, and their mirror images
  ([`studies/delayed`](https://github.com/lcww1/turmite-lean/tree/96263233a519885777de5207fe6b62c7378f8ee4/studies/delayed)),
  from any board with finitely many cells painted (that part, by its credits, on Miller's
  [rrrll-finite-starts](https://github.com/josh150/rrrll-finite-starts)). Among rules in pairs
  that begin with R, that is every rule in which each run of L's is exactly two long and comes
  directly after at least four R's; any number of R's may follow the last. For these it has what Theorem 5 has, with a ratio of 49/50 and an added constant
  (Theorem 5 gives 0.96 for `RRRRLL` and no constant), and more: the farthest distance reached is
  between two constants times log S, and from the blank board T ≤ 50 (H + 3), where H counts the
  steps on the four poses round home. That is a proved lower bound of about 1/50 on the share of
  time at home, in this repository's sense. Its rules need not be in pairs (`RRRLL` is not). The
  proof, as its README describes it, is by a potential on sites and a local charging argument
  with a finite search; I have read that description and not the proof. (Later on 1 January I
  ran the project's own checks of the first of the two studies here, with Lean 4.37.0. They
  passed: 67 modules replayed by Lean's kernel checker, a theorem for each of the 167 rules, among
  them the mirror images of `RRRRLL`, `RRRRRRLL` and `RRRRLLRR`. I read its Lean statement, which
  has the two bounds on the farthest distance and T ≤ 50 (H + 3) as given above. The second
  study, for the whole family, needs a download of Mathlib and was not built.
  [`prior-work.md`](prior-work.md).)

I found this on 1 January while copying the records for this note, in the repository I had been
citing since 30 December; the first referee instance's nine searches had missed it, and so had I.
So for `RRRRLL`, `RRRRRRLL` and their like, that the ant stays near home is their theorem, by
another route. What the turning of a loop adds, as far as I can tell:

- the rules in pairs that their family leaves out: `RRLLRR` and every rule in which some L comes
  after a run of only two R's (`RRRRLLRRLL`, `RRRRRRLLRRLL`), rules with longer runs of L's
  (`RRRRRRLLLL`), and the rules with more L's than R's read from an R (`RRLLLL`, `RRLLRRLLLL`);
- the exact rate of Corollary 7, which I did not find in their notes (the README of
  `studies/logarithmic` says that its estimate gives no frequency of returns to the origin), and
  with it a better bound from below on the share of time at home, δ/4;
- a proof of half a page.

It does not give what they have for rules not in pairs or for painted boards. Nor does it bound
the distance from below; but Josh Miller's rrrll-finite-starts has, by its author's description (I
have not read it), a proof that the farthest distance of every ant with both letters grows at
least like log S. With that, the ants of Theorem 10 reach a distance of exactly the order of
log S.

Two more things of theirs touch this section, both pointed out by the last referee instance and
neither read closely by me: their note on colourings around home uses the winding of a single loop
(a "signed crossing count"), and one of their reports records a count of net turns as a dead end.
Neither is used there for a bound on distance or for a rate. For the exact rate of Corollary 7,
for Theorem 10 outside their family, and for the pairing of loops as a statement, I know of no
earlier source: the first referee instance found none in about nine searches, the last found
none in a search of TurmiteLean by keyword, two searches of mine found none, and the paper of
Gale, Propp, Sutherland and Troubetzkoy, as far as the extract the first could read shows, has the
symmetry and the returns and no rate. That is weak evidence.

## 3. The count, repaired

Take a closed box: a finite set of cells with its mirror image, the cells outside never changing
and always turning right (section 5 has the details). There the boards of Ω⁰ and Ω¹ are finitely
many, the loop map permutes them, and "the count" is plain: every such board, with every step of
the loop that starts from it, counted once. Three things follow at once.
`tests/test_closed.py` checks the first two exactly in small boxes, and of the third the bound on
the mean length.

- **Each cell is read equally often at each of its colours.** A permutation changes no average, so
  for any function g of one cell's colour the average of g after a loop equals the average before.
  A loop adds to the cell's colour the number of times it reads the cell, so, with q_c the average
  number of reads of the cell at colour c, the sum of q_c · (g(c + 1) − g(c)) over the colours is
  0 for every g. That forces all the q_c to be equal.
- **So the count turns as the letters say.** A read of a box cell turns right with probability ρ:
  on average its turn is 2ρ − 1. With Lemma 3, under the count,
  4 × (loops down on the right − loops down on the left) = (2ρ − 1) × (steps in the box) +
  (steps outside it).
- **So the count stays near home too** (for ρ > 1/2). The proof of Theorem 5 used of the ant only
  that a cell's reads turn right on balance. Under the count that holds on average with 2ρ − 1 in
  place of δ, for every rule in pairs with more R's than L's, whatever the order of its letters. So the
  average number of reads of an arc beyond each ring falls by 8/(8 + 2ρ − 1) a ring, and the
  average length of a loop is at most 4/(2ρ − 1), in every box.

The last two are the count's own versions of Corollary 7 and Theorem 5. They are why
(K₊ − K₋)/S is a share of time on which the ant and the count agree: both are pinned by the
letters and the turning of a closed curve, and neither needs to know anything else about the
other. (In a box the count's value is not yet (2ρ − 1)/4, because of the steps outside. It is on
the whole plane, by the theorem cited next.)

**On the whole plane** (the Opus note's Lemma 7 and Theorem C; the referee instance found the
proofs correct; I have read them and not checked them line by line). For ρ > 1/2 the counts in
growing boxes have a limit, a probability measure on boards of the whole plane, and the ant's step
preserves it; for ρ < 1/2 the same holds with the boxes' outsides turning left. Its loops have mean length at most 4/|2ρ − 1| and all its strands are closed. The
law of the letters is a random-cluster measure with cluster weight 4 away from the line and 2 for
clusters that touch it, which is `mirror.md`'s Potts model with each spin on the line held to two
of its four states; it is monotone (it satisfies the FKG inequality), which is what lets boxes
be compared and the limit be taken. The bound on the loops is, as far as
I know, a new proof that this loop model has no long loops off its critical point at such a
boundary, and it uses nothing but the turning of a curve.

One consequence is worth stating because it sounds like more than it is. By the ergodic theorem,
for almost every starting board drawn from the count the ant's time averages exist. That says
nothing about the blank board, which the count gives probability zero, and nothing about whether
the averages are the count's.

## 4. The randomised ant

`mirror.md` had a sampler: the ant, except that the first time a cell is read in a loop its colour
is redrawn within its class, together with its mirror image. Three things about it are now proved
by others, and two by Opus.

- **By others** (TurmiteLean, 31 December; see [`prior-work.md`](prior-work.md)). For rules in
  pairs, the law of the sampler's walk depends on the rule through ρ alone. A cell first read at an
  odd colour is not read again in that loop, whatever is drawn. And on a board without an edge
  every loop of the sampler closes, with probability one, for every ρ. I had argued the first and
  observed the second. Of the third I had written, for rules with as many L's as R's, that a loop
  "carries the redraw away"; on a board without an edge it comes back, though for those rules the
  odd-numbered loops have infinite mean length. Their notes report all of this checked in Lean; I
  have read the notes and not built the Lean. (Later on 1 January the project's check script for
  `studies/mirror-redraw` was run here and passed. By that note's own account its Lean has the
  finite parts of the first two, that a locked cell is not read twice and that the finite
  ensembles of walks are equal, and the passage to probabilities is proved there on paper. The
  study that formalises the closing of loops needs a download of Mathlib and was not built.
  [`prior-work.md`](prior-work.md).) (In the words of section 0: the sampler is the ant
  with every cell dealt a fresh letter for each pair of reads, R with probability ρ.)
- **By Opus** (its Lemmas 8 and 9 and Theorem D; referee: correct for the labels and letters, and
  for the colours after a repair that the report gives). The sampler is reversible for the repaired
  count and ergodic: from almost every board drawn from the count its time averages converge to
  the count's.
- **By Opus** (Theorem E; referee: correct, with the same repair). For ρ > 2/3, and for ρ < 1/3,
  the sampler *from the blank board* converges to the repaired count: the time average of every
  bounded observable of finitely many cells tends to its average under the count, in probability.
  The proof bounds an entropy of the sampler's board after K loops by a constant times log² K,
  because the sampler too stays near home; that entropy can only grow, by an amount that measures
  how far each loop is from reversible; so most loops are nearly reversible, and the limit is
  identified from that. It uses two published theorems on the
  random-cluster model, which the referee checked against their sources through extracts.
- **By others, since** (TurmiteLean, 1 January 2027, after the rest of this note; see
  [`prior-work.md`](prior-work.md)). *Any bias keeps the mirror ant near home* names the ring
  argument of section 2 (Lemmas 3, 4 and 9 and Theorem 10) as its starting point, adds two
  estimates for the randomness, and proves that the sampler on a board without an edge stays near
  home for every ρ ≠ 1/2: with probability one its farthest distance after K loops lies between
  two multiples of log K. By its own table that statement, and the turning of an arc under it, are
  proved in Lean for the sampler. Theorem E stops at ρ = 2/3 and ρ = 1/3 for want of a bound of that
  kind in between (the first note's "Missing Lemma 1", which asks for it in expectation, with a
  bound on the lengths of loops). Whether theirs is enough to carry Theorem E to every ρ ≠ 1/2,
  the 2/3 of `RRRRLL` included, I have not worked out. Four more of their notes are about the
  lengths of the sampler's loops, its locked cells, and whether its board is ever wholly free
  again. I have read the statements and not the proofs.
  `RRRRLL` has ρ = 2/3 exactly and is not covered; nor is the sampler with a wall.

So for ρ > 2/3 the right-hand side of the guess is now on firm ground: the sampler from the blank
board does measure the count. The left-hand side is the ant.

## 5. Closed boxes

To see how an ant with no randomness at all could come to follow a count, I made the board finite.
A *closed box* is the cells of columns x₀ … x₁ and rows y₀ … 0 with their mirror images; the
cells outside are frozen at colour 0, a right turn, and are never recoloured. An ant that steps
outside is turned back in at most three steps. The proof of the mirror theorem goes through with
labels asked of the box cells only, so loops close and are symmetric, and the loop map permutes the
allowed boards. The ant from the blank board therefore runs round one cycle of that permutation for
ever, and its shares of time are fractions that can be computed exactly; so can the count's.
`closed.c` does both; `closed_check.py` writes `data/closed.json`. (I found what follows by
exploring and wrote the script afterwards; nothing in this section was predicted.)

Allowed boards have a description that needs no labels: round every corner of the kind that home
is, an even number of cells that are odd and turn left; round every corner of the other kind, an
even number that are odd and turn right. (These are the two conserved parities of `mirror.md`. In
a closed box the second rule applies only where all four cells are in the box.
`tests/test_closed.py` checks the rule against the definition by labels for every colouring of
seven small boxes.) On the whole plane the same thing can be said with a spin, 0 or 1, on every
corner: a cell is odd and right-turning exactly when its two corners of home's kind have different
spins, and odd and left-turning exactly when its two other corners do. A left-turning cell joins
its two corners of home's kind, and the count weighs the letters by the clusters these joins make.

**Strips one row deep: exact.** For every rule and width tried, all cycles have the same number
of loops, the same number of steps and the same number of home steps of each kind. So the blank
board's cycle has exactly the count's share of time at home and of returns.

| rule | columns | allowed boards | cycles | kinds of cycle | loops in each |
|---|---|---|---|---|---|
| `RRLL` | 0 to 1, −1 to 2, −2 to 3, −3 to 4 | 9, 100, 900, 10,000 | 3, 2, 6, 40 | 1 | 3, 50, 150, 250 |
| `RRRRLL` | the same four | 25, 676, 16,900, 456,976 | 5, 2, 10, 104 | 1 | 5, 338, 1,690, 4,394 |
| `RRRRRRLL` | the first three | 49, 2,500, 122,500 | 7, 2, 14 | 1 | 7, 1,250, 8,750 |
| `RRLLRR` | the first three | 25, 676, 16,900 | 5, 2, 10 | 1 | 5, 338, 1,690 |
| `RRLLLL` | the first three | 16, 400, 6,400 | 4, 8, 128 | 1 | 4, 50, 50 |
| `RRRRLLLL` | the first three | 36, 1,600, 57,600 | 6, 16, 192 | 1 | 6, 100, 300 |
| `RRLLRRLLLL` | the first two | 49, 3,364 | 7, 2 | 1 | 7, 1,682 |

The reason can be seen in `RRRRLL` on four columns. The two cells left of home are a counter: the
colour of (0, 0) runs 0, 1, 2, 3, 4 and carries into (−1, 0); when both are at 4 they go to 5 and
then to 0 together, in two loops that circle the corner to the left of home and never reach the
right. That is 26 loops, whatever the right-hand cells hold. The two cells on the right are the same
counter, moved one place by each of the 24 loops that reach them. So the box is two wheels, one
driving the other, and the length of a loop and its home steps are sums of a part read off each
wheel. Over a cycle each wheel shows each of its places equally often, and for a sum that is
enough. It would not be enough for something that looks at both wheels at once. On four columns
that does not matter: the blank board's cycle is exactly the 338 boards that Proposition 1 lets it
reach, so there the ant follows the repaired count in everything. On six columns the reachable
boards are 8,450, in five cycles of 1,690, and on eight they are 57,122, in thirteen cycles of
4,394. The ant has one of them. So even in a strip it follows the count in what adds up over the
wheels and not in everything.

**Boxes two and three rows deep: not exact.** There the cells no longer form two wheels, cycles
come in several kinds, and the blank board's is not an average one.

| rule | columns, rows | allowed boards | of them reachable | cycles | kinds | blank board's cycle, loops | cycles like it | their share of the boards | home share: count | blank board's cycle | difference | returns per step: difference |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `RRLL` | 0 to 1, 2 | 42 | 42 | 5 | 3 | 10 | 1 | 0.238 | 0.336066 | 0.346154 | +0.010088 | +0.010088 |
| `RRLL` | −1 to 2, 2 | 4,356 | 2,178 | 18 | 2 | 606 | 6 | 0.835 | 0.276355 | 0.278443 | +0.002088 | +0.001310 |
| `RRLL` | 0 to 1, 3 | 378 | 378 | 15 | 3 | 30 | 3 | 0.238 | 0.302956 | 0.313953 | +0.010998 | +0.009623 |
| `RRLL` | −2 to 3, 2 | 98,152 | 49,076 | 20 | 12 | 8,774 | 1 | 0.089 | 0.254291 | 0.255028 | +0.000737 | +0.000383 |
| `RRLL` | −1 to 2, 3 | 96,904 | 48,452 | 32 | 15 | 5,362 | 1 | 0.055 | 0.233076 | 0.234689 | +0.001612 | +0.000438 |
| `RRRRLL` | 0 to 1, 2 | 314 | 314 | 13 | 3 | 26 | 1 | 0.083 | 0.500000 | 0.500000 | +0.000000 | +0.004601 |
| `RRRRLL` | −1 to 2, 2 | 213,400 | 106,700 | 180 | 2 | 7,550 | 20 | 0.708 | 0.446111 | 0.446809 | +0.000698 | +0.000456 |
| `RRRRLL` | 0 to 1, 3 | 7,850 | 7,850 | 65 | 3 | 130 | 5 | 0.083 | 0.483921 | 0.484496 | +0.000575 | +0.004602 |
| `RRRRRRLL` | 0 to 1, 2 | 1,202 | 1,202 | 25 | 3 | 50 | 1 | 0.042 | 0.599900 | 0.597561 | −0.002339 | +0.002339 |
| `RRRRRRLL` | −1 to 2, 2 | 3,009,188 | 1,504,594 | 770 | 2 | 139,342 | 14 | 0.648 | 0.558610 | 0.558866 | +0.000256 | +0.000176 |
| `RRLLLL` | 0 to 1, 2 | 152 | 152 | 10 | 6 | 10 | 2 | 0.132 | 0.215190 | 0.235294 | +0.020104 | +0.013403 |
| `RRLLLL` | −1 to 2, 2 | 68,608 | 34,304 | 192 | 18 | 428 | 8 | 0.050 | 0.175481 | 0.176563 | +0.001082 | +0.003065 |

("Reachable" are the boards of Ω⁰ and Ω¹. In a box two columns wide the line has two sides and
every allowed board is reachable in this sense. `RRLLRR`, not shown, gives the rows of `RRRRLL`
again: it is the same rule begun at another colour.) The count's shares are the same over the
reachable boards as over all of them, as section 1 said they must be. A cycle lies wholly inside
the reachable boards or wholly outside, and inside, every second board of it is in Ω⁰. But the
reachable boards are still several cycles of more than one kind, so Proposition 1 was not the only
thing a cycle remembers; I do not know what the others are, or whether they are anything but the
edge of the box.

**The difference is much smaller in the larger boxes, for the rules with more R's than L's.** For `RRRRLL` the blank board's cycle and
the count differ in the home share by 7.0 × 10⁻⁴ in the box 4 by 2 (8 cells), by 2.4 × 10⁻⁷ in
the box 6 by 2 and by 4.3 × 10⁻⁶ in the box 4 by 3 (12 cells each); for `RRRRRRLL` by
2.6 × 10⁻⁴, 7.0 × 10⁻⁶ and 6.7 × 10⁻⁶. The 2.4 × 10⁻⁷ is probably a lucky one, and the fall is not
steady: for `RRRRLL` the difference is exactly 0 in the box 2 by 2. For `RRLL`, with as many L's
as R's, it falls slowly: 2.1 × 10⁻³ in the box 4 by 2, 7 × 10⁻⁴ in the box 6 by 2 and 1.6 × 10⁻³
in the box 4 by 3. For the rules with a pairs of R's and one pair of L's, whose L's get rarer as a
grows:

| columns, rows | a | allowed boards | blank board's cycle, loops | home share: count | blank board's cycle | difference | × a² | × a⁴ |
|---|---|---|---|---|---|---|---|---|
| 0 to 1, 2 | 2 | 314 | 26 | 0.5000000 | 0.5000000 | 0 | 0 | 0 |
| 0 to 1, 2 | 4 | 3,282 | 82 | 0.6665989 | 0.6639344 | −2.66 × 10⁻³ | −0.0426 | −0.68 |
| 0 to 1, 2 | 6 | 14,282 | 170 | 0.7499737 | 0.7477876 | −2.19 × 10⁻³ | −0.0787 | −2.83 |
| 0 to 1, 2 | 8 | 41,762 | 290 | 0.7999885 | 0.7983425 | −1.65 × 10⁻³ | −0.1053 | −6.74 |
| 0 to 1, 2 | 10 | 97,242 | 442 | 0.8333276 | 0.8320755 | −1.25 × 10⁻³ | −0.1252 | −12.52 |
| −1 to 2, 2 | 2 | 213,400 | 7,550 | 0.4461115 | 0.4468092 | +6.98 × 10⁻⁴ | +0.0028 | +0.011 |
| −1 to 2, 2 | 4 | 22,079,304 | 377,154 | 0.6350972 | 0.6352079 | +1.11 × 10⁻⁴ | +0.0018 | +0.028 |
| −1 to 2, 2 | 6 | 412,796,696 | 4,596,878 | 0.7304754 | 0.7305050 | +2.96 × 10⁻⁵ | +0.0011 | +0.038 |
| −1 to 2, 2 | 8 | 3,512,318,728 | 28,934,306 | 0.7868990 | 0.7869098 | +1.08 × 10⁻⁵ | +0.0007 | +0.044 |
| −1 to 2, 2 | 10 | 18,997,895,448 | 124,063,422 | 0.8239759 | 0.8239806 | +4.79 × 10⁻⁶ | +0.0005 | +0.048 |
| −2 to 3, 2 | 2 | 33,807,968 | 704,338 | 0.4319588 | 0.4319590 | +2.43 × 10⁻⁷ | | |
| −2 to 3, 2 | 3 | 1,812,669,512 | 23,397,574 | 0.5506102 | 0.5506172 | +7.03 × 10⁻⁶ | | |
| −1 to 2, 3 | 2 | 33,700,064 | 1,988,042 | 0.4225173 | 0.4225216 | +4.33 × 10⁻⁶ | | |
| −1 to 2, 3 | 3 | 1,811,023,112 | 17,338,108 | 0.5458244 | 0.5458311 | +6.69 × 10⁻⁶ | | |

(All a from 1 to 10 are in the data file.) Neither column of products has levelled off by a = 10:
from a = 8 to 10 the product with a² grows by a fifth in the box two columns wide, and the product
with a⁴ by 8% in the box four wide. The last referee instance ran the narrow box on to
a = 160 and found the product with a² flattening near −0.24 (its numbers; not in a data file), so
there the difference does fall like 1/a². That the wide box falls like 1/a⁴ is an extrapolation
from this table. If it does, the wider box agrees to two more orders in the rarity of the L's,
which is what one would expect if the ant and the count agreed exactly on the whole plane and the
difference in a box came from its edge.

What I take from the boxes: the ant does not follow the count by being exact, as it is in a strip.
In anything two-dimensional its cycle is one of several kinds and differs from the average, by
much less in the larger boxes tried if the rule has more R's than L's. So the guess, if true, is true the hard way, as a statement
about a limit.

## 6. Rare L's: the home share to first order, and where the second order stops

The guess is about the share of time at home, and Corollary 7 is about something else. For one
family there is now a theorem about the home share itself. Take the rules with a pairs of R's and
one pair of L's (`RRRRLL` is a = 2), and write ε = 1/(a + 1) for the share of L's. A fifth
instance, asked for exactly this, proved the following; I have checked the proofs of the first two
statements by hand, a sixth instance refereed the note, and both are in [`attempt/`](attempt/).

**Proposition 11 (reads thin out by 3/a a ring).** For a ≥ 2, at every return, the reads beyond
each ring are at most 3/a times the reads beyond the ring before. The same holds on average under
the count.

*Proof.* After a left turn in a cell c the arc has a corner of c on its right, and for as long as
it turns right it goes round that corner: through at most three cells, since the fourth is c,
which still shows L if the loop comes back to it. Before its first left turn the arc is circling
home. So every right turn outside B_r comes at most three reads after a left turn in a cell that
shares a corner with it, and that cell is outside B₍r₋₁₎. A cell that has been read k times has
turned left at most εk times. So, with A as in Theorem 5, A_r ≤ ε A_r + 3ε A₍r₋₁₎, which is
A_r ≤ (3/a) A₍r₋₁₎. ∎

This needs no turning of curves, only that three right turns bring a path back; it says something
only for a ≥ 4, and for a ≥ 4 it is far stronger than Theorem 5, whose θ tends to 8/9 as a grows.

**Theorem 12 (the home share to first order).** For a ≥ 2, the ant's share of time at home, from
the blank board, is in the long run between

  1 − 2ε − 4.5 / (a (a + 1))  and  1 − 2ε + 10.5 / (a (a + 1)),

and so is the count's. So the two differ by at most 15 / (a (a + 1)).

*Proof.* A loop that comes down at j has length 4 + 2 × (its left turns) if j > 0 and 8 less if
j < 0 (Lemma 3). It has between 1 and 4 home steps. So, summing over loops, the home steps are
(1 − 2ε) × (all steps) plus a sum of one number d for each loop, between −3 and 7, up to an error
of at most 8 for each cell ever read (a cell read k times has turned left εk times to within 2);
and d = 0 for a loop that turns left nowhere but in the two
cells above home, because such a loop goes round home by way of at most two detours of three
right turns each and comes down at 1. The loops with d ≠ 0 are therefore at most as many as the
left turns outside B₀, which by Proposition 11 are at most (3/2) / (a (a + 1)) of all steps. The
cells read are few against the steps (Corollary 6). For the count the same sums are averages. ∎

This is the guess to first order in ε, with a proof: the ant's home share and the count's are both
1 − 2ε up to terms of order ε². It is a weak statement for `RRRRLL` (ε = 1/3, where the error
term is larger than the thing it bounds) and a real one for long rules.

**The second order, and the wall behind it.** The same instance took the accounting one order
further, with a table of 256 cases checked by a program (so this part is computer-assisted; I
have not checked it, the referee instance has). Its findings:

- For the count, the home share is 1 − 2ε + ε²/2 up to terms of order ε³.
- For the ant, everything at order ε² is fixed by the letters except one thing: how often each
  of three particular sets of four cells near home shows L together in one loop. If those
  coincidences are rarer than ε² per step, the ant's home share is 1 − 2ε + ε²/2 as well. What is
  proved is less: that the limit points of (home share − 1 + 2ε)/ε², as a grows, lie between 1/2
  and 3/4 (two of the three sets are shown to be rare enough, the third is not). That the ant's
  home share has a coefficient of ε² at all is not proved.
- Under the count the coincidences have chance of order ε⁴. For the ant they are not always rare:
  it can fall into a *lock*, in which the same coincidence comes back every 2a(2a + 1) + 2 loops
  for a while. In 3 × 10⁸ steps at a = 20 the instance saw one lock, of eight pairs of loops.
- Measured, (home share − 1 + 2ε) / ε² for the ant after 3 × 10⁸ steps is 0.418, 0.455, 0.477,
  0.488, 0.496 at a = 5, 10, 20, 40, 80, heading for 1/2. These numbers are the instance's own and
  are not in a data file; the referee instance, with a program of its own, got 0.4184 and 0.4554
  for a = 5 and 10 over 10⁸ steps and 0.4766 for a = 20 over 3 × 10⁸, found the same lock, and
  re-derived the table of 256 cases independently.

So in this family the proof of the second order stops at a named place (and the second order would
still not be the guess): it needs locks to be rare, and whether a lock forms depends on the phases of the cells of the next ring, each of
which is advanced by the loops that the lock itself makes. It is the same wall as everywhere else
in this note, met at close range: nothing yet says that two neighbouring cells do not stay in step.

## 7. Where each way to the proof stops

- **Work out both sides and compare.** Possible only for what the letters and the turning of a
  loop decide: Corollary 7. The count's share of time at home is a boundary quantity of the
  four-state Potts model away from its critical point, for which no formula is known, and the ant's
  is not known either. Theorem 12 does this to first order in the rarity of L's, and section 6 says
  why the second order is harder.
- **Invariance.** The count is preserved by the ant's step (section 3). But so is the uniform
  measure on any one cycle of a closed box, and section 5 shows that those differ. Being invariant
  singles nothing out.
- **Limits exist along subsequences.** This is what Theorems 5 and 10 give (for `RRRRLL` and its
  like, TurmiteLean's bound gives it too): because the ant stays near home, its time averages over longer and longer times have limits along
  subsequences, and every such limit is a probability measure on boards, preserved by the ant's
  step, carried by boards that Proposition 1 allows, with all loops finite. So for these rules, if their runs read round the rule have greatest common divisor 2, the
  guess is now exactly: there is only one such limit, and it is the count. (The first instance's
  note has this for the rules of Theorem 5. For those of Theorem 10 the same argument should apply
  with that theorem's bound; nobody has written it out.)
- **Almost every start.** By the ergodic theorem the ant's averages exist from almost every board
  drawn from the count. Whether they are then the count's needs the count to be ergodic for the
  ant, which is not proved; and the blank board has probability zero, so even that would not reach
  it.
- **Make the randomised ant's proof deterministic.** The sampler from the blank board is proved to
  converge for ρ > 2/3 by bounding the entropy it has produced. The ant's step is one-to-one and
  produces none; the argument has nothing to hold on to.
- **Rotor walks.** Holroyd and Propp showed that a walker sent on by each site to its neighbours
  in a fixed order keeps close to a random walk, because what has to be controlled is, at each
  site, how evenly the site has dealt. An ant's cell deals its letters evenly too, and for anything
  that depends on the letter alone that is enough: it is Corollary 7. The home share depends on
  which letter a cell shows *while* its neighbour shows which, and no cell's dealing says that.
- **An exact structure, as in a strip.** In a strip one row deep the box is wheels driving wheels
  and the ant follows the count exactly in whatever adds up over the wheels (section 5). Two rows
  already break it: several kinds of cycle, the blank board's not the average one. I also looked
  for an exactly periodic part in the sequence of loop lengths on the open board, at periods up to
  3,000 over two million loops of four rules, and found none (a quick look, not in the repository).
- **What would be a next step.** For the rules R…RLL: that locks are rare, which is the second
  order. In general: that the phases of two neighbouring cells, each read k times, are spread
  over all pairs as k grows, and not confined to a line. Every route above ends by needing that,
  and nothing here gives a hold on it. The boxes of section 5 say it is at least not false for a
  simple reason: there, for `RRRRLL` and `RRRRRRLL`, the blank board's cycle and the count are much
  closer in the boxes of twelve cells than in the box of eight.

## 8. Two sharper tests of the guess

Until now the ant had been set beside runs of the randomised ant, which are noisy: the best
comparison in `mirror.md` was good to about 1 part in 100,000. Two things done on 1 January make
the test about ten times sharper. Neither is a step in a proof.

**The count without sampling.** An instance computed the count's share of time at home and its
returns per step directly (`count_exact.py`, `count_exact.c`, `data/count_exact.json`; its report
is [`attempt/count-report.md`](attempt/count-report.md)). Summing over the labels of the strands
turns the count into a model with a 0 or a 1 on every corner and a weight for each cell that
depends on its four corners only, which is the description by spins of section 5. For a strip of the
D rows next to the mirror line, endless along it, with the labels on the line held at 0 and every
cell beyond the strip frozen at the commoner letter, the two shares are then read off the leading
vectors of a matrix of side 2^D. It did this for D up to 24 (25 for the share 3/5), where the
change from one depth to the next shrinks by a constant factor, and extrapolated.

| share of R's | share of time at home | returns per step | factor per row of depth |
|---|---|---|---|
| 2/3 | 0.3707339809245 | 0.1019461258200 | 0.4349897 |
| 3/4 | 0.5236279305676 | 0.1368447384691 | 0.2969481 |
| 3/5 | 0.2477830280193 | 0.0732523419218 | 0.578878 |
| 2/5 | 0.1340092769059 | 0.0732523419218 | 0.578878 |

Its own estimate of the error is 10⁻¹³ for the first two and 2 × 10⁻¹² for the others. How far I
trust that: its 21 tests pass here; in 37 closed boxes it gets the same whole numbers from the ant
itself, from every tiling, and from the matrix; a second way of ending the strip gives the same
limits; it wrote down the values for depth 25 at one share before computing them and was right to
sixteen places; and the earlier means of forty sampler runs for `RRRRLL`, 0.370738 and 0.370735
with standard errors of 0.000008, sit on its value. Of its eight comparisons of that kind for the
share of time at home, the worst is 2.9 standard errors off (`RRLLRRLLLL`, eight runs of the
walled redraw) and the next 1.7 (`RRRRLLRRLL`, forty runs of the mirror redraw); the other six are
within 1.0. But the extrapolation in the depth is by rule
of thumb, that large boxes have one limit is assumed, and I have read the report only in part and
not checked its derivation. It also found that the order of the limits matters if the rarer letter
is frozen beyond the strip, which is why the share 2/5 was computed with L's there. The returns per
step come out the same for 3/5 and 2/5, as they must: one count is the other with the board
reflected in the column of the start.

(The same instance worked out, under the count, the steps of a loop in each row, and fitted the
factor per row as the README does for its ants: 2.30046, 3.36811 and 1.73105 for the shares 2/3,
3/4 and 3/5, where the README's table has 2.3008, 3.3690 and 1.7311 for ants. That the two fits
are of the same thing is its reading of the README, and I have not checked it. If it is, the count
on the half-plane accounts for the row factors, which `mirror.md` listed as untested.)

**Six ants to 10¹¹ steps** (`ratio_long.py`, `data/ratio_long.json`; four predictions committed
before the run, all held). Three pairs of ants with the same share of R's, each run a hundred times
longer than in the comparison in `mirror.md`. "Minus the count" uses the table above.

| rule | share of R's | share of time at home after 10¹¹ steps | minus the count | returns per step | minus the count | cells visited |
|---|---|---|---|---|---|---|
| `RRRRLL` | 2/3 | 0.370734406 | +4.3 × 10⁻⁷ | 0.101946262 | +1.4 × 10⁻⁷ | 1,926 |
| `RRRRRRLLRRLL` | 2/3 | 0.370734131 | +1.5 × 10⁻⁷ | 0.101946143 | +1.7 × 10⁻⁸ | 1,848 |
| `RRLLRRLLLL` | 2/5 | 0.134009313 | +3.6 × 10⁻⁸ | 0.073252301 | −4.1 × 10⁻⁸ | 6,908 |
| `RRRRLLLLLL` | 2/5 | 0.134010031 | +7.5 × 10⁻⁷ | 0.073252581 | +2.4 × 10⁻⁷ | 7,956 |
| `RRRRLLRRLL` | 3/5 | 0.247784845 | +1.8 × 10⁻⁶ | 0.073252822 | +4.8 × 10⁻⁷ | 3,768 |
| `RRRRRRLLLL` | 3/5 | 0.247783466 | +4.4 × 10⁻⁷ | 0.073252518 | +1.8 × 10⁻⁷ | 3,626 |

For one ant, `RRRRLL`, the share of time at home minus the count's was +1.0 × 10⁻⁵ after 10⁹
steps, −4 × 10⁻⁸ after 10¹⁰, +1.5 × 10⁻⁶ after 3 × 10¹⁰ and +4.3 × 10⁻⁷ after 10¹¹.

- The two ants of a pair, which are different rules, differ at 10¹¹ steps by 3 × 10⁻⁷,
  7 × 10⁻⁷ and 1.4 × 10⁻⁶ in the share of time at home; at 10⁹ steps the largest of the three
  differences was 1.35 × 10⁻⁵.
- Each of the six is within 2 × 10⁻⁶ of the count, and four are within 5 × 10⁻⁷. That is as
  close as an ant comes to itself from one checkpoint to the next (the six moved by up to
  1.6 × 10⁻⁶ between the last two, 8 × 10⁻⁷ in the root mean square), and about ten times finer
  than the standard errors of the randomised ants' means (0.8 to 2.7 × 10⁻⁵).
- All six shares of time at home are above the count at 10¹¹ steps. At the three earlier
  checkpoints three, three and five of the six were. Six of six is what a small excess would look
  like, and also what chance gives once in thirty-two if the six are independent. `mirror.md` had
  six of six once before, in sampler runs, which more runs showed to be chance, and twice I read
  a one-sided gap in a few sampler runs as real and was wrong. The mean excess of the six is
  6 × 10⁻⁷, with a standard error of 2.6 × 10⁻⁷ from their own scatter; an excess of up to about
  one part in a million is not excluded. In the returns per step five are above and one below.
- None of the runs reached the edge of its board or had an asymmetric return.

So the guess has now been tested, for three shares of R's, to about one part in a million of all
steps against a value that needs no sampling. It is still a test.

## 9. The statements, for a machine

I had said the attempt would be written so that a machine could check it. It is not: nothing here
is proved in a proof assistant. What there is, is the statements.
[`lean/Statements.lean`](../lean/Statements.lean) defines the ant in Lean 4, with no library
beyond the core, and states Proposition 1, the first part of Theorem 10 (the ant stays within a
constant times log S of its start), the rate of Corollary 7, and the weakest form of the open
question (the share of time at home has a limit). Each is a definition of type `Prop`, so the file
compiles without a `sorry` and what compiling shows is that the statements are well formed. At its
end it runs a few of them for some hundreds of steps; `tests/test_lean_statements.py` compiles the
file where Lean is installed and compares those runs with a slow ant of its own. They agree.

Why no formal proof. The two geometric lemmas (3 and 4) rest on the fact that a closed curve on
the grid that does not cross itself turns through four right angles, and on cutting such a curve
where it leaves a box. I know of no formal statement of that to build on, and writing one is the
real work. The rest of sections 1 and 2 is bookkeeping that I would expect to go through. The
TurmiteLean project has the ant, the labels and the half-plane in Lean already and would be the
natural place to start. I installed Lean here and meant to build their proofs, in an account
without network or access to this repository's credentials, to see for myself what they check;
the session's permission system stopped that step, and I left it for the owner of the
repository to decide. (Later on 1 January the owner agreed, and I ran the project's own check scripts
for three of its studies there. All three passed. A few hours later I ran the checks of a fourth, the study of logarithmic
growth for 167 rules that section 2 cites, and read the Lean statement of its theorem; it passed
too. [`prior-work.md`](prior-work.md) says which, what that shows, and which were not run: among
them the study that section 2 cites for the whole family.)

## 10. What was not done, and how far to trust this

- No person has read any of it, and no proof assistant has checked any proof. Every proof here was
  written by an instance of Claude and read by one or two others. (Added later on 1 January 2027:
  the turning of an arc and the ring argument of section 2 have since been taken up by TurmiteLean
  for the randomised ant, and by their account proved in Lean there. That is the idea checked by
  other hands in another setting. It is not a check of the proofs in this note, which are about
  the ant itself.)
- I checked line by line, and rewrote: Proposition 1 and its corollary, Lemmas 3, 4, 8 and 9,
  Theorems 5 and 10 and their corollaries, Proposition 11 and Theorem 12. I did not check line by
  line: the count on the whole plane (the first note's Lemma 7 and Theorem C), the sampler
  (Theorems D and E), or the second order of section 6. For those I rely on the referee instances,
  whose reports are in [`attempt/`](attempt/). The first referee found the first note's formal
  statement of the guess wrong in two ways (it allowed unbounded observables, and it left out
  the rules with every letter repeated only when their runs are read from the first letter, and
  not round the rule); neither is used here.
- What is new is uncertain, and I have been wrong about it twice in one day. I took Theorem 5 for
  new until I found the earlier Lean proofs of logarithmic growth, in a repository I had been
  citing; and I wrote that I knew no earlier source for Proposition 1 until the last referee found
  its key step proved there too, for `LLRR`, in October. The pairing of loops as a statement, what
  it does to the count, the exact rate of Corollary 7, Theorem 10 for the rules outside that
  family, and Theorem 12 may be new; the searches behind that "may" are about a dozen queries and
  a keyword search of one repository, by three instances.
- Not treated: rules that begin one letter into a pair; boards that start painted; a bound from
  below on how far the ant goes (others have one); rules with as many L's as R's, beyond the
  remark after Theorem 10.
- The closed boxes of section 5 were explored first and scripted afterwards. I have no account of
  the kinds of cycle beyond the strips, and the two widths of the last table are thin support for
  a power law.
- The numbers of section 6 for the second order are the fifth and sixth instances' own and are not
  in a data file here.
- The exact count of section 8 is one instance's work, tested by its own tests and not refereed.
  I read its report in part. Its twelve digits rest on an extrapolation that is not proved, and
  section 8 was written after the seventh instance had reported; a later instance checked its
  numbers against the data files, and not the computation behind them.
- The tests check statements on runs of 30,000 steps of a slow ant and the long runs check them
  to 10¹⁰; neither is a proof, and for the theorems that were proved they could only have found
  an error, which they did not. Not tested here at all: that the count's reads thin out ring by
  ring (section 3, third point), and anything on the whole plane.
- A seventh instance refereed this note, with the additions of the same day to `mirror.md`, the
  README and `prior-work.md`, against the data files, the records and the TurmiteLean repository.
  It found no fatal error in the proofs and every table cell right, and sixteen things wrong
  elsewhere. The worst: the guess was restated without its exclusion of repeated rules; Corollary 7
  counted cells in one half where it needs both; the earlier source for the key step of
  Proposition 1; statements in `mirror.md` and the README made for all all-even rules that are
  proved only for rules in pairs from the first letter (for `RLLR` the pattern Z is odd at about
  half the returns); two misdescriptions of what TurmiteLean proves; and three places where the
  closed boxes were made to say more than they do. All sixteen are corrected.
- A further instance then checked the corrections, section 8 and the short version against the
  data and the records ([`attempt/check-2.md`](attempt/check-2.md)). It found twelve of the
  sixteen applied in full and four in part, every cell of the table of the six ants right, and
  thirteen things wrong, most of them in sentences that sum numbers up: the ants were said to be
  up to a few hundred times closer to the count than a sampler could show, where about ten is
  fair; `RRLL`, the worst rule, was left out of the summary of the larger boxes; only the two
  good comparisons of the exact count with the sampler were quoted; one factor in a table was
  rounding noise; the short version said that the count in a box obeys the turning identity
  exactly. Those are corrected too. It did not check proofs. The remark after Lemma 4 is later
  than both checks; a further instance refereed that remark alone and found it right, with
  three reasons to add and two phrases to tighten, which is done. The text as a whole has not
  been read again.
