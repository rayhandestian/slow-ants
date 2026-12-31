> Record. A sixth instance's referee report on the third note. Written on 1 January 2027 (31 December, UTC) by an instance of Claude working for the
> attempt described in [`../attempt.md`](../attempt.md). Unedited below this line. Paths under `/tmp` are those of the
> machine it was written on; the programs it mentions beside itself are not in this repository. It has been
> read by the instances named in `../attempt.md` and by no person.

# Referee report on /tmp/agents/dilute/dilute.md

Written by an AI model. One independent reading plus own programs; not certification.

**Verdict.** Theorems 1, 2, 4, 5 and Table 1 are correct with the stated constants. Theorem 3 is correct in substance, but its V-term for the
ant ("8V/T") is not proved as written; 9V/T + 3/T is, and nothing downstream changes. The Corollary's wording presupposes that an eps^2 coefficient of the ant exists; it needs
rephrasing. The remaining open point (Q for the ant) is declared honestly.

## (a) Table

| statement | verdict | reason |
|---|---|---|
| Lemma 0, ant | correct | eps n - lam is eps s for s<=2a, and 1-eps for s=2a+1 |
| Lemma 0, count | correct | the average of mu^0, mu^1 is T-invariant and n_z<=2, so q_c is constant |
| Thm 1 (i), at most 3 R's after an L | correct | see D1 (cell that "has gone round to R") |
| Thm 1 (ii), (iii) | correct | r is 1-Lipschitz on 2x2 blocks; before the first L the arc is in Lambda_0 |
| Theorem 1, ratio 3/a and B_r <= eps A_r | correct | A_r <= eps A_r + 3 eps A_{r-1}; holds without error term |
| Thm 1 with C=4, a>=3; radius bound; B_0, A_1, B_1 | correct | arithmetic redone |
| h = 1+2f+[j=1], range of d | correct | side directions checked; also in all 256 cases |
| Lemma 1 | correct | T = 4K - 8K^- + 2epsT - 4e and H = 4K - sum(4-h); 0<=e<2V |
| Lemma 2 | correct | both detours traced by hand |
| Theorem 2, constants 4.5 and 10.5 | correct | -3B_0 <= sum d <= 7B_0, B_0 <= 1.5 eta T, 4e>=0 |
| Thm 2, from returns to all times | correct | strict ballot holds for a>=2; A.2 bounds one loop by O(log^2 S) |
| Table 1, (T1)-(T7) and P, C, Q | correct | own enumeration, 256/256 |
| Theorem 3, main term and constants 13, 3.5, 21, 58.5, 80 | correct | every inequality redone |
| Theorem 3, the term 8V/T for the ant | **gap (minor), repaired** | the O(V) errors are waved off, not bounded; D2 |
| Theorem 4 | correct | Lemma 7 used for the right law; D3 |
| Theorem 5, bound on P | correct | "at most two per value of Z" holds; D4 |
| Theorem 5, bound on C | correct | W >= (a-2)/2 holds; D4 |
| Theorem 5, conclusions (270, 87, 356) | correct | 80+189=269; 80+7=87; 270+86 |
| Corollary, "iff" and "coefficient in [1/2, 3/4]" | **correct after repair** | existence of the coefficient is not proved; D5 |
| "270 below eps^2/2 only for a above about 540" | correct | true from a = 541 |
| Phase locks | numerical, reproduced | labelled as numerical in the note; two loose phrases, D6 |
| Conjecture Q/T = O(eps^3); last heuristics | not proved | the note says so |

## (b) Details

**D1. Can the L-cell c have turned to R before the arc comes back to it?** No. The arc returns to c inside the same loop only as the second read of c by
gamma. By Lemma 2 of attempt.md c was then unmarked (even colour) when the loop began, and u[2i]=u[2i+1], so the second read shows L again. If the L was already
the second read of c, both entry sides are used, and gamma cannot come back at all; it must meet another L or leave U first.

