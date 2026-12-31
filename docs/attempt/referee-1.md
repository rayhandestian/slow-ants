> Record. A second Opus instance's referee report on the first note. Written on 1 January 2027 (31 December, UTC) by an instance of Claude working for the
> attempt described in [`../attempt.md`](../attempt.md). Unedited below this line. Paths under `/tmp` are those of the
> machine it was written on; the programs it mentions beside itself are not in this repository. It has been
> read by the instances named in `../attempt.md` and by no person.

# Referee report on /tmp/agents/proof/attempt.md

Written by an AI model. This is one more reading, not certification.

**Verdict.** I found no fatal error in the theorems. The formal conjecture in section 7 is false as written, for a provable reason,
and has a second hypothesis that is wrong on numerical evidence. Theorems D and E prove less than they state: they treat labels and
letters, not colour indices. A short argument (below) closes that. Lemma 3 omits a needed finiteness statement.

## (a) Table

| statement | verdict | reason |
|---|---|---|
| Lemma 1 | correct | immediate |
| Lemma 2 | correct | proof in docs/mirror.md re-read line by line; holds |
| Lemma 3 (redraw) | correct after repair | finiteness of the redraw's loops is not proved; needs a citation (R1) |
| Lemma 4 (pairs, line labels) | correct | for the redraws it rests on Lemma 3 |
| Lemma 5(a) | correct | Hopf argument and signs checked |
| Lemma 5(b), constant 8 | correct | bound valid, not sharp (largest value I saw: 4); wording slip on corner signs (W1) |
| Lemma 6 | correct | |
| delta, "positive exactly for strictly ballot" | correct | the min is attained within one period; the "only if" half is not written, one line (W2) |
| Theorem A.1, theta | correct | |
| Theorem A.2 | correct | |
| Theorem A.3, error log^2 S / S | correct | valid between returns too |
| Theorem A.4 | correct | |
| Theorem A.5 | correct | arithmetic redone; lower bound is empty for rho <= 3/4, so for RRRRLL and RRRRRRLL (W3) |
| Theorem A.6 | correct | |
| Scope (cycle lemma etc.) | correct | |
| Theorem B and Z | correct | sides checked: (2,0) R pairs bottom-right; (4,0) L pairs bottom-left |
| Repaired count, (*) | correct | uniqueness of the labelling is only on sides of box cells, which is all that is used (W4) |
| Lemma 7 | correct | formula, lattice condition, monotonicity, tail triviality all hold |
| Theorem C | correct | includes strands finite, passage to the limit, q_c constant |
| Lemma 8 | correct | |
| Lemma 9 | correct | |
| Theorem D, label/letter observables | correct | |
| Theorem D, "bounded local observables" (colours) | gap, repaired | state in the proof has no colour index (R2) |
| Theorem E steps 1-5 | correct | terse; every step expands to a proof |
| Theorem E step 6 and the statement for colours | gap, repaired | same omission (R2) |
| The two cited random-cluster theorems | correct use | see (d) |
| Section 5 item 2 and section 6(v), "letterwise repetition" | wrong hypothesis | must be cyclic (R4) |
| Section 6, Missing Lemma 3 equivalence | correct | but item 5 of the "Short version" misstates it (W5) |
| Section 7, formal conjecture | **wrong as written** | unbounded g (R3, proved); non-cyclic repetition (R4, numerical) |
| Section 7, "first limit exists: Theorem C" | correct after repair | true for bounded g; needs one sentence on uniform integrability (W6) |

## (b) Details

**R1. Lemma 3.** "Lemma 2's induction applies" uses that the strand through e_0 is closed. Lemma 2 gets that because all but finitely many
cells show R. In the un-walled redraw, the unread cells are redrawn when met, so the ant sees an infinite i.i.d. medium and closedness is not
automatic. Theorem E step 1 proves it only for rho > 2/3 (or < 1/3), while Lemmas 3, 4 and Theorem B are claimed for all rho.
*Repair.* An infinite forward strand has an infinite open cluster on its right (L-edges) and an infinite dual open cluster on its left (R-edges).
Outside finitely many cells the edges are independent, with densities 1-rho and rho. One of these is <= 1/2, and there is no infinite
cluster at density <= 1/2 on Z^2 (Harris 1960), hence none on the half-plane and none after finitely many changes. So every loop is a.s. finite.
The walled redraw needs nothing: its unread cells show R. ("At every return Z=0" is unaffected in any case.)

