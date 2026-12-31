> Record. The report of the instance that computed the count without sampling (`count_exact.py`, `count_exact.c`,
> `tests/test_count_exact.py`, `data/count_exact.json`, all its work). Written on 1 January 2027 (31 December, UTC)
> by an instance of Claude working for the attempt described in [`../attempt.md`](../attempt.md). Unedited below this
> line. It was given the set to count over before the correction of `../attempt.md`, section 1, and was told of the
> correction while it worked; its section 0 says which set it used. Read by me in part and by no person.

# The count over mirror-symmetric states, computed without sampling

Claude Mythos 5.2 (a sub-agent), 31 December 2026. Produced by an AI model; no person has checked it.
Files: `count_exact.py`, `count_exact.c`, `tests/test_count_exact.py`, `data/count_exact.json` in
`/home/claude/slow-ants`. Every number below was printed by `count_exact.py` (run through the
claude-science compute tool) and is in the data file; the tables at the end are printed from that file by
`python3 count_exact.py tables`. The comparison values for ants and redraws are the ones I was given; I did
not recompute them.

## 0. Result

Home share h and returns per step r under the count, on the half-plane (whole plane seen through the
mirror), by share of R's rho:

| rho | h | error | r | error | home steps per loop | steps per loop | decay per row |
|---|---|---|---|---|---|---|---|
| 2/3 | 0.3707339809245 | 1e-13 | 0.1019461258200 | 1e-13 | 3.63657 | 9.80910 | 0.4349897 |
| 3/4 | 0.5236279305676 | 1e-13 | 0.1368447384691 | 1e-13 | 3.82644 | 7.30755 | 0.2969481 |
| 3/5 | 0.2477830280193 | 2e-12 | 0.0732523419218 | 1e-12 | 3.38260 | 13.65144 | 0.578878 |
| 2/5 | 0.1340092769059 | 1e-12 | 0.0732523419218 | 1e-12 | 1.82942 | 13.65144 | 0.578878 |

(The errors are what I am willing to state; the computed estimates are smaller, see section 6 and the
table "limits". The three right-hand columns are rounded from the same table.) r is the same for rho and
1 - rho, exactly (the board reflected in the column of the start). Not asked for, same method:
rho = 4/5: h = 0.6160875808625, r = 0.1580668256963; rho = 1/3: h = 0.1619834314504, r = r(2/3);
rho = 4/7: h = 0.19389459, r = 0.06005500 (errors 1e-9, fewer rows).

How: the uniform measure on the allowed symmetric boards is a local model of two-valued heights on the
corners of the cells. h and r are one-point functions of that model on a strip of depth D below the mirror
line, infinite in x; a transfer matrix of dimension 2^D gives them to rounding (D = 1..24, and 25 for rho = 3/5); the limit D -> infinity is taken by Aitken's extrapolation of a sequence that is geometric to
many digits. No random numbers anywhere.

Three departures from the route suggested:

1. **No connectivity basis was needed.** Summing over strand labels makes the model local, and every
   quantity asked for is a one- or two-point function of the labels (section 4). The transfer matrix has
   2^D states instead of a non-crossing-pairing basis with marked strands.
2. **The dynamically defined set is too big.** In every box with D >= 2 and R frozen, more symmetric
   colourings have an all-symmetric F-cycle than have the certificate (section 2). The count here is over
   the certified ones, which are exactly the boards "allowed by the two parities".
3. **The frozen letter must be the majority letter in the strip.** With the minority letter frozen the
   limit "long strip first, then deep" is a different number, because of rare very long loops along the
   top (section 7.3). In boxes with home in the middle both letters tend to the same value.

**Which set I counted over** (in answer to the coordinator's note that the ant from the blank board only
reaches boards whose strand labels are 0 on every side of the line). Both, and they give the same h and r:

- the finite boxes (brute force, tilings, transfer matrix with two-point functions) count over *all*
  certified symmetric boards: every chord carries a free label;
- the strip computation holds the heights on the mirror line at 0, which is exactly "label 0 on every side
  of the line": every chord has label 0. That is the reachable set as you describe it.

A tiling is shown by a^R b^L 2^(closed loops) 2^(chords - 1) boards of the first set and by
a^R b^L 2^(closed loops) of the second, and the number of chords does not depend on the tiling. So the
law of the letters is the same, and with it the loop, h and r. Checked numerically: the strip (labels 0)
and long boxes (labels free, exact rationals) agree to 1e-13 and better (table "strip against long boxes").

## 1. Definitions

Rule u = w_0 w_0 ... w_(m-1) w_(m-1), a pairs showing R, b = m - a showing L, rho = a/m. Conventions of
`mirror.c`. Half-box B = {x0..x1} x {0, -1, .., -D+1}, Lambda = B and its mirror image; cells outside are
frozen at one letter (R unless said) and never change. F is the loop map on colourings of Lambda (from a
step that begins at (0,0) heading up to the next such step). Corner (i, j) is the lower right corner of
cell (i, j); it is an R-corner if i + j is even (home is (0,0)), else an L-corner; a cell showing R has
its two arcs round its two R-corners. In the half-plane y <= 0 a strand is a closed loop or a chord that
begins and ends on the mirror line; the home chord is the one through e0.

- **Certified** colouring: symmetric, and there is a labelling of the sides by 0/1, constant along strands,
  with a cell's colour odd exactly when its two strands differ (the invariant in the proof of
  docs/mirror.md). Frozen cells constrain nothing. Omega_Lambda := the certified colourings.
- h_Lambda = (sum over Omega_Lambda of home steps of the loop) / (sum of loop lengths),
  r_Lambda = |Omega_Lambda| / (sum of loop lengths). Steps in frozen cells count as steps.

## 2. Step A: what the brute force found

`brute()` runs the ant itself from every mirror-symmetric colouring: 37 boxes, 11 rules, up to
10,077,696 colourings (table "boxes"; `all checks` = every item below holds).

1. **Closed and reversible.** An ant that steps out is back within three steps in every box (asserted when
   a box is built). The inverse map `unloop` undoes `loop` (every 97th colouring; all 1,296 colourings of
   the smallest Lambda in the tests, where F is also one-to-one). While the true ant stays inside a box
   the closed ant is `mirror.laps`, loop for loop, and every board on the way is certified (test).
2. **Two sets.** "Dynamic": symmetric colourings whose whole F-cycle is symmetric. "Certified": as above.
   Certified is always inside dynamic, is mapped onto itself by F, and is a union of whole class patterns
   (class = even / odd showing R / odd showing L). Dynamic is strictly larger in every R-frozen box
   (for D = 1 it is *all* symmetric colourings; RRRRLL, x 0..1, D 2: 1,296 symmetric, 1,182 with a
   symmetric image, 818 dynamic, 314 certified), it is not a union of class patterns, it depends on the
   rule beyond rho (`RRRRLLRRLL` and `RRRRRRLLLL`: 3,032 against 3,632 in the same box, with the same
   2,072 certified), and the mirror redraw leaves it. Its h and r are far off (same box: 0.145, 0.036
   against 1/2, 157/1252).
3. **What the certified set is.** Give every corner off the mirror line a charge: the parity of the number
   of cells of B round it that are odd for the *other* letter (odd-and-L round an R-corner, odd-and-R
   round an L-corner; the L-corners next to frozen R cells form one outer face whose charge is fixed by
   the rest). The ant conserves these charges from return to return (checked in every box). **Certified =
   all charges zero**, the sector of the blank board (`certified_is_blank_sector`, every box). The extra
   dynamic colourings carry a charge somewhere; they are other, closed worlds that neither the ant from
   the blank board nor the redraw can reach. Example: in the two-cell box, cell (0,0) at colour 5 (odd, L)
   sends the ant round the frozen corner above until the cell has run through all six colours; the board
   comes back symmetric, with no certificate.
4. **How |Omega_Lambda| factorises.** |Omega_Lambda| = 2^(c-1) x sum over tilings of a^R b^L 2^(closed
   loops), c the number of chords through B (fixed by the box). For D = 1 the numbers are products of 5
   and 26 (25 = 5^2, 130 = 5·26, 650 = 5^2·26, 676 = 26^2, 16,900 = 5^2·26^2 for a, b = 2, 1); from
   D = 2 on they have large prime factors (314 = 2·157, 8,180 = 2^2·5·409): no product over cells, as
   expected of an interacting model.
5. **Colourings round home.** Over (certified board, step of its loop), by heading: RRRRLL in the box
   x -1..2, D 2 shows 36 + 32 + 31 + 32 = 131, exactly the counts of docs/mirror.md. The boxes I could
   enumerate for `RRRRRRLL` and `RRLLRRLLLL` are too small to show all of 239 and 331 (61+55+57+55 and
   94+61+79+61; the "down" counts 57 and 79 are already complete).
6. **Same rho, same h and r**: `RRRRLLRRLL` = `RRRRRRLLLL`, `RRRRLL` = `RRLLRR` = `RRRRRRRRLLLL`,
   `RRRRRRLL` = `RRRRLLRR`, `RRLLRRLLLL` = `RRRRLLLLLL`, as exact fractions, box by box.

**The mirror redraw (the claim that had never been checked).** `redraw_chain()` builds the exact transition
matrix of the redraw's loop chain (mirror.c's rule, in the closed system) in rational arithmetic. In all
eight boxes tried (25 to 8,180 states; table "redraw"): every row stays in Omega_Lambda; every column sums
to exactly 1, so **the uniform measure on Omega_Lambda is stationary**; the chain has a single communicating
class, so it is the **only** stationary measure there; and the expected length and home steps of a redrawn
loop, summed over Omega_Lambda, equal the ant's own sums exactly, so under it the redraw has the h and r of
the count. On the larger dynamic set the chain does not stay inside (D = 2, R frozen).

A remark, mine: "no cell first read at an odd colour is read again in the same loop", observed in
docs/mirror.md, follows for the redraw from the theorem's proof: the redraw keeps classes, so the board
with all its redraws applied in advance is certified, the path is that board's loop, and a cell a loop
passes twice has an even colour.

## 3. Step B: the weights

**Statement.** Let tau be a tiling of B (a letter per cell), with N_R and N_L tiles, l(tau) closed strands
of the half-plane picture that pass through B and do not meet the mirror line, and c chords through B.
The number of certified colourings that show tau is

    a^N_R  b^N_L  2^l(tau)  2^(c - 1).

A tile weighs the number of pair-indices showing its letter; a closed loop weighs 2; chords weigh 2 each
but their number is fixed, so they weigh nothing that depends on the tiling (one of them is spent on the
overall flip of labels); the frozen exterior weighs nothing: a loop that runs partly through frozen cells
is a loop like any other, a frozen circle that misses B is not counted. Confirmed tiling by tiling in all
37 boxes (`weights_equal_tilings`).