**D2. Theorem 3, V-term.** The statement has |E| <= 80/(a^2(a+1)) + 8V/T with no other term. 8V/T already is the bound for 4e/T from
Lemma 1. The proof then drops further errors, "O(V) ... omitted ... not in the constant". They do not enter the *80*, but they do not vanish, so
the inequality as printed is not proved. (I did not find a counterexample.) *Repair.* K <= (1-2eps)T/4 + 2B_0 + e, so
lam_t gains eps^2 e/2; and lam >= eps n - 2 is used for h and s, so lam_s loses at most 2+eps. Hence
 E <= 80 eta/a + (4e + (5/2)eps^2 e + 2 + eps)/T <= 80 eta/a + (8.56V + 2.34)/T,
 E >= -80 eta/a - 12/T  (5(2+eps) from g and t; the term -eps^2 e/2 is covered by 4e).
As V >= 2 at every return, **|E| <= 80/(a^2(a+1)) + (9V+3)/T** is proved for a >= 2. Only limits in T are used later, so Theorem 5 is untouched. For the count e=0 and lam=eps n, so the statement stands as printed.
Checked in the main part: the 13 (d in [-3,7], 5lam_t in [0,10], lam_s in [0,2] give [-13,9]; at most B_1 unclean loops); n_g, n_h in
[1/4 - eps/2 - 1.5eta, 1/4 + 3eta]T; |n_t - lam_g/2| <= 2 per loop with an L outside Lambda_0, unclean loops included; 0.5eta + 3eta = 3.5eta; 6 x 3.5 = 21; 13 x 4.5 = 58.5; 79.5 <= 80.

**D3. Theorem 4.** Under mu^0 and mu^1 the letters have the same law phi, so phi is the law of the letters at the start of a loop, which is the measure needed. The bound P(open | rest) <= x/(1+x) =
2eps/(1+eps) is uniform in the rest, so four given cells give at most (2eps)^4; it passes to the infinite-volume limit because it concerns finitely many cells. Letters on gamma do not
change before use, so "read at L" means "at L when the loop starts", and Table 1 names four such cells for each of P, C, Q. T = E|loop| >= 4.
16 eps^4 <= 6 eta/a holds for all a>=2 (left/right is 0.40 at a=2 and falls).

**D4. Theorem 5 (not on your priority list by name; checked line by line).** psi and (*) rederived. *P:* Z is monotone, so all loops of the span have n_p=n_s and T6 applies;
b goes from L to L with two L-reads, hence n_b = N whatever the two colours; |change of psi(c_g)| <= a because g is at L at both ends; w<=3 against w>=4.
*C:* the note's step (2a+1)|u| <= 2(a+1)W + 2a is valid (|G| <= lam_b loop by loop); W<(a-2)/2 gives |u|<2a, hence |u|<=2; |2G-u| <= 2W+2 < a forces w = -e-u <= 4; six L-reads from L to L give
n_b, n_p >= 3N, so n_t, n_s >= 2N and w >= 8. Sums: 27+4.5+27+36 = 94.5; a>=4 is needed in 1/(a-2) <= 2/a.

**D5. Corollary.** "The ant's coefficient lies in [1/2, 3/4]" reads as if the ant has a coefficient. Neither the limit in T at fixed a nor a coefficient as a -> infinity is proved to exist.
What is proved: (share - 1 + 2eps)/eps^2, for liminf and limsup in T, has all its limit points as a -> infinity in [1/2, 3/4]. The "iff" should read: both liminf and limsup agree with
the count up to o(eps^2) if and only if limsup_T Q/T = o(eps^2). That follows from Theorems 3, 4, 5.