**R2. Theorems D and E: colour indices.** The proof's state is sigma (labels): which cells are marked, and the letters of marked cells. A
local observable of the ant depends on colours, i.e. also on the index within the class. That index is not refreshed until the cell is next read.
In E the start is maximally non-uniform (all indices 0), and the colour left on an unmarked cell is correlated with its previous letter.
Nothing in the text shows the indices equilibrate, nor (in D) that the colour chain is ergodic.
*Repair.* Let mu_col be the full colour measure (*), stationary because each resampling is uniform in its class. Let nu be any probability measure
invariant for two loops of the colour chain with label marginal mu^0. Start two copies, from nu and from mu_col, with the same sigma, and give
them the same random index at every read (the class read depends on sigma only). Labels, letters and paths then agree for ever, and a cell's colours agree
from its first read on. Under mu^0 each cell is read in a loop with positive probability (path + finite energy, with the labels on the path 0), so by
ergodicity of the label chain (which D does prove) it is a.s. read eventually. So the two laws agree on every finite set of cells in the limit; both are stationary, so nu = mu_col.
Uniqueness makes mu_col extreme, hence ergodic: D for colours. In E, limit points of the averaged colour laws, and the random limits Theta in step 6,
are invariant with label marginal mu^0, so they equal mu_col. The step structure within a loop then follows as in the note.

**R3. Section 7 is false as written: g must be bounded.** g is any real function of position, heading and finitely many cells, so it may be unbounded in position.
For rho != 1/2 choose cells z_r -> infinity with asymptotic visit probability p_r > 0 under the count (finite energy) and set g(z_r) >= 1/p_r, 0 elsewhere.
The liminf of cnt_N(g) is then at least a constant times the number of r's considered, for any number of them, so cnt_N(g) -> infinity and
no real l exists. *Repair:* require g bounded. The same word is missing from the remark after it.

**R4. The repetition hypothesis must be cyclic.** The Hyp of section 7 excludes only w cut into equal blocks starting at position 0. Take w = RLLRRR, i.e.
rule RRLLLLRRRRRR, or w = RRRLLR, i.e. RRRRRRLLLLRR. Both pass Hyp for k = 2, 3 and 6, and rho = 2/3. Both are cyclic shifts of the
repetition RRRRRRRRLLLL (w = RRRRLL). At 10^8 steps, over 1296 predicted equally likely colour combinations of (0,0),(1,0),(0,-1),(1,-1) at even returns, **641 never occur**
for either rule (642 for RRRRRRRRLLLL), chi2/df about 9500; the control RRRRLL has none missing, chi2/df 0.42. (I also ran RRRRRRLLLLLLRRRRRR, 23814 of 25434 missing, but its w = RRRLLLRRR is excluded by Hyp with k=3, so it is no counterexample.)
So with this Hyp the conjecture fails, on numerical evidence (about 5.1x10^6 even returns), not proof. RRRRRRLLLLRR is strictly ballot, so it is also a Theorem A ant.
*Repair:* require that no k >= 2 divides every run length of w read cyclically, i.e. the gcd of the cyclic runs of the rule u is 2. This is the form
docs/mirror.md already uses. The same change is needed in section 5 item 2 and in Missing Lemma 2. There is a further oddity in Missing Lemma 2: mu^0 and T are carried to those
of any rotated word by an even shift of all colours, so ergodicity of T^2 cannot depend on where w is cut. Confinement of the blank orbit, a mu^0-null
start, does not itself show non-ergodicity, so whether that lemma needs any repetition hypothesis is open.

**Wording and one-line points**
- W1 (Lemma 5b). Corner signs in order are +,-,-,+, not "alternately". All stretches sum to at most 2 in size, as claimed. That a run touches the boundary only at
  its ends is right: quarter circles are interior to their cells except at side midpoints, crossing the box boundary ends the run, and crossing the line ends gamma.
- W2. If s_k <= 0 for a prefix of w, the prefix of u of length 2k has sum <= 0, so delta <= 0. That is the missing "only if".
- W3. Redone: right loops other than home have length >= 8; left loops with 4 L's have length 4 and three non-home steps; 2L-8 >= (2/3)L iff L >= 6. "Home" must
  mean the four poses circling home (as in mirror.c), not the four cells. Lower bound: -1/3 at rho=2/3, 0 at 3/4, 0.6 at 0.9.
- W4. Closed frozen circles that touch no box cell have undetermined labels. Their number is constant, so no weight changes.
- W5. Short version item 5 says "equivalent to a uniqueness statement about invariant measures". Section 6 says something weaker and correct: mu^ is the only
  limit point *of the blank orbit*. Uniqueness of the invariant measure would suffice; it is not shown to be necessary.
- W6. For bounded g use E_N #{reads outside Lambda_r} <= (2/p) theta^(r+1), uniform in N, to pass both sums to the limit.