**Proof.** Fix a symmetric tiling. Strands that touch Lambda are self-mirror (the chords) or come in
mirror pairs (the closed loops of the upper half). A colouring with these letters is certified iff its
parity pattern p is dL for a labelling L of the strands, where dL(cell) is the sum of the labels of its
two strands. (i) dL = 0 only for constant L: two cells with a common side share the strand through it, so
the graph "strands joined by cells" is connected. (ii) If p = dL is symmetric then L + L∘M is constant; it
is 0 on a chord, which is its own image; so L is symmetric. (iii) Symmetric labellings: 2^(l + c); two
give the same p iff they differ by a constant; so 2^(l + c - 1) parity patterns. (iv) Given p, a cell has
a or b colours with its letter and its parity. ∎

**The boundary, against "Opus's model".** Bulk: a^R b^L 2^loops, the four-state Potts model in loop form
with e^K - 1 = 2b/a, as stated there. At the line: a loop that touches it weighs 1 where the others weigh
2 (equivalently its label is free or held, it makes no difference). That is the boundary of the note:
neither wired nor free, each cluster that touches the line (of the lattice of R-corners and of its dual
alike) restricted to half its states.

## 4. The local model, and what h and r are in it

**Heights.** Put H = 0 or 1 on each corner: H(corner) = sum of the labels of the strands between it and
the outer face. For a cell let dR (dL) be the sum of H on its two R-corners (L-corners). An R tile fits
iff dL = 0, and the cell's parity is then dR; an L tile iff dR = 0, parity dL. So a cell weighs
a+b, a, b, 0 for (dR, dL) = 00, 10, 01, 11, and

    2 |Omega_Lambda| = sum over heights of the product of the cell weights

(each board twice, for L and L + 1), with frozen R cells weighing [dL = 0] and the outer face at 0. This is
`SpinBox`: a transfer matrix over columns of corners, exact integers.

**Two sides on one strand.** For a side e let s_e = (-1)^(H on its two ends) = (-1)^label. Labels of
different strands are independent fair bits, so <s_e s_e'> = P(e and e' lie on one strand).

**The loop in terms of the home chord** (g = the side between (0,0) and (1,0), m1 = the side of the line
below (1,0)):

- length of the loop = 4 x (number of vertical sides on the home chord): the loop is the chord and its
  mirror image, each passage has one vertical side and each vertical side on the chord serves two passages;
- home steps = 1 + 2·[g on the home chord] + [the home chord ends at m1]: the steps at (1,0) heading right
  and at (0,1) heading left are the crossings of g and of its mirror image; the step at (1,1) heading down
  is the one crossing of the line downward.

Hence, exactly, in any box: sum of lengths = 2 sum_v Z<s_e0 s_v> over vertical sides v (frozen margin
included), sum of home steps = (Z + 2 Z<s_e0 s_g> + Z<s_e0 s_m1>)/2, Z the sum over heights.

**Checked exactly**: ant = tilings = transfer matrix for |Omega|, sum of lengths, sum of home steps in all
37 boxes; tilings = transfer matrix (two implementations of the two-point sums) in nine boxes of 12 to 18
cells, both frozen letters, four shares (table "tilings against the transfer matrix"); heights summed one
configuration at a time in three tiny boxes.

## 5. Step C: the strip

Hold the heights on the mirror line at 0 (chords label 0, loops free; same law of tilings). Then
<s_v> = P(v lies on a chord). The strip is invariant under x -> x + 2 and every chord starts at exactly one
upward side of the line, one per two columns, so (mass transport)

    E[vertical sides on the home chord] = sum over the vertical sides v of two neighbouring columns of <s_v>.

For the home steps: P(chord ends at m1) = Z[height 1 at home] / Z; and
P(g on the home chord) = rho P(cell (0,0) even) + P(cell (0,0) odd and showing R) / rho, by exchanging the
tile of cell (0,0) (if its far arc closes on itself the R version has one more loop: weights 2a against b).
So h_D and r_D are one-point functions of the dominant eigenvectors (to the right and to the left) of the
two-column transfer matrix. `strip()` in Python, `count_exact.c` for large D: 2^D doubles per vector,
power iteration to an L1 change below 1e-15, sums in 80-bit.

**Checked**: the strip formulas (labels 0, one-point, translation argument) against long boxes x -K..K+1
(labels free, two-point, exact rationals): the difference falls geometrically in K to 1e-12..1e-16 at
K = 32 (tables "strip against long boxes"); with D = 8..10 and K = 24..40 in floating point to 1e-11 and
better. Python against C: 1e-15. Double against 80-bit arithmetic at D = 8, 14, 18, 22: at most 1.4e-16.
Loosening the tolerance a thousandfold moves h by at most 1.8e-13.

## 6. The limit D -> infinity

h_D and r_D for D = 1..24 (25) are in the tables "strip, share of R ..." at the end. The successive
differences fall by a constant factor mu (0.4349897 for 2/3, 0.2969481 for 3/4, 0.578878 for 3/5 and 2/5),
and the ratio itself settles at rate mu, i.e. x_D = x_inf + A mu^D + B mu^(2D) + ... (mu^D is the chance
that a chord reaches row D). Aitken's extrapolation removes the first term, applied twice the second.

Error budget (table "limits"):

- unextrapolated, at the last depth: 0.3707339814680 (2/3, D = 24), 0.2477832732273 (3/5, D = 25), with
  missing geometric tails of 5e-10 and 2.5e-7: for 3/5 and 2/5 the seventh digit needs the first
  extrapolation;
- extrapolated once and twice differ by 5e-13 (3/5, 2/5) and less than 1e-14 (2/3, 3/4) at the last
  depth; the same extrapolation stopped 2, 4, 6, 8 rows early gives the same limit within 2e-14, 2e-13
  and 4e-12 for 3/5, and within 1e-15 for 2/3 and 3/4 (`stopped_early` in the data file);
- a second way to cut the half-plane off (no frozen cells, strands simply end at the top; D = 1..22)
  converges to the same limit within 1e-15 (2/3, 3/4) and 5e-13 (3/5, 2/5);
- **prediction, then computation**: from D <= 24 I wrote down what D = 25 should give for 3/5
  (h = 0.24778327322725452, r = 0.07325241441285316, stored under `prediction`); the program then gave
  values that differ from these by -3e-17 and 0, where the step from D = 24 to 25 was -1.8e-7.
  (D = 25 for 2/5 and 2/3 and D = 26 for 3/5 were predicted too; those runs were cancelled when I was
  asked to wrap up, so their predictions stand unchecked in the data file.)
- rounding: 1.4e-16 per value, amplified by the extrapolation to a few 1e-15.

## 7. Validation asked for

1. **Transfer matrix = brute force, exactly**: sections 2 and 4; 37 boxes with the ant, 9 larger with
   tilings.
2. **Simulations**: table "against the simulations". Walled redraw: within 0.9 standard errors for 2/3,
   3/5 and 3/4, and 2.9 below for 2/5 (h); mirror redraw within 1.7 everywhere.
3. **Details that should not matter.** Position of home: in a box 40 wide and 6 deep, h and r are the
   strip's to 1e-8 with home in the middle and move away only within about ten columns of an end (table
   "home position"). Frozen letter: boxes x -K..K+1 with D = K, both letters (table "frozen letter"): the
   gap in h closes geometrically, to 8e-6 at K = 18 for rho = 2/3 and 5e-4 for 2/5, and the box with the
   majority letter frozen is by then within 1.1e-7 (2/3) and 1.2e-5 (2/5) of the limits above.
   **But** on the strip with the minority letter frozen (L for 2/3, R for
   2/5) the limit of long-then-deep is another number: home steps per loop still tend to 3.6366 (2/3), but
   steps per loop to 22.90 instead of 9.81 (table "strip with the minority letter frozen"). Reason: an
   interface strand runs along the top; in an infinite strip it is cut into rare chords of enormous length
   whose contribution to the mean loop length does not vanish. With home far from every edge of a box that
   strand is never the home chord, and the frozen letter does not matter. For rho = 2/5 I therefore used
   L frozen; r(2/5) = r(3/5) to every digit is a check of it.
4. **Two rules, one rho**: automatic here (only a/b enters), and confirmed by the ant in section 2.6.

## 8. Against the ants

At 10^9 steps (values given to me): table "against the simulations"; the ants are 4e-6 (2/3), 7e-7 (3/4),
2e-6 (3/5) above and 3e-6 (2/5) below the count in h. At 10^11 steps (the coordinator's values, which I
did not compute), ant minus count:

| rule | rho | h: ant - count | r: ant - count |
|---|---|---|---|
| `RRRRLL` | 2/3 | +4.3e-7 | +1.4e-7 |
| `RRRRRRLLRRLL` | 2/3 | +1.5e-7 | +1.7e-8 |
| `RRLLRRLLLL` | 2/5 | +3.6e-8 | -4.1e-8 |
| `RRRRLLLLLL` | 2/5 | +7.5e-7 | +2.4e-7 |

## 9. Extras (not asked for)

- **Rows.** `steps_by_row` in the data file: expected steps of a loop in each row under the count. Fitted
  as the README fits its "rows" factor (rows 3 to 12 from the busiest, through `slow.window_factor`) it
  gives 2.30046 (2/3), 3.36811 (3/4), 1.73105 (3/5, 2/5), 4.40172 (4/5), 1.52791 (4/7); the README's
  table has 2.3008, 3.3690, 1.7311 and 1.7310, 4.3985, 1.5279 for the ants (read from its table, not
  recomputed; that the definitions correspond is my reading). Far from home the factor tends to 1/mu:
  2.298905, 3.367591, 1.727480.

## 10. Run times (2 cores, shared with two other long jobs; `nice -n 5`)

Brute force: 37 boxes, the largest 512 s (10 million colourings), the others 0 to 75 s. Redraw chains:
110 s. Bridge checks: about 140 s, and 315 s more for the frozen-letter boxes up to K = 18. C program: D = 20 in 3 to 4 s, D = 22 in 13 to 20 s, D = 24 in 68 to
115 s, D = 25 in 324 s (wall, with four jobs on two cores). Tests: 21, about 15 s.

Compile: `gcc -O3 -march=native -o count_exact count_exact.c -lm` (the binary `count_exact` is in the
repository directory and is not in `.gitignore`; I did not edit `.gitignore` or the Makefile).
Commands: `python3 count_exact.py boxes [RULES|big] | redraw | bridge [PARTS] | rounding |
strip SHARES|all DMIN DMAX [TOP] | predict SHARE DEPTHS | compare | final | tables`.

## 11. What I am not sure of

- That the limit of large boxes is unique and equals the strip limit with the majority letter frozen: it is
  what one expects of this model away from rho = 1/2, and the boxes with either letter frozen head for it,
  but the boxes themselves reach only 1e-7 (2/3) and 1e-5 (2/5) of it. The 12 digits are digits of the strip limit.
- The extrapolation is empirical: geometric to many digits, two cut-offs agreeing, one prediction borne
  out. I have no proof that x_D is a power series in mu^D.
- The proofs in sections 3 to 5 are mine and short; the brute force confirms each statement on every box
  it could reach, which is not a proof for all boxes.
