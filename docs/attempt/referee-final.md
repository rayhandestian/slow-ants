> Record. A seventh instance's referee report on `../attempt.md` and the additions of 1 January 2027 to
> `../mirror.md`, `../prior-work.md` and the README, as they stood at commit `7dd1548`. Written on 1 January 2027
> (31 December, UTC) by an instance of Claude. Unedited below this line. Its sixteen findings have since been
> applied, so its line numbers and quotations are of the text before the corrections. Read by no person.

# Referee report on docs/attempt.md and the additions of 1 January 2027 (commit 7dd1548)

By an instance of Claude. One more reading, not certification. Line numbers are of the files at 7dd1548.
TurmiteLean ("TL") means commit 9626323. No Lean was built or compiled.

**Verdict.** I found no fatal error in the proofs of Propositions 1 and 11, Lemmas 3, 4, 8, 9 and Theorems 5, 10, 12. One displayed
inequality (Corollary 7) is false under the note's own definition of "read". The restated guess is false for some rules it covers.
The claim to know no earlier source for Proposition 1 is wrong in its key step. Every table cell and count agrees with the data files.

## Findings, most serious first

**1. The guess as now stated is false for rules it covers.** attempt.md 51-53 and 636-642: "For the rules of the theorems it now reads: the
count is the only limit of the ant's own time averages." `RRRRRRRRLLLL` (R R R R L L) is in pairs, has rho = 2/3 and satisfies Theorem 5. It
is `RRRRLL` with each letter doubled, so it makes each loop twice over, and its colours do not follow the count: mirror.md ("Known not to hold")
says so, and TL's corner-counts paper proves 296 local records ever occur where the count allows 524. The exclusion was lost in rewriting.
Referee 1 (R4) adds, numerically, that the exclusion must be cyclic: `RRRRRRLLLLRR` is also a Theorem 5 rule. attempt.md 700-702 mentions
the hypothesis only to say it is "not used here".
*Correction:* add "for rules whose run lengths, read cyclically, have greatest common divisor 2", in both places; for the others the guess is about positions only.

**2. Proposition 1: the key step has an earlier source, in Lean, in the repository cited.** attempt.md 368-371: "For Proposition 1 ... I know of no
earlier source." TL's `TurmiteLean/Parity/AxisZero.lean` (report docs/axis_zero_report.md, dated 22 October 2026) proves for `LLRR`, at every
return from the blank board: every strand that meets the mirror line, except the one through e_0, has label 0 (`axis_zero`, `blank_axis_zero`), and
the strand through e_0 has label (number of returns) mod 2 (`origin_label`). That is the second sentence of Proposition 1; the pairing of loops then
follows in one line. `axis_exclusion` also has "no other even side is ever crossed". I did not find the pairing itself, the pattern Z, or the
consequence for the count stated there, nor any of it for other rules in pairs.
*Correction:* cite these; claim as possibly new only the general rule, the pairing as a statement, and Z.

**3. Corollary 7 is false as literally written.** Lines 84 and 217-221. A "read" is defined as a step that begins in the upper half, and V is "the number of
cells read", but the inequality |4(K+ - K-) - (2 rho - 1)S| <= D V needs V over the whole plane, since S counts all steps. With V in the upper half
it fails for `RRRRLL` after 12 steps (3 loops): left side 8, right side 16/3. With V over both halves it held at every return I tried.
*Correction:* "V the number of cells visited in the whole plane (twice the cells read)". The same ambiguity touches "cells read" in Corollary 6,
Theorem 10 and the table: the 1,534 counts both halves. Only constants change there.

**4. mirror.md states for all all-even ants what is proved for rules in pairs only.** attempt.md excludes rules such as `RLLR` (lines 73-74), but
 (a) mirror.md 211-218 says Z "is even for the ant every time" and defines the repaired set by "0 on every side of the mirror line". For the other alignment both
 are wrong: from the blank board `RLLR` has Z odd at 2,257 of 4,452 returns, `RLLLLR` at 11,936 of 30,545, `RRRLLR` at 10,854 of 30,590 (my runs, 3 x 10^5 steps);
 (b) mirror.md 46-55 says "such an ant" (all runs even) is proved to stay within log S and to have the exact share. That is not proved for `RLLR`-type rules;
 (c) README 116-121 and 716 state loops in pairs without the restriction. In my runs the pairing did hold for five such rules, but nothing here proves it.