**Steps I attacked that survived**
- E step 1: E(sum eps) >= 2(2rho-1)F - rho F = (3rho-2)F, F >= A_r/2. Correct; the first-read indicator is determined before the letter is drawn.
- E step 2: with P(s,g)/P(s^g,g) = pi(s^g)/pi(s) the divergence is exactly Ent_{j+1}-Ent_j; both sides are probability laws; Ent_0 = 0 since pi(blank)=1.
- E step 4: cases checked. Same strand at c: weight ratio 2. Two strands, one closed: 1/2. Two nonclosed: 1. A forward-finite nonclosed strand has a
  corner of the line on its right, so "or be infinite" is not needed. Single-site odds of psi are exactly those of phi, up to connections through infinity, so Holley applies on both sides.
- E step 5: corners have integer abscissa and edges change it by 1, so an infinite cluster crossing column X contains a corner on it. Closing low edges and "no infinite cluster above h0" are both decreasing: FKG gives eps'.
- D: f constant along even moves, Kolmogorov, switching an unmarked cell, tail triviality: all sound.
- C, strands finite: the forward ray leaves the path for the last time at c, so changing letters on the path up to c does not touch it. Sound.
- Lemma 9: all c_i carry label 0 again at the end, so the switches can be undone and the odds cancel in E step 4.

## (c) My numerical checks (own code: ant.py, box.py, phase.c)

- Ant, 4x10^5 steps, eight rules (RRRRLL, RRRRRRLL, RRRRLLRRLL, RRRRRRLLLL, RRRRRRLLLLRR, RRLLRR, RRLLLL, RRLL): no exception, at any return, to the mirror
  structure, turning sum +-2 on the upper half, j odd, pairing of loops, Z=0, Lemma 6. Largest |sum eps| of a run outside a box: 4 (bound 8).
- Strictly ballot rules: A_r/(theta A_{r-1}) at most 0.70 (checked every 50 returns); 4(K+ - K-)/t >= delta at every return; (K+ - K-)/t - (2rho-1)/4 between 1.6e-4 and 7.2e-4; home share inside its bounds.
- Euler/cluster formula: exact for all letter choices on boxes 4x3 (two positions) and 6x2 (4096 each).
- Exact redraw on boxes 4x2 (rho=3/4) and 6x1 (rho=3/5), rational arithmetic: detailed balance of every move; states reachable in an even number of loops = sector 0 exactly
  (36 and 8 states); count weights proportional to pi; entropy-production identity to 1e-9 over 4 and 5 loops.
- Repetition test: see R4. Control RRRRRRRRLLRRLL: 10392 combinations, none missing, chi2/df 1.00.
Not tested numerically: theorems E and D in infinite volume, and the repair R2.

## (d) Literature (read through a page reader's extracts, not the PDFs)

- Beffara, Duminil-Copin, arXiv 1006.5073: p_c = sqrt q/(1+sqrt q) on the square lattice for q >= 1, and exponential decay of connections for p < p_c in infinite volume. Quoted correctly.
- Duminil-Copin, Raoufi, Tassion, Annals 189 (2019), arXiv 1705.03104, Theorem 1.2: for q >= 1, beta < beta_c, the *wired* measure on the box Lambda_n gives P(0 <-> boundary) <= exp(-c n).
  Quoted correctly, and this is the one needed. Hypotheses hold: q=4, x = p/(1-p) = 2(1-rho)/rho < 2 iff rho > 1/2. It is used only in balls away from the line, where the line weight
  enters only through the outside and is dominated by wiring, so no half-plane version is needed.
- Gale, Propp, Sutherland, Troubetzkoy, arXiv math/9501233: symmetry and recurrence for even runs, by the diagonals graph and parity. The extract showed no growth rate, localisation, density
  of returns, turning number or pairing of loops.
- Ants on the highway (2409.10124): highways only. How long can the escaping ant be confined? (2606.26677): escape-time bounds for the original ant; none of this. 
- Other searches (generalised ants, LLLR ant 2506.10482, Truchet tilings, mirror models, random-cluster loops) gave titles only; none visibly states Theorem A or Lemma 4.
- Conclusion: **I did not find Theorem A or Lemma 4; this is weak evidence of novelty**, from about nine searches. Turning-number identities for loops are standard; only their use here could be new.

## (e) Not checked

The TurmiteLean dilation theorem (not found by search). The original statements in Troubetzkoy's paper and in Bunimovich-Troubetzkoy 1992. The full text of the PDFs above.
Harris's theorem (R1), the cycle lemma and Holley's criterion were used from memory. The note's own programs were read in part and not rerun; the numbers of section 9 were not reproduced. The heuristics in section 6 were not assessed.