- The dynamic set: I characterised the certified part exactly, and the rest only as "other charge
  sectors"; I did not classify which of those sectors stay symmetric.
- The boundary in Potts language ("two of four states") is my translation of "loops at the line weigh 1";
  the loop statement is the exact one.
- The frozen-letter table for rho = 2/5 is the weakest check (slow convergence). The deepest strips
  planned (D = 25 for 2/5 and 2/3, D = 26 for 3/5) were cancelled when I was asked to stop; only D = 25
  for 3/5 was done.
- The README comparison in section 9 rests on my reading of how its factor is defined.

## Appendix: tables (printed by `python3 count_exact.py tables` from `data/count_exact.json`)

### boxes

| rule | box | frozen | cells | symmetric | with a symmetric image | dynamic set | certified = Ω_Λ | chords | Ω_Λ factorised | h_Λ | r_Λ | h_Λ, r_Λ | all checks | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `RRRRLL` | x 0..1, D 1 | R | 2 | 36 | 36 | 36 | 25 | 1 | 5^2 | 5/9 | 5/36 | 0.555556, 0.138889 | yes | 0.0 |
| `RRRRLL` | x -1..1, D 1 | R | 3 | 216 | 216 | 216 | 130 | 2 | 2 · 5 · 13 | 245/436 | 65/436 | 0.561927, 0.149083 | yes | 0.0 |
| `RRRRLL` | x 0..2, D 1 | R | 3 | 216 | 216 | 216 | 130 | 2 | 2 · 5 · 13 | 255/484 | 65/484 | 0.526860, 0.134298 | yes | 0.0 |
| `RRRRLL` | x -1..2, D 1 | R | 4 | 1,296 | 1,296 | 1,296 | 676 | 3 | 2^2 · 13^2 | 625/1172 | 169/1172 | 0.533276, 0.144198 | yes | 0.0 |
| `RRRRLL` | x -2..1, D 1 | R | 4 | 1,296 | 1,296 | 1,296 | 650 | 2 | 2 · 5^2 · 13 | 245/436 | 65/436 | 0.561927, 0.149083 | yes | 0.0 |
| `RRRRLL` | x -2..3, D 1 | R | 6 | 46,656 | 46,656 | 46,656 | 16,900 | 3 | 2^2 · 5^2 · 13^2 | 3125/5956 | 845/5956 | 0.524681, 0.141874 | yes | 1.6 |
| `RRRRLL` | x 0..1, D 2 | R | 4 | 1,296 | 1,182 | 818 | 314 | 1 | 2 · 157 | 1/2 | 157/1252 | 0.500000, 0.125399 | yes | 0.0 |
| `RRRRLL` | x -1..1, D 2 | R | 6 | 46,656 | 41,400 | 13,560 | 8,180 | 2 | 2^2 · 5 · 409 | 7675/15548 | 2045/15548 | 0.493633, 0.131528 | yes | 1.6 |
| `RRRRLL` | x 0..2, D 2 | R | 6 | 46,656 | 40,490 | 13,956 | 8,180 | 2 | 2^2 · 5 · 409 | 725/1612 | 2045/17732 | 0.449752, 0.115328 | yes | 1.6 |
| `RRRRLL` | x -1..2, D 2 | R | 8 | 1,679,616 | 1,505,664 | 352,224 | 213,400 | 3 | 2^3 · 5^2 · 11 · 97 | 19595/43924 | 5335/43924 | 0.446111, 0.121460 | yes | 75.1 |
| `RRRRLL` | x -2..1, D 2 | R | 8 | 1,679,616 | 1,434,410 | 116,076 | 102,952 | 2 | 2^3 · 17 · 757 | 48151/98084 | 12869/98084 | 0.490916, 0.131204 | yes | 58.9 |
| `RRRRLL` | x 0..1, D 3 | R | 6 | 46,656 | 40,872 | 27,698 | 7,850 | 1 | 2 · 5^2 · 157 | 1565/3234 | 785/6468 | 0.483921, 0.121367 | yes | 1.2 |
| `RRRRLL` | x 0..1, D 4 | R | 8 | 1,679,616 | 1,430,184 | 633,064 | 98,596 | 1 | 2^2 · 157^2 | 49141/102338 | 24649/204676 | 0.480183, 0.120429 | yes | 44.3 |
| `RRRRLL` | x 0..1, D 1 | L | 2 | 36 | 34 | 20 | 20 | 2 | 2^2 · 5 | 13/28 | 5/28 | 0.464286, 0.178571 | yes | 0.0 |
| `RRRRLL` | x -1..1, D 2 | L | 6 | 46,656 | 38,352 | 4,800 | 3,200 | 2 | 2^7 · 5^2 | 73/268 | 25/268 | 0.272388, 0.093284 | yes | 1.0 |
| `RRRRLL` | x 0..1, D 3 | L | 6 | 46,656 | 41,280 | 3,040 | 3,040 | 2 | 2^5 · 5 · 19 | 247/772 | 95/772 | 0.319948, 0.123057 | yes | 0.9 |
| `RRLLRR` | x -1..1, D 2 | R | 6 | 46,656 | 41,400 | 13,560 | 8,180 | 2 | 2^2 · 5 · 409 | 7675/15548 | 2045/15548 | 0.493633, 0.131528 | yes | 1.1 |
| `RRLLLL` | x -1..1, D 2 | R | 6 | 46,656 | 38,352 | 4,800 | 3,200 | 2 | 2^7 · 5^2 | 31/134 | 25/268 | 0.231343, 0.093284 | yes | 0.9 |
| `RRLLLL` | x 0..1, D 3 | L | 6 | 46,656 | 44,928 | 29,448 | 8,164 | 2 | 2^2 · 13 · 157 | 785/2981 | 2041/11924 | 0.263334, 0.171167 | yes | 1.4 |
| `RRRRRRLL` | x 0..1, D 2 | R | 4 | 4,096 | 3,902 | 2,950 | 1,202 | 1 | 2 · 601 | 1201/2002 | 601/4004 | 0.599900, 0.150100 | yes | 0.1 |
| `RRRRRRLL` | x -1..1, D 2 | R | 6 | 262,144 | 244,384 | 107,120 | 60,130 | 2 | 2 · 5 · 7 · 859 | 2009/3386 | 30065/196388 | 0.593325, 0.153090 | yes | 9.8 |
| `RRRRRRLL` | x 0..1, D 3 | R | 6 | 262,144 | 243,680 | 182,626 | 58,898 | 1 | 2 · 7^2 · 601 | 8407/14214 | 4207/28428 | 0.591459, 0.147988 | yes | 10.8 |
| `RRRRLLRR` | x 0..1, D 3 | R | 6 | 262,144 | 243,680 | 182,626 | 58,898 | 1 | 2 · 7^2 · 601 | 8407/14214 | 4207/28428 | 0.591459, 0.147988 | yes | 10.9 |
| `RRRRLLRRLL` | x 0..1, D 2 | R | 4 | 10,000 | 8,012 | 3,032 | 2,072 | 1 | 2^3 · 7 · 37 | 257/599 | 259/2396 | 0.429048, 0.108097 | yes | 0.3 |
| `RRRRLLRRLL` | x -1..1, D 2 | R | 6 | 1,000,000 | 845,640 | 176,960 | 141,568 | 2 | 2^8 · 7 · 79 | 998/2351 | 553/4702 | 0.424500, 0.117610 | yes | 41.8 |
| `RRRRLLRRLL` | x 0..1, D 3 | R | 6 | 1,000,000 | 801,200 | 303,200 | 132,608 | 1 | 2^9 · 7 · 37 | 257/633 | 259/2532 | 0.406003, 0.102291 | yes | 42.6 |
| `RRRRRRLLLL` | x 0..1, D 2 | R | 4 | 10,000 | 8,688 | 3,632 | 2,072 | 1 | 2^3 · 7 · 37 | 257/599 | 259/2396 | 0.429048, 0.108097 | yes | 0.3 |
| `RRRRRRLLLL` | x -1..1, D 2 | R | 6 | 1,000,000 | 893,480 | 193,960 | 141,568 | 2 | 2^8 · 7 · 79 | 998/2351 | 553/4702 | 0.424500, 0.117610 | yes | 33.4 |
| `RRRRRRLLLL` | x 0..1, D 3 | R | 6 | 1,000,000 | 868,800 | 363,200 | 132,608 | 1 | 2^9 · 7 · 37 | 257/633 | 259/2532 | 0.406003, 0.102291 | yes | 36.0 |
| `RRLLRRLLLL` | x 0..1, D 2 | R | 4 | 10,000 | 6,448 | 1,454 | 1,322 | 1 | 2 · 661 | 1241/4802 | 661/9604 | 0.258434, 0.068825 | yes | 0.2 |
| `RRLLRRLLLL` | x -1..1, D 2 | R | 6 | 1,000,000 | 798,500 | 113,240 | 79,268 | 2 | 2^2 · 7 · 19 · 149 | 56399/210908 | 19817/210908 | 0.267410, 0.093960 | yes | 32.4 |
| `RRRRLLLLLL` | x -1..1, D 2 | R | 6 | 1,000,000 | 873,660 | 113,240 | 79,268 | 2 | 2^2 · 7 · 19 · 149 | 56399/210908 | 19817/210908 | 0.267410, 0.093960 | yes | 31.7 |
| `RRLLRRLLLL` | x -1..1, D 2 | L | 6 | 1,000,000 | 845,640 | 176,960 | 141,568 | 2 | 2^8 · 7 · 79 | 973/4702 | 553/4702 | 0.206933, 0.117610 | yes | 35.0 |
| `RRLL` | x -1..2, D 2 | R | 8 | 65,536 | 54,212 | 7,744 | 4,356 | 3 | 2^2 · 3^2 · 11^2 | 561/2030 | 363/4060 | 0.276355, 0.089409 | yes | 2.5 |
| `RRLL` | x -1..1, D 3 | R | 9 | 262,144 | 191,218 | 8,096 | 6,006 | 2 | 2 · 3 · 7 · 11 · 13 | 9855/33076 | 3003/33076 | 0.297950, 0.090791 | yes | 11.0 |
| `RRRRRRRRLLLL` | x 0..1, D 2 | R | 4 | 20,736 | 18,904 | 9,888 | 5,024 | 1 | 2^5 · 157 | 1/2 | 157/1252 | 0.500000, 0.125399 | yes | 0.6 |
| `RRRRLL` | x -1..1, D 3 | R | 9 | 10,077,696 | 8,511,408 | 727,224 | 513,880 | 2 | 2^3 · 5 · 29 · 443 | 9641/20332 | 12847/101660 | 0.474179, 0.126372 | yes | 512.3 |

### colourings round home