*Correction:* add "for rules whose letters come in pairs from the first letter on" to each.

**5. A run is reported as done that is not done.** mirror.md 891: "Six ants were run to 10^11 steps on 1 January; see attempt.md." Section 8 of attempt.md is a placeholder, there is no
data/ratio_long.json, and the runs were still going while I wrote this. README 934 lists `ratio_long.py` ("an hour and a half"; the script says about 3 hours).
*Correction:* remove the sentence until there is a result, or write "are being run".

**6. "Every other rule begun at another colour" is wrong.** attempt.md 356-357 says TL's family leaves out "`RRLLRR` and every other rule begun at another colour". The family is the full matches of
`(R{3,}LL)+R*`. `RRRRLLRR` is `RRRRRRLL` begun at another colour, and it is in the family; so is any such rule whose first run still has at least four R's.
*Correction:* "`RRLLRR` and every rule with an R-run of length 2 before an L". The other memberships are right: `RRRRLL` and `RRRRRRLL` are in;
`RRLLRR`, `RRRRLLRRLL`, `RRRRRRLLRRLL`, `RRRRRRLLLL`, `RRLLLL`, `RRLLRRLLLL` are out.
Line 350 also understates the family: it has every rule in pairs with R-runs of at least 4 and L-runs of exactly 2, not only R...RLL.

**7. What TL proves about home is misdescribed, and undersold.** attempt.md 346-347 and prior-work.md: "at least one step in fifty is on the home square".
 (a) The Lean statement (`Code.blank_home`) is T <= 50(H + 3), so there is an additive constant. (b) H counts ticks on the home *face*, the four poses circling home. That is this repository's own "time at home".
 So TL has a proved positive lower bound (1/50) on the home share of `RRRRLL`. attempt.md has none: Theorem 12's lower bound is negative there. The note should say so.
 (c) Line 359: "the exact rate of Corollary 7, which their notes say they do not have". Their logarithmic README says only that its estimate "gives no origin return frequency or sharp logarithmic coefficient". It does not mention right minus left.
 Write "which I did not find in their notes".
 (d) "What Theorem 5 has and more" (line 344) is too generous in one respect: Theorem 5 has no additive constant and, for `RRRRLL`, a smaller ratio (0.96 against 0.98).
 (e) Their finite-seed proof also builds on Miller's rrrll-finite-starts, by their credits; attempt.md credits that project only for the lower bound.

**8. The share of boards reached is wrong for the six-wide boxes used in section 5.** Lines 27-28: "half of them on a board four cells wide, a quarter on one six wide". On columns -2 to 3, the six-wide box of both tables in section 5, it is
a half: 8,450 of 16,900, and 49,076 of 98,152. A quarter holds on columns -1 to 4 (4,394 of 17,576). Lines 151-153 call that box "a strip of six columns" without
saying which, so section 1 (17,576) and section 5 (16,900) seem to contradict each other.
*Correction:* give the columns in both places; "a half on columns -1 to 2, a quarter on -1 to 4, an eighth on -3 to 4".

**9. "Falls like 1/a^2" and "1/a^4" are not what the table shows.** Lines 548-552. Between a = 9 and 10 the local exponents are 1.27 (two wide) and 3.66 (four wide), and both are still rising. The text says the product with a^2 "is still creeping up", but from a = 8 to 10 it grows 19%;
the a^4 product grows 9%, unmentioned. I ran the two-wide box further: at a = 20, 40, 80, 160 the product is -0.177, -0.210, -0.229, -0.239, exponent 1.94 at the end. So 1/a^2 looks right, but
not from the table given. The four-wide claim remains an extrapolation.