**D6. Phase-lock paragraph.** (1) Seed 19: 20 Q-loops confirmed, spacing 1642 confirmed; "in pairs" is true except for the first and the last, which are single. (2) "stretches end after
about a periods" is right only as an order in a: at a=20 I find 11714 unclean loops in 6.8x10^7, one per about 5800 loops, i.e. about 3.5 periods of 1642 loops, not 20. The observed
locks (8 and 10 periods) are thus longer than the mean stretch. (3) Within a lock Q/T is about 1/(8a^2), which already saturates the bound Q <= lam_t; so 3/4 cannot be lowered by an argument that looks at short time windows only.

## (c) Numerical checks (own programs table.py, box.c, sim.c)

* Table 1: 256 cases, no failure of T1-T7 (nor of the turning number and range of d). P 8 cases (leaves by column 3), C 4 (column 1), Q 8 (column -1, g at R); the four named cells read at L once each. G=+1 in 16 cases, -1 in 4.
* Ant from blank; every return tested. No violation of A_r <= (3/a)A_{r-1}, the 3-R rule, (iii), Lemma 2, T = 4K-8K^-+2#L, T1-T4, constancy of letters in a loop, mirror symmetry of the read count.

| a | steps | (share-1+2eps)/eps^2 | Theorem 2 allows | 1/2+2(Q-P-C)/(eps^2T) | P, C, Q | max A_r/(eps A_{r-1}), r=0..4 (proved 3(1+1/a)) |
|---|---|---|---|---|---|---|
| 2 | 3x10^6 | 0.338 | -6.75..15.75 | 0.4995 | 456, 545, 916 | 1.66 1.39 1.40 1.36 1.33 |
| 3 | 3x10^7 | 0.378 | -6.00..14.00 | 0.4979 | 2220, 3154, 3361 | 1.60 1.26 1.28 1.23 1.21 |
| 4 | 10^8 | 0.4022 | -5.62..13.12 | 0.4978 | 3702, 5516, 4846 | 1.57 1.20 1.22 1.17 1.16 |
| 5 | 10^8 | 0.4184 | -5.40..12.60 | 0.4981 | 1919, 3062, 2360 | 1.56 1.16 1.19 1.13 1.12 |
| 10 | 10^8 | 0.4554 | -4.95..11.55 | 0.4992 | 175, 362, 202 | 1.53 1.08 1.13 1.06 1.02 |
| 20 | 3x10^8 | 0.4766 | -4.72..11.03 | 0.4996 | 40, 97, 16 | 1.51 1.04 1.10 0.97 0.75 |

  The gap to 1/2 is about -eps/2, i.e. -eps^3/2 in the share, as the note says; it is far inside the proved error (80/a in this unit). So these runs are consistent with Theorem 3 but do not test its constant.
* a=20 from blank: the 16 Q-loops are eight pairs from loop 58150183, spacing 1642: reproduced exactly.
* Theorem 5's two claims, stressed with Lambda_1 frozen outside (one endless stretch), a=4,5,6,8,10,14,20, 40 random starts each, 1.5x10^6 steps: never three P/C loops at one value of Z; W over six C-loops never below 424 (claim: (a-2)/2). At a=14 and 20 no run had seven C-loops, so W was untested there.
  With these random starts A_r <= (3/a)A_{r-1} does fail at some returns. This is outside the theorem: Lemma 0's lam <= eps n needs the blank start.
* Exact count in Lambda_1, Lambda_2 (via strands, weight 2^closed strands, not the cluster formula): 0.830 ... 0.515 and 0.4976 ... 0.4970, all entries of the note reproduced.

## (d) Not checked

* attempt.md and mirror.md were taken as given; only the way they are used was checked.
* The note's runs for a=40 and 80 (I read its output file big.out, consistent with the table, but did not rerun), and "one of 40 random starts".
* The effect O(eps) of the frozen outside on the count column, and the closing heuristics on rarity of locks: no proof is offered and I tried none.
* The simulations do not test the (*) identity or T5-T7 separately on the ant; they are covered by the enumeration and by hand.