| rule | box | by heading: up, right, down, left |
|---|---|---|
| `RRRRLL` | x 0..1, D 1 | 25 + 25 + 25 + 25 = 100 |
| `RRRRLL` | x -1..1, D 1 | 30 + 25 + 25 + 25 = 105 |
| `RRRRLL` | x 0..2, D 1 | 30 + 30 + 25 + 30 = 115 |
| `RRRRLL` | x -1..2, D 1 | 36 + 30 + 25 + 30 = 121 |
| `RRRRLL` | x -2..1, D 1 | 30 + 25 + 25 + 25 = 105 |
| `RRRRLL` | x -2..3, D 1 | 36 + 30 + 25 + 30 = 121 |
| `RRRRLL` | x 0..1, D 2 | 26 + 27 + 31 + 27 = 111 |
| `RRRRLL` | x -1..1, D 2 | 34 + 29 + 31 + 29 = 123 |
| `RRRRLL` | x 0..2, D 2 | 34 + 32 + 31 + 32 = 129 |
| `RRRRLL` | x -1..2, D 2 | 36 + 32 + 31 + 32 = 131 |
| `RRRRLL` | x -2..1, D 2 | 34 + 29 + 31 + 29 = 123 |
| `RRRRLL` | x 0..1, D 3 | 26 + 27 + 31 + 27 = 111 |
| `RRRRLL` | x 0..1, D 4 | 26 + 27 + 31 + 27 = 111 |
| `RRRRRRLL` | x 0..1, D 2 | 50 + 52 + 57 + 52 = 211 |
| `RRRRRRLL` | x -1..1, D 2 | 61 + 55 + 57 + 55 = 228 |
| `RRRRRRLL` | x 0..1, D 3 | 50 + 52 + 57 + 52 = 211 |
| `RRLLRRLLLL` | x 0..1, D 2 | 58 + 55 + 79 + 55 = 247 |
| `RRLLRRLLLL` | x -1..1, D 2 | 94 + 61 + 79 + 61 = 295 |
| `RRRRLL` | x -1..1, D 3 | 34 + 29 + 31 + 29 = 123 |

### redraw

| rule | box | frozen | states (Ω_Λ) | stays in Ω_Λ | every column sums to 1 | communicating classes | steps and home steps of the redrawn loops, summed, equal the ant's | dynamic set: states, stays, stationary | seconds |
|---|---|---|---|---|---|---|---|---|---|
| `RRRRLL` | x 0..1, D 1 | R | 25 | True | True (min 1, max 1) | 1 | True (180, 100) | 36, True, True | 0.0 |
| `RRRRLL` | x -1..1, D 1 | R | 130 | True | True (min 1, max 1) | 1 | True (872, 490) | 216, True, True | 0.1 |
| `RRRRLL` | x 0..1, D 2 | R | 314 | True | True (min 1, max 1) | 1 | True (2504, 1252) | 818, False, False | 0.6 |
| `RRRRLL` | x -1..1, D 2 | R | 8,180 | True | True (min 1, max 1) | 1 | True (62192, 30700) | 13560, False, False | 32.2 |
| `RRRRLL` | x 0..2, D 2 | R | 8,180 | True | True (min 1, max 1) | 1 | True (70928, 31900) | 13956, False, False | 40.3 |
| `RRRRLL` | x 0..1, D 2 | L | 320 | True | True (min 1, max 1) | 1 | True (2304, 832) | 720, True, True | 0.3 |
| `RRLLRRLLLL` | x 0..1, D 2 | R | 1,322 | True | True (min 1, max 1) | 1 | True (19208, 4964) | 1454, False, False | 18.3 |
| `RRRRLLRRLL` | x 0..1, D 2 | R | 2,072 | True | True (min 1, max 1) | 1 | True (19168, 8224) | 3032, False, False | 17.0 |

### tilings against the transfer matrix

| a, b | box | frozen | cells | tilings | Ω_Λ | h_Λ | r_Λ | equal | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 2, 1 | x -2..3, D 2 | R | 12 | 4,096 | 33,807,968 | 3864647/8946796 | 1056499/8946796 | True | 0.1 |
| 2, 1 | x -1..2, D 3 | R | 12 | 4,096 | 33,700,064 | 3865291/9148244 | 1053127/9148244 | True | 0.1 |
| 2, 1 | x -2..3, D 3 | R | 18 | 262,144 | 133,618,640,000 | 762858125/1894575076 | 208779125/1894575076 | True | 7.2 |
| 2, 1 | x -1..2, D 4 | R | 16 | 65,536 | 10,587,905,600 | 121433705/293257228 | 33087205/293257228 | True | 1.8 |
| 3, 2 | x -2..3, D 3 | R | 18 | 262,144 | 695,484,220,178,432 | 4558072849/14621818309 | 2653061753/29243636618 | True | 7.6 |
| 2, 3 | x -2..3, D 3 | R | 18 | 262,144 | 161,504,709,871,232 | 405905960887/2832163608412 | 180250792267/2832163608412 | True | 7.1 |
| 2, 3 | x -1..4, D 3 | L | 18 | 262,144 | 695,484,220,178,432 | 1190008019/6049030517 | 2653061753/24196122068 | True | 10.1 |
| 3, 1 | x -3..2, D 3 | L | 18 | 262,144 | 2,643,593,429,000 | 121724468785/357805761334 | 66089835725/715611522668 | True | 9.9 |
| 1, 1 | x -2..3, D 3 | R | 18 | 262,144 | 20,158,056 | 2464383/11964308 | 839919/11964308 | True | 8.8 |

### strip against long boxes (exact rationals)

| share of R | D | box x -K..K+1, K | cells | h box - h strip | r box - r strip |
|---|---|---|---|---|---|
| 2/3 | 1 | 4 | 10 | 1.61e-04 | 4.36e-05 |
| 2/3 | 1 | 8 | 18 | 9.55e-07 | 2.58e-07 |
| 2/3 | 1 | 16 | 34 | 3.34e-11 | 9.04e-12 |
| 2/3 | 1 | 24 | 50 | 1.11e-15 | 3.05e-16 |
| 2/3 | 1 | 32 | 66 | 0.00e+00 | -2.78e-17 |
| 2/3 | 2 | 4 | 20 | 7.91e-04 | 2.04e-04 |
| 2/3 | 2 | 8 | 36 | 1.40e-05 | 3.82e-06 |
| 2/3 | 2 | 16 | 68 | 4.51e-09 | 1.24e-09 |
| 2/3 | 2 | 24 | 100 | 1.45e-12 | 3.98e-13 |
| 2/3 | 2 | 32 | 132 | 5.00e-16 | 1.39e-16 |
| 2/3 | 3 | 4 | 30 | 1.40e-03 | 3.49e-04 |
| 2/3 | 3 | 8 | 54 | 3.51e-05 | 9.43e-06 |
| 2/3 | 3 | 16 | 102 | 2.44e-08 | 6.70e-09 |
| 2/3 | 3 | 24 | 150 | 1.71e-11 | 4.71e-12 |
| 2/3 | 3 | 32 | 198 | 1.20e-14 | 3.32e-15 |
| 3/5 | 2 | 4 | 20 | 2.23e-03 | 6.14e-04 |
| 3/5 | 2 | 8 | 36 | 9.87e-05 | 2.87e-05 |
| 3/5 | 2 | 16 | 68 | 1.97e-07 | 5.76e-08 |
| 3/5 | 2 | 24 | 100 | 3.95e-10 | 1.15e-10 |
| 3/5 | 2 | 32 | 132 | 7.89e-13 | 2.30e-13 |
| 2/5 | 2 | 4 | 20 | 2.68e-03 | 1.50e-03 |
| 2/5 | 2 | 8 | 36 | 1.18e-04 | 6.57e-05 |
| 2/5 | 2 | 16 | 68 | 2.36e-07 | 1.31e-07 |
| 2/5 | 2 | 24 | 100 | 4.72e-10 | 2.63e-10 |
| 2/5 | 2 | 32 | 132 | 9.44e-13 | 5.25e-13 |
| 3/4 | 3 | 4 | 30 | 2.50e-04 | 5.99e-05 |
| 3/4 | 3 | 8 | 54 | 1.45e-06 | 3.69e-07 |
| 3/4 | 3 | 16 | 102 | 5.44e-11 | 1.42e-11 |
| 3/4 | 3 | 24 | 150 | 2.11e-15 | 5.55e-16 |
| 3/4 | 3 | 32 | 198 | 0.00e+00 | 0.00e+00 |

### strip against long boxes (floating point)

| share of R | D | K | cells | h box - h strip | r box - r strip |
|---|---|---|---|---|---|
| 2/3 | 8 | 30 | 496 | 1.46e-12 | 4.02e-13 |
| 3/5 | 8 | 40 | 656 | 2.84e-11 | 8.39e-12 |
| 2/5 | 8 | 40 | 656 | 2.64e-11 | 1.44e-11 |
| 3/4 | 10 | 24 | 500 | 1.64e-14 | 4.27e-15 |

### home position

| share of R | D | box | h | r | h - strip | r - strip |
|---|---|---|---|---|---|---|
| 2/3 | 6 | x 0..39 | 0.386089093 | 0.099298855 | +1.36e-02 | -3.13e-03 |
| 2/3 | 6 | x -2..37 | 0.374165113 | 0.102553944 | +1.68e-03 | +1.26e-04 |
| 2/3 | 6 | x -6..33 | 0.372517094 | 0.102432489 | +2.85e-05 | +4.15e-06 |
| 2/3 | 6 | x -12..27 | 0.372488666 | 0.102428346 | +5.58e-08 | +6.36e-09 |
| 2/3 | 6 | x -19..20 | 0.372488620 | 0.102428342 | +9.02e-09 | +2.47e-09 |
| 2/3 | 6 | x -26..13 | 0.372491625 | 0.102429165 | +3.01e-06 | +8.25e-07 |
| 2/3 | 6 | x -32..7 | 0.372929415 | 0.102547952 | +4.41e-04 | +1.20e-04 |
| 2/3 | 6 | x -38..1 | 0.455075390 | 0.122085531 | +8.26e-02 | +1.97e-02 |
| 2/5 | 6 | x 0..39 | 0.259094089 | 0.149255804 | +1.21e-01 | +7.36e-02 |
| 2/5 | 6 | x -2..37 | 0.162090606 | 0.088989908 | +2.37e-02 | +1.33e-02 |
| 2/5 | 6 | x -6..33 | 0.140574668 | 0.076863279 | +2.20e-03 | +1.21e-03 |
| 2/5 | 6 | x -12..27 | 0.138447852 | 0.075689787 | +7.51e-05 | +4.12e-05 |
| 2/5 | 6 | x -19..20 | 0.138374236 | 0.075649421 | +1.48e-06 | +8.10e-07 |
| 2/5 | 6 | x -26..13 | 0.138372478 | 0.075648541 | -2.79e-07 | -7.01e-08 |
| 2/5 | 6 | x -32..7 | 0.138360358 | 0.075648970 | -1.24e-05 | +3.59e-07 |
| 2/5 | 6 | x -38..1 | 0.136691123 | 0.076277173 | -1.68e-03 | +6.29e-04 |

### frozen letter