**10. "The difference shrinks fast as the box grows" leans on an untypical number.** Lines 60-61 and 526-528, README 733-735. The 2.4 x 10^-7 for `RRRRLL` in the 6 by 2 box is probably near a sign change or other coincidence: in the same box a = 3 gives 7.0 x 10^-6, 29 times larger, and a = 1 gives 7.4 x 10^-4.
For `RRRRLL` the home difference is exactly 0 in the 2 by 2 box and grows to 7.0 x 10^-4 at 4 by 2; for `RRLL` it rises from 0.0101 (2 by 2) to 0.0110 (2 by 3).
*Correction:* quote a = 3 beside it (2.6 x 10^-4, then 7.0 x 10^-6 and 6.7 x 10^-6), and say the decrease is not monotone.

**11. "I have tested every statement of sections 1 to 3 that a computer can test" (16-17) is too strong.** No test in the repository checks the bound of 8 on an excursion's turns or the count of excursions (Lemma 4); only the instances' own programs, not in the repository, did. The ring-by-ring
decay under the count (third bullet of section 3) is not tested either; `test_closed.py` checks the mean length only, though lines 376-377 say it "checks each of them exactly".
*Correction:* name what was tested, or add the two tests.

**12. The count for rho < 1/2, and "provably agree".** Section 3 defines the box with everything outside turning *right* and then says that for rho != 1/2 the counts in growing boxes converge (402-407). Note 1 proves this for rho > 1/2 and, for rho < 1/2, with the outside frozen at *L*. With a right-turning outside and rho < 1/2 no record
supports the limit. Also, in a box the rate is not (2 rho - 1)/4, because of the "steps outside" term; the agreement of ant and count (lines 44-46, 397; "provably the count's" in README, "exactly the count's" in mirror.md) needs the whole-plane count of Theorem C, which the author says he did not check line by line. Say so where the claim is made.
The bullet at 47-50 also omits "for rho != 1/2".