| share of R | box x -K..K+1, D = K | cells | h, R frozen | h, L frozen | gap | r, R frozen | r, L frozen | gap | h - limit: R, L | r - limit: R, L |
|---|---|---|---|---|---|---|---|---|---|---|
| 2/3 | 2 | 12 | 0.4319588 | 0.3002745 | +1.3e-01 | 0.1180869 | 0.0964847 | +2.2e-02 | +6.1e-02, -7.0e-02 | +1.6e-02, -5.5e-03 |
| 2/3 | 4 | 40 | 0.3821147 | 0.3019105 | +8.0e-02 | 0.1050239 | 0.0860025 | +1.9e-02 | +1.1e-02, -6.9e-02 | +3.1e-03, -1.6e-02 |
| 2/3 | 6 | 84 | 0.3729580 | 0.3377971 | +3.5e-02 | 0.1025521 | 0.0935402 | +9.0e-03 | +2.2e-03, -3.3e-02 | +6.1e-04, -8.4e-03 |
| 2/3 | 8 | 144 | 0.3711669 | 0.3600377 | +1.1e-02 | 0.1020645 | 0.0991352 | +2.9e-03 | +4.3e-04, -1.1e-02 | +1.2e-04, -2.8e-03 |
| 2/3 | 10 | 220 | 0.3708177 | 0.3678699 | +2.9e-03 | 0.1019691 | 0.1011835 | +7.9e-04 | +8.4e-05, -2.9e-03 | +2.3e-05, -7.6e-04 |
| 2/3 | 12 | 312 | 0.3707501 | 0.3700337 | +7.2e-04 | 0.1019505 | 0.1017583 | +1.9e-04 | +1.6e-05, -7.0e-04 | +4.4e-06, -1.9e-04 |
| 2/3 | 14 | 420 | 0.3707371 | 0.3705708 | +1.7e-04 | 0.1019470 | 0.1019021 | +4.5e-05 | +3.1e-06, -1.6e-04 | +8.5e-07, -4.4e-05 |
| 2/3 | 16 | 544 | 0.3707346 | 0.3706971 | +3.7e-05 | 0.1019463 | 0.1019361 | +1.0e-05 | +6.0e-07, -3.7e-05 | +1.6e-07, -1.0e-05 |
| 2/3 | 18 | 684 | 0.3707341 | 0.3707258 | +8.3e-06 | 0.1019462 | 0.1019439 | +2.2e-06 | +1.1e-07, -8.2e-06 | +3.1e-08, -2.2e-06 |
| 2/5 | 2 | 12 | 0.1896499 | 0.1917561 | -2.1e-03 | 0.0789355 | 0.1067652 | -2.8e-02 | +5.6e-02, +5.8e-02 | +5.7e-03, +3.4e-02 |
| 2/5 | 4 | 40 | 0.1178269 | 0.1528338 | -3.5e-02 | 0.0586323 | 0.0837342 | -2.5e-02 | -1.6e-02, +1.9e-02 | -1.5e-02, +1.0e-02 |
| 2/5 | 6 | 84 | 0.1060088 | 0.1405630 | -3.5e-02 | 0.0562436 | 0.0768642 | -2.1e-02 | -2.8e-02, +6.6e-03 | -1.7e-02, +3.6e-03 |
| 2/5 | 8 | 144 | 0.1114768 | 0.1363149 | -2.5e-02 | 0.0603903 | 0.0745184 | -1.4e-02 | -2.3e-02, +2.3e-03 | -1.3e-02, +1.3e-03 |
| 2/5 | 10 | 220 | 0.1204780 | 0.1348175 | -1.4e-02 | 0.0656752 | 0.0736954 | -8.0e-03 | -1.4e-02, +8.1e-04 | -7.6e-03, +4.4e-04 |
| 2/5 | 12 | 312 | 0.1272203 | 0.1342910 | -7.1e-03 | 0.0694809 | 0.0734067 | -3.9e-03 | -6.8e-03, +2.8e-04 | -3.8e-03, +1.5e-04 |
| 2/5 | 14 | 420 | 0.1309549 | 0.1341070 | -3.2e-03 | 0.0715626 | 0.0733059 | -1.7e-03 | -3.1e-03, +9.8e-05 | -1.7e-03, +5.4e-05 |
| 2/5 | 16 | 544 | 0.1327200 | 0.1340431 | -1.3e-03 | 0.0725409 | 0.0732709 | -7.3e-04 | -1.3e-03, +3.4e-05 | -7.1e-04, +1.9e-05 |
| 2/5 | 18 | 684 | 0.1334854 | 0.1340210 | -5.4e-04 | 0.0729637 | 0.0732587 | -3.0e-04 | -5.2e-04, +1.2e-05 | -2.9e-04, +6.4e-06 |

### strip with the minority letter frozen

| share of R | frozen | D | home steps per loop | steps per loop | h | r |
|---|---|---|---|---|---|---|
| 2/3 | L | 4 | 3.524302 | 20.9858 | 0.167937 | 0.047651 |
| 2/3 | L | 8 | 3.632345 | 22.8284 | 0.159115 | 0.043805 |
| 2/3 | L | 12 | 3.636416 | 22.9008 | 0.158790 | 0.043667 |
| 2/3 | L | 16 | 3.636562 | 22.9034 | 0.158778 | 0.043662 |
| 2/5 | R | 4 | 1.967117 | 22.4671 | 0.087556 | 0.044510 |
| 2/5 | R | 8 | 1.841948 | 28.9334 | 0.063662 | 0.034562 |
| 2/5 | R | 12 | 1.830754 | 29.9150 | 0.061198 | 0.033428 |
| 2/5 | R | 16 | 1.829568 | 30.0293 | 0.060926 | 0.033301 |

### rounding

| share of R | D | h: double - 80 bit | r: double - 80 bit | h: tolerance 1e-12 - 1e-15 | h: Python - C |
|---|---|---|---|---|---|
| 2/3 | 8 | +1.1e-16 | +2.8e-17 | -7.2e-14 | +2.8e-16 |
| 2/3 | 14 | +0.0e+00 | +0.0e+00 | +4.9e-14 | -7.5e-15 |
| 2/3 | 18 | +1.1e-16 | +2.8e-17 | +5.6e-14 |  |
| 2/3 | 22 | +1.1e-16 | +4.2e-17 | +5.8e-14 |  |
| 3/4 | 8 | +0.0e+00 | +0.0e+00 | +1.1e-14 | -5.6e-16 |
| 3/4 | 14 | -1.1e-16 | -2.8e-17 | +2.1e-14 | +1.8e-15 |
| 3/4 | 18 | -1.1e-16 | -2.8e-17 | +2.2e-14 |  |
| 3/5 | 8 | +0.0e+00 | +0.0e+00 | -4.0e-14 | +7.8e-16 |
| 3/5 | 14 | -2.8e-17 | +0.0e+00 | -4.6e-15 | -1.7e-16 |
| 3/5 | 18 | +1.4e-16 | +4.2e-17 | +1.7e-13 |  |
| 3/5 | 22 | -8.3e-17 | -2.8e-17 | +1.8e-13 |  |
| 2/5 | 8 | +0.0e+00 | +0.0e+00 | -2.1e-14 | +3.6e-16 |
| 2/5 | 14 | +0.0e+00 | +0.0e+00 | -3.4e-15 | -1.1e-16 |
| 2/5 | 18 | +1.1e-16 | +4.2e-17 | +9.0e-14 |  |

### strip, share of R 2/3 (a = 2, b = 1, frozen R)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.522575250836120 | 0.141304347826087 |  |  |  | | | | 0.0 |
| 2 | 0.425590233645695 | 0.116720584184816 | -9.699e-02 |  |  | | | | 0.0 |
| 3 | 0.393017094795898 | 0.108024059632473 | -3.257e-02 | 0.3358574 |  | | | | 0.0 |
| 4 | 0.380162317962171 | 0.104530183460220 | -1.285e-02 | 0.3946435 |  | | | | 0.0 |
| 5 | 0.374787804584088 | 0.103059322327903 | -5.375e-03 | 0.4180946 | 0.370926256896299 | 0.370738806134169 | 0.101989912349304 | 0.101947457513137 | 0.0 |
| 6 | 0.372488610601153 | 0.102428339990701 | -2.299e-03 | 0.4277958 | 0.370769669479297 | 0.370734601328702 | 0.101954296935709 | 0.101946284841421 | 0.0 |
| 7 | 0.371495593513321 | 0.102155505511313 | -9.930e-04 | 0.4318979 | 0.370740655234727 | 0.370734056461867 | 0.101947662154109 | 0.101946143197349 | 0.0 |
| 8 | 0.371064967530133 | 0.102037132377415 | -4.306e-04 | 0.4336542 | 0.370735234830121 | 0.370733989556518 | 0.101946415837401 | 0.101946127572493 | 0.0 |
| 9 | 0.370877898796469 | 0.101985699217008 | -1.871e-04 | 0.4344112 | 0.370734217131551 | 0.370733981887506 | 0.101946180677465 | 0.101946125987434 | 0.0 |
| 10 | 0.370796572782224 | 0.101963337279749 | -8.133e-05 | 0.4347387 | 0.370734025491694 | 0.370733981032585 | 0.101946136206528 | 0.101946125835378 | 0.01 |
| 11 | 0.370761205670389 | 0.101953612142416 | -3.537e-05 | 0.4348807 | 0.370733989341583 | 0.370733980936973 | 0.101946127787461 | 0.101946125821385 | 0.0 |
| 12 | 0.370745823017137 | 0.101949382201077 | -1.538e-05 | 0.4349423 | 0.370733982515175 | 0.370733980926023 | 0.101946126192785 | 0.101946125820152 | 0.01 |
| 13 | 0.370739132038588 | 0.101947542294743 | -6.691e-06 | 0.4349691 | 0.370733981225255 | 0.370733980924723 | 0.101946125890667 | 0.101946125820051 | 0.02 |
| 14 | 0.370736221591948 | 0.101946741968603 | -2.910e-06 | 0.4349807 | 0.370733980981406 | 0.370733980924562 | 0.101946125833425 | 0.101946125820044 | 0.02 |
| 15 | 0.370734955589063 | 0.101946393837675 | -1.266e-06 | 0.4349858 | 0.370733980935295 | 0.370733980924542 | 0.101946125822579 | 0.101946125820044 | 0.05 |
| 16 | 0.370734404893034 | 0.101946242404826 | -5.507e-07 | 0.4349880 | 0.370733980926573 | 0.370733980924539 | 0.101946125820524 | 0.101946125820044 | 0.1 |
| 17 | 0.370734165346358 | 0.101946176533197 | -2.395e-07 | 0.4349889 | 0.370733980924923 | 0.370733980924538 | 0.101946125820135 | 0.101946125820044 | 0.23 |
| 18 | 0.370734061146106 | 0.101946147879737 | -1.042e-07 | 0.4349893 | 0.370733980924611 | 0.370733980924538 | 0.101946125820061 | 0.101946125820044 | 0.6 |
| 19 | 0.370734015820088 | 0.101946135415782 | -4.533e-08 | 0.4349895 | 0.370733980924552 | 0.370733980924538 | 0.101946125820047 | 0.101946125820044 | 1.35 |
| 20 | 0.370733996103741 | 0.101946129994090 | -1.972e-08 | 0.4349896 | 0.370733980924541 | 0.370733980924538 | 0.101946125820045 | 0.101946125820044 | 3.01 |
| 21 | 0.370733987527335 | 0.101946127635711 | -8.576e-09 | 0.4349896 | 0.370733980924539 | 0.370733980924538 | 0.101946125820044 | 0.101946125820044 | 7.03 |
| 22 | 0.370733983796686 | 0.101946126609840 | -3.731e-09 | 0.4349897 | 0.370733980924538 | 0.370733980924538 | 0.101946125820044 | 0.101946125820044 | 19.55 |
| 23 | 0.370733982173893 | 0.101946126163597 | -1.623e-09 | 0.4349897 | 0.370733980924538 | 0.370733980924538 | 0.101946125820044 | 0.101946125820044 | 51.39 |
| 24 | 0.370733981467994 | 0.101946125969486 | -7.059e-10 | 0.4349897 | 0.370733980924538 | 0.370733980924538 | 0.101946125820044 | 0.101946125820044 | 114.6 |

### strip, share of R 3/4 (a = 3, b = 1, frozen R)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.615641025641026 | 0.160256410256410 |  |  |  | | | | 0.0 |
| 2 | 0.548238431073375 | 0.143234774454901 | -6.740e-02 |  |  | | | | 0.0 |
| 3 | 0.530730878564330 | 0.138697819298524 | -1.751e-02 | 0.2597460 |  | | | | 0.0 |
| 4 | 0.525719837326620 | 0.137391177112784 | -5.011e-03 | 0.2862217 |  | | | | 0.0 |
| 5 | 0.524247611791798 | 0.137006664206396 | -1.472e-03 | 0.2937963 | 0.523635133435378 | 0.523628063092976 | 0.136846328580482 | 0.136844762982471 | 0.0 |
| 6 | 0.523811811241280 | 0.136892791970582 | -4.358e-04 | 0.2960148 | 0.523628563902873 | 0.523627935963715 | 0.136844880154292 | 0.136844739080314 | 0.0 |
| 7 | 0.523682521899254 | 0.136859005195377 | -1.293e-04 | 0.2966709 | 0.523627986425514 | 0.523627930771804 | 0.136844751095194 | 0.136844738470769 | 0.0 |
| 8 | 0.523644140329356 | 0.136848974709522 | -3.838e-05 | 0.2968657 | 0.523627935500294 | 0.523627930575087 | 0.136844739593296 | 0.136844738467941 | 0.01 |
| 9 | 0.523632743935003 | 0.136845996391759 | -1.140e-05 | 0.2969236 | 0.523627931003397 | 0.523627930567843 | 0.136844738569117 | 0.136844738469005 | 0.0 |
| 10 | 0.523629359880041 | 0.136845112005047 | -3.384e-06 | 0.2969408 | 0.523627930606089 | 0.523627930567584 | 0.136844738478013 | 0.136844738469117 | 0.0 |
| 11 | 0.523628354998548 | 0.136844849389760 | -1.005e-06 | 0.2969460 | 0.523627930570978 | 0.523627930567575 | 0.136844738469916 | 0.136844738469126 | 0.0 |
| 12 | 0.523628056601502 | 0.136844771406789 | -2.984e-07 | 0.2969475 | 0.523627930567875 | 0.523627930567575 | 0.136844738469197 | 0.136844738469127 | 0.0 |
| 13 | 0.523627967993110 | 0.136844748249903 | -8.861e-08 | 0.2969480 | 0.523627930567601 | 0.523627930567575 | 0.136844738469133 | 0.136844738469127 | 0.01 |
| 14 | 0.523627941681018 | 0.136844741373510 | -2.631e-08 | 0.2969481 | 0.523627930567577 | 0.523627930567575 | 0.136844738469128 | 0.136844738469127 | 0.02 |
| 15 | 0.523627933867691 | 0.136844739331578 | -7.813e-09 | 0.2969481 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 0.04 |
| 16 | 0.523627931547538 | 0.136844738725230 | -2.320e-09 | 0.2969481 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 0.08 |
| 17 | 0.523627930858573 | 0.136844738545177 | -6.890e-10 | 0.2969482 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 0.18 |
| 18 | 0.523627930653986 | 0.136844738491710 | -2.046e-10 | 0.2969481 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 0.47 |
| 19 | 0.523627930593235 | 0.136844738475833 | -6.075e-11 | 0.2969478 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 1.02 |
| 20 | 0.523627930575194 | 0.136844738471118 | -1.804e-11 | 0.2969488 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 2.12 |
| 21 | 0.523627930569837 | 0.136844738469718 | -5.357e-12 | 0.2969518 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 5.96 |
| 22 | 0.523627930568247 | 0.136844738469303 | -1.591e-12 | 0.2969618 | 0.523627930567575 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 16.02 |
| 23 | 0.523627930567774 | 0.136844738469179 | -4.725e-13 |  | 0.523627930567574 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 34.8 |
| 24 | 0.523627930567634 | 0.136844738469142 | -1.404e-13 |  | 0.523627930567574 | 0.523627930567575 | 0.136844738469127 | 0.136844738469127 | 67.83 |

### strip, share of R 3/5 (a = 3, b = 2, frozen R)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.456327985739750 | 0.128787878787879 |  |  |  | | | | 0.01 |
| 2 | 0.339555341003567 | 0.099143132995414 | -1.168e-01 |  |  | | | | 0.0 |
| 3 | 0.294755001849912 | 0.086813010274151 | -4.480e-02 | 0.3836544 |  | | | | 0.0 |
| 4 | 0.273340088639053 | 0.080712040842246 | -2.141e-02 | 0.4780078 |  | | | | 0.0 |
| 5 | 0.262097638876680 | 0.077454385411562 | -1.124e-02 | 0.5249823 | 0.249672656737443 | 0.247860302988995 | 0.073722008719959 | 0.073270748002703 | 0.0 |
| 6 | 0.255920990149387 | 0.075648611155595 | -6.177e-03 | 0.5494042 | 0.248389902916357 | 0.247796782314970 | 0.073402683100121 | 0.073256025078907 | 0.0 |
| 7 | 0.252446625122738 | 0.074627920762792 | -3.474e-03 | 0.5625000 | 0.247979584028743 | 0.247786605064842 | 0.073300917461814 | 0.073253315669116 | 0.0 |
| 8 | 0.250467359085660 | 0.074044881466669 | -1.979e-03 | 0.5696771 | 0.247847135225665 | 0.247784002537357 | 0.073268155843447 | 0.073252601334609 | 0.0 |
| 9 | 0.249331912685774 | 0.073709897245081 | -1.135e-03 | 0.5736704 | 0.247804052382233 | 0.247783282377575 | 0.073257520171468 | 0.073252407733950 | 0.0 |
| 10 | 0.248677991295568 | 0.073516806325366 | -6.539e-04 | 0.5759157 | 0.247789951887492 | 0.247783091713597 | 0.073254044780004 | 0.073252357926283 | 0.0 |
| 11 | 0.248300556318073 | 0.073405301013139 | -3.774e-04 | 0.5771871 | 0.247785315222358 | 0.247783043555976 | 0.073252903610737 | 0.073252345708711 | 0.0 |
| 12 | 0.248082432678319 | 0.073340842372079 | -2.181e-04 | 0.5779105 | 0.247783785244341 | 0.247783031762370 | 0.073252527592215 | 0.073252342805190 | 0.01 |
| 13 | 0.247956286651583 | 0.073303558230418 | -1.261e-04 | 0.5783235 | 0.247783279117038 | 0.247783028919579 | 0.073252403388561 | 0.073252342127096 | 0.02 |
| 14 | 0.247883303631360 | 0.073281985051251 | -7.298e-05 | 0.5785598 | 0.247783111381331 | 0.247783028237224 | 0.073252362292008 | 0.073252341969718 | 0.03 |
| 15 | 0.247841068706449 | 0.073269500060392 | -4.223e-05 | 0.5786952 | 0.247783055718521 | 0.247783028072690 | 0.073252348677579 | 0.073252341933098 | 0.07 |
| 16 | 0.247816624276066 | 0.073262273852548 | -2.444e-05 | 0.5787729 | 0.247783037229012 | 0.247783028032575 | 0.073252344163558 | 0.073252341924495 | 0.13 |
| 17 | 0.247802475411567 | 0.073258091118468 | -1.415e-05 | 0.5788175 | 0.247783031082926 | 0.247783028022642 | 0.073252342665966 | 0.073252341922444 | 0.31 |
| 18 | 0.247794285438353 | 0.073255669945167 | -8.190e-06 | 0.5788431 | 0.247783029038790 | 0.247783028020130 | 0.073252342168895 | 0.073252341921944 | 0.91 |
| 19 | 0.247789544607870 | 0.073254268421072 | -4.741e-06 | 0.5788579 | 0.247783028358640 | 0.247783028019485 | 0.073252342003855 | 0.073252341921820 | 1.98 |
| 20 | 0.247786800300665 | 0.073253457122962 | -2.744e-06 | 0.5788663 | 0.247783028132258 | 0.247783028019318 | 0.073252341949044 | 0.073252341921790 | 4.3 |
| 21 | 0.247785211700222 | 0.073252987484836 | -1.589e-06 | 0.5788712 | 0.247783028056888 | 0.247783028019271 | 0.073252341930837 | 0.073252341921781 | 11.86 |
| 22 | 0.247784292100704 | 0.073252715623190 | -9.196e-07 | 0.5788740 | 0.247783028031789 | 0.247783028019258 | 0.073252341924788 | 0.073252341921779 | 12.94 |
| 23 | 0.247783759766956 | 0.073252558248996 | -5.323e-07 | 0.5788756 | 0.247783028023430 | 0.247783028019256 | 0.073252341922779 | 0.073252341921779 | 40.57 |
| 24 | 0.247783451611429 | 0.073252467148725 | -3.082e-07 | 0.5788766 | 0.247783028020645 | 0.247783028019253 | 0.073252341922111 | 0.073252341921778 | 97.17 |
| 25 | 0.247783273227254 | 0.073252414412853 | -1.784e-07 | 0.5788771 | 0.247783028019717 | 0.247783028019253 | 0.073252341921888 | 0.073252341921778 | 323.96 |