**13. The setting never says the first letter is R.** Lemma 8 ("colour 0 ... turns right", "the four steps round home") and Theorem 10 ("every rule in pairs") need it or a remark; `LLRRRR` is in pairs. Referee 2 (R2) shows the statements survive for a first letter L, with "left-hand corner" in Lemma 8 and a first loop that reads (0,0) and (-1,0), distances 0 and 1.
*Correction:* state w_0 = R in section 0, or add that sentence. (Lean's `InPairs` does require R first.)

**14. "The statements are also written out for a proof assistant" (README 883-884) overstates.** lean/Statements.lean states Proposition 1, the distance part of Theorem 10, and the rate. It does not state Theorem 5, Corollary 6, the bounds on cells and loop length, the shares of colours, Proposition 11 or Theorem 12, nor the count. Section 9 of attempt.md is accurate; README, and the Lean docstring
"The theorems of docs/attempt.md, as one statement", are not. Write "some of the statements".

**15. "This is new" (line 636), of limits along subsequences.** For TL's family their tail bound, B(c+r, T) <= (49/50)^r T + K, already gives this compactness. It is new to this repository, and possibly for the other rules.

**16. Smaller points.**
- Line 233: "at least delta/4 from the first step on" is proved at returns only (there are no returns before step 4). Write "at every return".
- Corollary 6 says "after S steps" but its proof is for returns; add that the loop in progress reaches at most one farther (Lemma 8), as Theorem 10 does.
- Lines 134-137: Z refutes the old count only if the count's share of returns is positive, that is for rho != 1/2. Note 1 says this; attempt.md and mirror.md 212 drop it.
- Lines 420-428: "Two things about it are now proved by others" is followed by three.
- Lines 604-606: "four particular cells ... in one of three arrangements". In note 3 these are three different sets of four cells (g,b,p,s; g,b,p,h; h,p,b,t).
- Lines 607-609: say that 1/2 and 3/4 bound the limit points; that a coefficient exists is not proved (referee 3, D5).
- Lines 614-617: the referee "reproduced the first three". For a = 5 and 10 it ran 10^8 steps, not 3 x 10^8 (0.4184, 0.4554); only a = 20 is like for like.
- Lines 619-622: "the proof of the guess now stops at a named place". What stops there is the proof of the *second order*; settling it would not prove the guess.
- Line 406: "ordered in the sense that lets boxes be compared" should be "monotone (FKG)"; "ordered" means something else for a Potts model.
- README 726-728 says a family containing `RRRRLL` was covered by "Josh Miller's and TurmiteLean's proofs". Miller's is `RRRLL` only; the family is TurmiteLean's.

## Proofs, one by one

| statement | verdict |
|---|---|
| Proposition 1 | correct |
| "The two loops need not be the same path ..." | correct |
| Corollary 2, with the sides of (2,0), (3,0), (4,0) | correct: R joins bottom and right in (2,0); L joins bottom and left in (4,0); both sides of (3,0) are entries |
| What Z does to the count; the repair | correct for rho != 1/2 (16) and rules in pairs |
| Lemma 3 | correct |
| Lemma 4 | correct (4 + 2 + 2 = 8) |
| delta, its values, s_k >= delta k; Theorem 5 | correct |
| Corollary 6 | correct at returns; one line missing between them (16) |
| Corollary 7 | correct after repair: V over the whole plane (3) |
| Lemma 8 | correct for first letter R (13) |
| Lemma 9 | correct |
| Theorem 10 | correct: l >= 1 since t >= 4; the telescoping and k + b_k <= (1 + 8D/d)(L + 1) hold; `RRLLRR` at 10^9 gives l = 972, L = 1944, bound 64,185, so "about 64,000" is right |
| "within sqrt(S)" for rho = 1/2 | correct |
| Section 3, bullets 1 and 2 | correct |
| Section 3, bullet 3, including 4/(2 rho - 1) | correct for rho > 1/2, as stated |
| Proposition 11 | correct |
| Theorem 12 | correct, constants 4.5, 10.5, 15 included; V there is upper-half cells ("8 for each cell") and the bound holds |
| Lean: `comesDown`, `net`, `far`, `NetLoopsFollowTheLetters`, `HomeShareConverges` | faithful, read only; the rate is correctly multiplied through by the rule's length |

## Checked and found right

- The turning table, cell by cell, against data/turning.json: all ten rows; zero violations at every checkpoint; theta; 55,000,026,260 steps in all (5.5 x 10^10); mean loop 9.81; 1,534, 22 and 388,246; the corollary's distance is 547 ("several hundred").
- The strip table, the box table and the table for a pairs of R's, cell by cell, against data/closed.json; 8,788 of 17,576, and 0 of 4,394; `RRLLRR` repeats the rows of `RRRRLL`; count shares equal over reachable and all boards.
- The two-wheel account of the strip (26 loops, 24 that reach the right, 338) and the five and thirteen cycles.
- The numbers in the new paragraphs of README.md and mirror.md, apart from findings 4, 5 and 10.
- My own ant: loops cross once, turn +-4 and pair, and Z = 0, for `RRRRLL`, `RRRRRRRRLLLL`, `LLRRRR`.
- TL: the 167 rules, "any finitely painted board", (49/50)^r, both logarithmic bounds; the contents and credits given for the three notes of 31 December; 170k - 54 - 2[k even] - 12[3 | k], which is 284 at k = 2; that the law of the walk, closure and the infinite odd means are reported as checked in Lean (the first is listed in the README of the second study).
- I found no exact rate of right minus left loops, no turning-number bound on distance, and no ring-by-ring decay for `RRLLRR`-like rules in TL. There is a winding argument for a single loop (corner-counts, "signed crossing count") and a net-turn count recorded as a dead end (docs/m6_frontier_history_report.md, A.9). Both are used for other things; a mention would be fair.
- The summary of notes 1 to 3 and the referees in sections 4 and 10 agrees with the records, apart from the points above.

## Not checked

- Note 1's Lemma 7 and Theorems C, D, E and note 3's second order (Table 1, Theorems 3 to 5), beyond comparing attempt.md with the records.
- Compiling lean/Statements.lean, running the test suite, or any TL Lean.
- Josh Miller's repositories, and the outside papers cited (Holroyd and Propp; Gale and others; the random-cluster papers).
- "No formula is known" for the boundary Potts quantity; the unrecorded search for periods up to 3,000.
- The 10^10-step runs and the large closed-box orbits were not rerun, only recomputed from the stored counts. TL was searched by keyword, not read whole.

Scripts: chk.py (tables), sim.py (other alignments), ex.py (Corollary 7), big.py (two-wide box), all in /tmp/agents/referee_final/.