### strip, share of R 2/5 (a = 2, b = 3, frozen L)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.219696969696970 | 0.128787878787879 |  |  |  | | | | 0.0 |
| 2 | 0.178328389121176 | 0.099143132995414 | -4.137e-02 |  |  | | | | 0.01 |
| 3 | 0.158054026220855 | 0.086813010274151 | -2.027e-02 | 0.4900909 |  | | | | 0.0 |
| 4 | 0.147440334115711 | 0.080712040842246 | -1.061e-02 | 0.5235031 |  | | | | 0.0 |
| 5 | 0.141631560347833 | 0.077454385411562 | -5.809e-03 | 0.5472906 | 0.134609203188355 | 0.133762391166392 | 0.073722008719959 | 0.073270748002703 | 0.0 |
| 6 | 0.138372756718506 | 0.075648611155595 | -3.259e-03 | 0.5610140 | 0.134208080068395 | 0.133998923558088 | 0.073402683100121 | 0.073256025078907 | 0.0 |
| 7 | 0.136519308334598 | 0.074627920762792 | -1.853e-03 | 0.5687512 | 0.134074893712022 | 0.134008689264052 | 0.073300917461814 | 0.073253315669116 | 0.0 |
| 8 | 0.135457067474218 | 0.074044881466669 | -1.062e-03 | 0.5731160 | 0.134030949026270 | 0.134009309635251 | 0.073268155843447 | 0.073252601334609 | 0.0 |
| 9 | 0.134845652791055 | 0.073709897245081 | -6.114e-04 | 0.5755895 | 0.134016446472344 | 0.134009302829633 | 0.073257520171468 | 0.073252407733950 | 0.01 |
| 10 | 0.134492868215770 | 0.073516806325366 | -3.528e-04 | 0.5769972 | 0.134011652174918 | 0.134009284572888 | 0.073254044780004 | 0.073252357926283 | 0.0 |
| 11 | 0.134289028973007 | 0.073405301013139 | -2.038e-04 | 0.5778009 | 0.134010064629599 | 0.134009278694155 | 0.073252903610737 | 0.073252345708711 | 0.01 |
| 12 | 0.134171156759981 | 0.073340842372079 | -1.179e-04 | 0.5782607 | 0.134009538304091 | 0.134009277266238 | 0.073252527592215 | 0.073252342805190 | 0.01 |
| 13 | 0.134102964856768 | 0.073303558230418 | -6.819e-05 | 0.5785240 | 0.134009363675911 | 0.134009276967827 | 0.073252403388561 | 0.073252342127096 | 0.02 |
| 14 | 0.134063503911622 | 0.073281985051251 | -3.946e-05 | 0.5786749 | 0.134009305712308 | 0.134009276913685 | 0.073252362292008 | 0.073252341969718 | 0.03 |
| 15 | 0.134040665436528 | 0.073269500060392 | -2.284e-05 | 0.5787615 | 0.134009286469205 | 0.134009276905872 | 0.073252348677579 | 0.073252341933098 | 0.06 |
| 16 | 0.134027446273356 | 0.073262273852548 | -1.322e-05 | 0.5788111 | 0.134009280080553 | 0.134009276905399 | 0.073252344163558 | 0.073252341924495 | 0.13 |
| 17 | 0.134019794498594 | 0.073258091118468 | -7.652e-06 | 0.5788396 | 0.134009277959655 | 0.134009276905656 | 0.073252342665966 | 0.073252341922444 | 0.33 |
| 18 | 0.134015365223688 | 0.073255669945167 | -4.429e-06 | 0.5788559 | 0.134009277255631 | 0.134009276905812 | 0.073252342168895 | 0.073252341921944 | 0.85 |
| 19 | 0.134012801270368 | 0.073254268421072 | -2.564e-06 | 0.5788652 | 0.134009277021962 | 0.134009276905876 | 0.073252342003855 | 0.073252341921820 | 1.95 |
| 20 | 0.134011317073139 | 0.073253457122962 | -1.484e-06 | 0.5788706 | 0.134009276944417 | 0.134009276905901 | 0.073252341949044 | 0.073252341921790 | 4.3 |
| 21 | 0.134010457910417 | 0.073252987484836 | -8.592e-07 | 0.5788737 | 0.134009276918685 | 0.134009276905907 | 0.073252341930837 | 0.073252341921781 | 11.06 |
| 22 | 0.134009960562209 | 0.073252715623190 | -4.973e-07 | 0.5788754 | 0.134009276910148 | 0.134009276905909 | 0.073252341924788 | 0.073252341921779 | 19.37 |
| 23 | 0.134009672659040 | 0.073252558248996 | -2.879e-07 | 0.5788765 | 0.134009276907316 | 0.134009276905911 | 0.073252341922779 | 0.073252341921779 | 41.65 |
| 24 | 0.134009505998506 | 0.073252467148725 | -1.667e-07 | 0.5788770 | 0.134009276906377 | 0.134009276905910 | 0.073252341922111 | 0.073252341921778 | 96.18 |

### strip, share of R 4/5 (a = 4, b = 1, frozen R)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.678069450186027 | 0.173728813559322 |  |  |  | | | | 0.01 |
| 2 | 0.629247346575403 | 0.161433692696444 | -4.882e-02 |  |  | | | | 0.01 |
| 3 | 0.619034147964104 | 0.158822386788743 | -1.021e-02 | 0.2091921 |  | | | | 0.0 |
| 4 | 0.616754839807333 | 0.158238001257767 | -2.279e-03 | 0.2231728 |  | | | | 0.01 |
| 5 | 0.616239066875448 | 0.158105690818052 | -5.158e-04 | 0.2262849 | 0.616088221168761 | 0.616087589882269 | 0.158066967046722 | 0.158066826324926 | 0.01 |
| 6 | 0.616121992101721 | 0.158075654386575 | -1.171e-04 | 0.2269890 | 0.616087613957847 | 0.616087581021612 | 0.158066833110951 | 0.158066825682559 | 0.01 |
| 7 | 0.616095398669240 | 0.158068831473590 | -2.659e-05 | 0.2271491 | 0.616087582575431 | 0.616087580865102 | 0.158066826084289 | 0.158066825695240 | 0.0 |
| 8 | 0.616089357024197 | 0.158067281398024 | -6.042e-06 | 0.2271856 | 0.616087580951194 | 0.616087580862541 | 0.158066825716563 | 0.158066825696257 | 0.01 |
| 9 | 0.616087984399188 | 0.158066929229894 | -1.373e-06 | 0.2271939 | 0.616087580867098 | 0.616087580862506 | 0.158066825697360 | 0.158066825696302 | 0.01 |
| 10 | 0.616087672544534 | 0.158066849218751 | -3.119e-07 | 0.2271958 | 0.616087580862744 | 0.616087580862506 | 0.158066825696359 | 0.158066825696304 | 0.01 |
| 11 | 0.616087601692329 | 0.158066831040518 | -7.085e-08 | 0.2271962 | 0.616087580862519 | 0.616087580862507 | 0.158066825696307 | 0.158066825696304 | 0.01 |
| 12 | 0.616087585594966 | 0.158066826910490 | -1.610e-08 | 0.2271963 | 0.616087580862507 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.01 |
| 13 | 0.616087581937704 | 0.158066825972163 | -3.657e-09 | 0.2271964 | 0.616087580862507 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.01 |
| 14 | 0.616087581106788 | 0.158066825758978 | -8.309e-10 | 0.2271964 | 0.616087580862507 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.02 |
| 15 | 0.616087580918006 | 0.158066825710544 | -1.888e-10 | 0.2271963 | 0.616087580862507 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.05 |
| 16 | 0.616087580875116 | 0.158066825699539 | -4.289e-11 | 0.2271973 | 0.616087580862506 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.05 |
| 17 | 0.616087580865371 | 0.158066825697039 | -9.744e-12 | 0.2271927 | 0.616087580862507 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.15 |
| 18 | 0.616087580863157 | 0.158066825696471 | -2.214e-12 | 0.2272075 | 0.616087580862506 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.23 |
| 19 | 0.616087580862654 | 0.158066825696342 | -5.029e-13 |  | 0.616087580862507 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 0.53 |
| 20 | 0.616087580862540 | 0.158066825696313 | -1.144e-13 |  | 0.616087580862506 | 0.616087580862506 | 0.158066825696304 | 0.158066825696304 | 1.11 |

### strip, share of R 1/3 (a = 1, b = 2, frozen L)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.217391304347826 | 0.141304347826087 |  |  |  | | | | 0.0 |
| 2 | 0.184626710382117 | 0.116720584184816 | -3.276e-02 |  |  | | | | 0.0 |
| 3 | 0.171517563166959 | 0.108024059632473 | -1.311e-02 | 0.4001010 |  | | | | 0.0 |
| 4 | 0.166069162792899 | 0.104530183460220 | -5.448e-03 | 0.4156182 |  | | | | 0.0 |
| 5 | 0.163748758701440 | 0.103059322327903 | -2.320e-03 | 0.4258872 | 0.162027441071490 | 0.161960182206329 | 0.101989912349304 | 0.101947457513137 | 0.01 |
| 6 | 0.162749021748629 | 0.102428339990701 | -9.997e-04 | 0.4308461 | 0.161992226985157 | 0.161982800695544 | 0.101954296935709 | 0.101946284841421 | 0.0 |
| 7 | 0.162316009167942 | 0.102155505511313 | -4.330e-04 | 0.4331265 | 0.161985160691584 | 0.161983386751251 | 0.101947662154109 | 0.101946143197349 | 0.01 |
| 8 | 0.162128013333772 | 0.102037132377415 | -1.880e-04 | 0.4341579 | 0.161983768362079 | 0.161983426699455 | 0.101946415837401 | 0.101946127572493 | 0.01 |
| 9 | 0.162046306546150 | 0.101985699217008 | -8.171e-05 | 0.4346202 | 0.161983496695461 | 0.161983430839124 | 0.101946180677465 | 0.101946125987434 | 0.01 |
| 10 | 0.162010778297043 | 0.101963337279749 | -3.553e-05 | 0.4348262 | 0.161983444030408 | 0.161983431365623 | 0.101946136206528 | 0.101946125835378 | 0.01 |
| 11 | 0.161995326439200 | 0.101953612142416 | -1.545e-05 | 0.4349175 | 0.161983433868086 | 0.161983431438294 | 0.101946127787461 | 0.101946125821385 | 0.01 |
| 12 | 0.161988605531609 | 0.101949382201077 | -6.721e-06 | 0.4349579 | 0.161983431913901 | 0.161983431448650 | 0.101946126192785 | 0.101946125820152 | 0.01 |
| 13 | 0.161985682100117 | 0.101947542294743 | -2.923e-06 | 0.4349757 | 0.161983431539096 | 0.161983431450151 | 0.101946125890667 | 0.101946125820051 | 0.02 |
| 14 | 0.161984410455551 | 0.101946741968603 | -1.272e-06 | 0.4349835 | 0.161983431467354 | 0.161983431450371 | 0.101946125833425 | 0.101946125820044 | 0.04 |
| 15 | 0.161983857306724 | 0.101946393837675 | -5.531e-07 | 0.4349870 | 0.161983431453643 | 0.161983431450404 | 0.101946125822579 | 0.101946125820044 | 0.07 |
| 16 | 0.161983616693352 | 0.101946242404826 | -2.406e-07 | 0.4349885 | 0.161983431451026 | 0.161983431450409 | 0.101946125820524 | 0.101946125820044 | 0.08 |
| 17 | 0.161983512029146 | 0.101946176533197 | -1.047e-07 | 0.4349891 | 0.161983431450527 | 0.161983431450410 | 0.101946125820135 | 0.101946125820044 | 0.15 |
| 18 | 0.161983466501322 | 0.101946147879737 | -4.553e-08 | 0.4349894 | 0.161983431450432 | 0.161983431450410 | 0.101946125820061 | 0.101946125820044 | 0.42 |
| 19 | 0.161983446697193 | 0.101946135415782 | -1.980e-08 | 0.4349896 | 0.161983431450414 | 0.161983431450410 | 0.101946125820047 | 0.101946125820044 | 0.85 |
| 20 | 0.161983438082603 | 0.101946129994091 | -8.615e-09 | 0.4349896 | 0.161983431450411 | 0.161983431450410 | 0.101946125820045 | 0.101946125820044 | 1.66 |

### strip, share of R 4/7 (a = 4, b = 3, frozen R)

| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.429859072225484 | 0.124045801526718 |  |  |  | | | | 0.0 |
| 2 | 0.306254650816611 | 0.092658664372375 | -1.236e-01 |  |  | | | | 0.0 |
| 3 | 0.257013767188122 | 0.078902720300454 | -4.924e-02 | 0.3983748 |  | | | | 0.0 |
| 4 | 0.231937697140079 | 0.071583001934571 | -2.508e-02 | 0.5092530 |  | | | | 0.0 |
| 5 | 0.217657189932103 | 0.067315722634220 | -1.428e-02 | 0.5694875 | 0.198766754191210 | 0.194260711297913 | 0.061350108829566 | 0.060137455682259 | 0.0 |
| 6 | 0.209034249960201 | 0.064704001540960 | -8.623e-03 | 0.6038259 | 0.195891658691479 | 0.193957669519700 | 0.060583888433633 | 0.060069879486168 | 0.0 |
| 7 | 0.203652818920570 | 0.063060730106902 | -5.381e-03 | 0.6240831 | 0.194718769797337 | 0.193910602120460 | 0.060272416867971 | 0.060059080340732 | 0.0 |
| 8 | 0.200228447068359 | 0.062009753686872 | -3.424e-03 | 0.6363311 | 0.194236639228521 | 0.193900125173078 | 0.060144886670776 | 0.060056467456914 | 0.0 |
| 9 | 0.198023590814695 | 0.061330883563937 | -2.205e-03 | 0.6438717 | 0.194037261238335 | 0.193896673367612 | 0.060092354016303 | 0.060055557080218 | 0.0 |
| 10 | 0.196593571181263 | 0.060889675476782 | -1.430e-03 | 0.6485773 | 0.193954361703283 | 0.193895360809908 | 0.060070593979256 | 0.060055206948450 | 0.0 |
| 11 | 0.195661851362813 | 0.060601825313617 | -9.317e-04 | 0.6515434 | 0.193919723844418 | 0.193894863927368 | 0.060061535550438 | 0.060055075334443 | 0.01 |
| 12 | 0.195053040291131 | 0.060413572500749 | -6.088e-04 | 0.6534272 | 0.193905189931816 | 0.193894682809842 | 0.060057748561186 | 0.060055027997398 | 0.01 |
| 13 | 0.194654494066135 | 0.060290266294778 | -3.985e-04 | 0.6546304 | 0.193899070152149 | 0.193894619104909 | 0.060056159831682 | 0.060055011622768 | 0.01 |
| 14 | 0.194393286049876 | 0.060209420926821 | -2.612e-04 | 0.6554021 | 0.193896486008677 | 0.193894597296968 | 0.060055491474978 | 0.060055006127429 | 0.03 |
| 15 | 0.194221960100110 | 0.060156381515971 | -1.713e-04 | 0.6558985 | 0.193895392385229 | 0.193894589972496 | 0.060055209702596 | 0.060055004325214 | 0.05 |
| 16 | 0.194109532818272 | 0.060121570416307 | -1.124e-04 | 0.6562186 | 0.193894928750881 | 0.193894587543693 | 0.060055090716268 | 0.060055003744777 | 0.15 |
| 17 | 0.194035732692983 | 0.060098717076951 | -7.380e-05 | 0.6564254 | 0.193894731931363 | 0.193894586744821 | 0.060055040409555 | 0.060055003560696 | 0.24 |
| 18 | 0.193987278545783 | 0.060083711445404 | -4.845e-05 | 0.6565591 | 0.193894648292074 | 0.193894586483303 | 0.060055019121025 | 0.060055003503178 | 0.66 |
| 19 | 0.193955461337691 | 0.060073857600293 | -3.182e-05 | 0.6566457 | 0.193894612720997 | 0.193894586397957 | 0.060055010106385 | 0.060055003485523 | 1.33 |
| 20 | 0.193934566920089 | 0.060067386362007 | -2.089e-05 | 0.6567018 | 0.193894597583738 | 0.193894586370140 | 0.060055006287371 | 0.060055003480227 | 3.54 |
| 21 | 0.193920844759141 | 0.060063136365829 | -1.372e-05 | 0.6567381 | 0.193894591139100 | 0.193894586361099 | 0.060055004668954 | 0.060055003478697 | 8.05 |
| 22 | 0.193911832569299 | 0.060060345093169 | -9.012e-06 | 0.6567617 | 0.193894588394349 | 0.193894586358164 | 0.060055003982965 | 0.060055003478281 | 30.15 |
| 23 | 0.193905913570368 | 0.060058511833013 | -5.919e-06 | 0.6567770 | 0.193894587225060 | 0.193894586357228 | 0.060055003692167 | 0.060055003478186 | 53.57 |

### limits

| share of R | frozen | depths | h | error | r | error | home steps per loop | steps per loop | decay per row | h: last depth, missing tail | free top: h, r minus these |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2/3 | R | 1..24 | 0.3707339809245 | 5.6e-15 | 0.1019461258200 | 5.2e-15 | 3.636567627680 | 9.809102523084 | 0.43498967 | 0.370733981468, 5.4e-10 | -1.0e-15, -1.2e-16 |
| 3/4 | R | 1..24 | 0.5236279305676 | 3.9e-15 | 0.1368447384691 | 3.4e-15 | 3.826438169457 | 7.307551690967 | 0.29694815 | 0.523627930568, 5.9e-14 | +1.1e-16, +2.8e-17 |
| 3/5 | R | 1..25 | 0.2477830280193 | 4.7e-13 | 0.0732523419218 | 1.2e-13 | 3.382595307108 | 13.651440674318 | 0.57887781 | 0.247783273227, 2.5e-07 | -4.7e-13, -1.9e-13 |
| 2/5 | L | 1..24 | 0.1340092769059 | 4.8e-13 | 0.0732523419218 | 3.4e-13 | 1.829419693489 | 13.651440674318 | 0.57887781 | 0.134009505999, 2.3e-07 | -3.8e-13, -1.9e-13 |
| 4/5 | R | 1..20 | 0.6160875808625 | 3.0e-15 | 0.1580668256963 | 2.8e-15 | 3.897639989597 | 6.326438173190 | 0.22719637 | 0.616087580863, 3.4e-14 |  |
| 1/3 | L | 1..20 | 0.1619834314504 | 5.9e-15 | 0.1019461258200 | 5.7e-15 | 1.588912086138 | 9.809102523084 | 0.43498967 | 0.161983438083, 6.6e-09 |  |
| 4/7 | R | 1..23 | 0.1938945863572 | 8.7e-10 | 0.0600550034782 | 2.1e-10 | 3.228616686822 | 16.651401916188 | 0.65680524 | 0.193905913570, 1.1e-05 |  |

### against the simulations

| share of R | rule | quantity | count (exact) | ants | ants - count | walled redraw | in its standard errors | mirror redraw | in its standard errors |
|---|---|---|---|---|---|---|---|---|---|
| 2/3 | `RRRRLL` | h | 0.3707339809 | 0.3707379 | +3.92e-06 | 0.370738 ± 8e-06 | +0.50 | 0.370735 ± 8e-06 | +0.13 |
| 2/3 | `RRRRLL` | r | 0.1019461258 | 0.1019472 | +1.07e-06 | 0.1019479 ± 2.1e-06 | +0.84 | 0.1019461 ± 2.4e-06 | -0.01 |
| 3/4 | `RRRRRRLL` | h | 0.5236279306 | 0.5236286 | +6.69e-07 | 0.523627 ± 2.7e-05 | -0.03 | 0.523608 ± 2e-05 | -1.00 |
| 3/4 | `RRRRRRLL` | r | 0.1368447385 | 0.1368452 | +4.62e-07 |  |  |  |  |
| 3/5 | `RRRRLLRRLL` | h | 0.2477830280 | 0.2477851 | +2.07e-06 | 0.247781 ± 1e-05 | -0.20 | 0.247766 ± 1e-05 | -1.70 |
| 3/5 | `RRRRLLRRLL` | r | 0.0732523419 | 0.0732533 | +9.58e-07 | 0.0732524 ± 2.9e-06 | +0.02 | 0.0732476 ± 3e-06 | -1.58 |
| 2/5 | `RRLLRRLLLL` | h | 0.1340092769 | 0.1340062 | -3.08e-06 | 0.133986 ± 8e-06 | -2.91 | 0.134004 ± 2e-05 | -0.26 |
| 2/5 | `RRLLRRLLLL` | r | 0.0732523419 | 0.0732506 | -1.74e-06 |  |  |  |  |

### rows

| share of R | steps of a loop in rows 0, -1, -2, ... (and again in rows 1, 2, 3, ...) | factor per row, fitted as the README fits it (rows 3 to 12) | factor per row far away (1 / decay) |
|---|---|---|---|
| 2/3 | 2.8251, 1.18, 0.508808, 0.220801, 0.095976, 0.0417384, 0.0181542, 0.00789667, ... | 2.30046 | 2.298905 |
| 3/4 | 2.58189, 0.754165, 0.223409, 0.0663109, 0.019689, 0.00584649, 0.00173609, 0.000515529, ... | 3.36811 | 3.367591 |
| 3/5 | 3.03916, 1.62242, 0.917249, 0.52649, 0.303732, 0.175562, 0.10156, 0.0587715, ... | 1.73105 | 1.727480 |
| 2/5 | 3.03916, 1.62242, 0.917249, 0.52649, 0.303732, 0.175562, 0.10156, 0.0587715, ... | 1.73105 | 1.727480 |
| 4/5 | 2.44959, 0.55162, 0.125202, 0.0284413, 0.00646161, 0.00146805, 0.000333535, 7.57779e-05, ... | 4.40172 | 4.401479 |
| 1/3 | 2.8251, 1.18, 0.508808, 0.220801, 0.095976, 0.0417384, 0.0181542, 0.00789667, ... | 2.30047 | 2.298905 |
| 4/7 | 3.13339, 1.84266, 1.1662, 0.754438, 0.492101, 0.32212, 0.2112, 0.138587, ... | 1.52791 | 1.522521 |
