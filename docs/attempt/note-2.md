> Record. The second note: a third Opus instance carries Theorem A to every rule in pairs with unequal letters (Theorem A'). Written on 1 January 2027 (31 December, UTC) by an instance of Claude working for the
> attempt described in [`../attempt.md`](../attempt.md). Unedited below this line. Paths under `/tmp` are those of the
> machine it was written on; the programs it mentions beside itself are not in this repository. It has been
> read by the instances named in `../attempt.md` and by no person.

# Localisation of the paired ant for every rho != 1/2, without the ballot condition

Status words: **Theorem / Lemma / Corollary** = complete proof here, using only Lemmas 1, 2, 5, 6 and (where said) the proof of
Theorem A of /tmp/agents/proof/attempt.md. **Numerical**, **Open** = not proved. Written by an AI model; not refereed. No claim of
novelty: no literature search was made.

**Result.** G1 and G2 are both proved, by one argument that does not look at the sign of 2rho-1. For every paired rule
with rho != 1/2 the ant from the blank grid has visited radius O(log S) and O(log^2 S) cells after S steps, and
(K+ - K-)/S -> (2rho-1)/4. The boxes are the same as before, round home, also when rho < 1/2. No corrector is needed.
For rho = 1/2 there are only weak bounds (section 4).

**What was missing before.** Two facts.
(i) Lemma 5b bounds |sum eps| from *both* sides. So the sum of eps over an *annulus* of boxes is controlled by its two boundary rings
alone. The bad (young) cells of an annulus number at most its area, whatever the ant does further out.
(ii) The visited radius grows by at most 1 per loop (Lemma 7'), so a box that is rarely left bounds everything outside it.

## 1. Notation

u, n=2m, w, w_0=R, rho in (0,1), eps, U, r(x,y)=max(x-1,-x,-y), Lambda_k={z in U: r(z)<=k}, gamma, runs: as in attempt.md. Put

- p = 2rho-1, delta = |p|, s(j) = sum_{i<j} eps(u_{i mod n}), and D = max_j |s(j) - pj|.
- t is the time of a return. n_z = reads of z up to t. For k>=0:
  - B_k = number of reads so far at cells of U with r(z)=k ("ring k"); A_k = sum_{i>k} B_i, A_{-1} = t/2;
  - J_k = number of runs outside Lambda_k in all loops so far (maximal stretches of consecutive reads of gamma outside Lambda_k);
  - E_k = sum of eps over all reads in U at r(z)>k.
- R_t = largest r(z) of a visited cell of U; V_t = number of visited cells in the whole plane.
- |Lambda_k| = 2(k+1)^2, and ring k has 4k+2 cells.

**Lemma 0.** 0 < D <= 4m rho(1-rho) <= n/2, and the bound 4m rho(1-rho) is the same for all rotations of w.
*Proof.* j -> s(j)-pj has period n and vanishes at 0. In one period it makes 2m rho steps of +(1-p)=2(1-rho) and 2m(1-rho) steps of
-(1+p)=-2rho, so it stays within +-4m rho(1-rho). At j=1 it equals 2(1-rho)>0. []

**Facts taken from attempt.md** (no ballot condition is used in any of them). At every return:
- (F1) E_k = sum over cells z of U with r(z)>k of s(n_z) (Lemma 1).
- (F2) |E_k| <= 8 J_k (Lemma 5b, summed over runs).
- (F3) J_k <= B_k (Lemma 6).
- (F4) The sum of eps over the reads in U is 2(K+ - K-) (Lemma 5a).

## 2. Two lemmas

**Lemma 7' (the radius grows slowly).** Let k>=0. A loop with no run outside Lambda_k visits no cell with r>k. A loop with such a run
raises max(k, visited radius) by at most 1. Hence at every return **R_t <= k + J_k <= k + B_k**, for every k>=0.
*Proof.* The first sentence is the definition. For the second, let gamma be the next loop, in U, and let z_1,...,z_q be a stretch of
consecutive reads of gamma at cells unvisited before this loop, maximal to the left. By Lemma 2(iii) no letter changes before it is used,
so all these reads find the blank letter R. Let v be the right-hand end (seen by the ant) of the side by which it enters z_1. Turning
right in a cell keeps the right-hand end: the exit side has the same right-hand end v. By induction v is a corner of all of
z_1,...,z_q, and also of the cell z_0 read just before z_1, if there is one, since the entry side of z_1 is a side of z_0. Two cells with a
common corner differ by at most 1 in each coordinate, so their r differ by at most 1. If z_0 exists it was visited before this loop, so
r(z_i) <= (old radius)+1. If not, then z_1=(0,0), which was unvisited only before the first loop; that loop is the circle round home and
visits only cells with r=0. Finally, the loops with a run outside Lambda_k number at most J_k, and F3. []

**Lemma 8' (annulus inequality).** At every return, for all 0<=a<b,

    delta * sum_{i=a+1}^{b} B_i  <=  8 (B_a + B_b) + D * sum_{i=a+1}^{b} (4i+2).        (*)

*Proof.* Let sigma be the sign of p. By F1, sigma(E_a - E_b) is the sum of sigma s(n_z) over the cells with a<r(z)<=b. Each term is
>= delta n_z - D. The cells number sum (4i+2). So sigma(E_a - E_b) >= delta sum B_i - D sum(4i+2). By F2 and F3 it is <= 8(J_a+J_b) <= 8(B_a+B_b). []

## 3. The theorem

**Theorem A'.** Let u be any paired rule with w_0=R and rho != 1/2. Put theta = 8/(8+delta), vartheta = 16/(16+delta). For the ant from the blank grid:

1. (radius) At every return at time t, with L = 2*ceil( log(t/2) / log(1/vartheta) ) <= 2(16+delta)/delta * log(t/2) + 2,

       R_t <= (1 + 8D/delta)(L+1),      V_t <= 4(R_t+1)^2.

   So R_t = O(log t), V_t = O(log^2 t), and every loop up to then has length <= 8(R_t+1)^2 = O(log^2 t). The same orders hold at every time S.
2. (decay) At every return, for every k>=0, the number of steps so far at distance r>k (both halves) is at most
   theta^{k+1} t + (D/delta) V_t, that is theta^{k+1} t + O(log^2 t).
3. (steps whose letter is R)/S = rho + O(log^2 S/S); for each colour c, (steps reading c)/S = 1/n + O(log^2 S/S).
4. At every return |4(K+ - K-) - (2rho-1)t| <= D V_t. Hence (K+ - K-)/S = (2rho-1)/4 + O(log^2 S/S).
   The lower density of returns is at least |2rho-1|/4; for rho<1/2 the excess is of loops that come down on the *left*.
5. 1 - 4(1-rho) <= liminf(home share) <= limsup(home share) <= 1 - (2/3)(1-rho). (The lower bound says nothing if rho <= 3/4.)
6. V_S >= c log S and R_S >= c sqrt(log S), for some c>0 depending on n.

*Proof.* **1.** t>=4, so L=2l with l>=1. Claim: some k in {0,...,L} has B_k <= (2D/delta)(4k+2). Suppose not. Then
D sum_{a<i<=b}(4i+2) < (delta/2) sum_{a<i<=b} B_i for all 0<=a<b<=L, and (*) becomes

    sum_{i=a+1}^{b} B_i < (16/delta)(B_a + B_b)     (0<=a<b<=L).

Let T_j = sum_{i=j}^{L-j} B_i for 0<=j<=l. Take a=j<l, b=L-j. The left side is >= T_{j+1} and B_a+B_b = T_j - T_{j+1}. So
T_{j+1} < (16/delta)(T_j - T_{j+1}), i.e. T_{j+1} < vartheta T_j. Therefore B_l = T_l < vartheta^l T_0 <= vartheta^l t/2 <= 1. But B_l
is an integer and by assumption B_l > (2D/delta)(4l+2) > 0. Contradiction.
With the k of the claim, Lemma 7' gives R_t <= k+B_k <= k + (8D/delta)(k+1) <= (1+8D/delta)(L+1). The bound on L uses
log(1+x) >= x/(1+x) at x=delta/16. V_t <= 2|Lambda_{R_t}|. A loop reads each cell at most twice, so its length is <= 4|Lambda_{R_t}|.
Between returns t <= S < t', the loop in progress stays in Lambda_{R_t+1} (Lemma 7', k=0) and its mirror image, so t'-t <= 8(R_t+2)^2 = O(log^2 t).
**2.** Every visited cell has sigma s(n_z) >= delta n_z - D. Summing over r(z)>k: delta A_k <= |E_k| + D V_t/2 <= 8J_k + D V_t/2. Lemma 6 gives
J_k <= B_k = A_{k-1}-A_k. So A_k <= theta A_{k-1} + D V_t/(2(8+delta)). Iterate from A_{-1}=t/2; since 1/(1-theta)=(8+delta)/delta,
A_k <= theta^{k+1} t/2 + D V_t/(2 delta). Double it for the lower half.
**3, 4.** Sum |s(n_z)-p n_z| <= D over the V_t visited cells, and use F4 for both halves; the number of i<k with i=c mod n is k/n+O(1).
Between returns use 1. Density: K >= |K+ - K-|.
**5.** The proof of Theorem A.5 uses only part 4 and the identities length = 2L_g+4 (right), 2L_g-4 (left). It holds unchanged.
**6.** That R is unbounded is Theorem A.6, whose proof uses no ballot condition. It also shows that no state recurs. Let v be the number
of cells of U visited by a return at time t. The visited set only grows, and for each size j<=v there is at most one visited set of that size. While
it is that set, at most n^j boards can occur at returns, each once. The loop that starts from each such board, if it is over by time t, has at most 4v steps. So
t <= 4v sum_{j<=v} n^j <= 8v n^v (the empty set, j=0, is the start). So v >= c log t. With v <= 2(R_t+1)^2 the bound on R follows. []

**Corollary (every uniform even start).** Let rho != 1/2 and start from the uniform grid of any even colour 2i. The same statements hold, with the same
bounds if D is replaced by 4m rho(1-rho). *Proof.* This is the blank start of the rule rotated by 2i. If its first letter is L,
reflect left-right; this exchanges L with R and K+ with K-, and replaces rho by 1-rho, consistently in all statements about K+, K-, radius and cells.
(Part 5 must then be read for the reflected rule.) []

**Remarks.**
- *Scope.* RRLLRR (rho=2/3), RRLLLL (1/3), RRLLRRLLLL (2/5) and words whose prefix sums go far below zero, such as RLLLRRRRR, are all covered.
- *G2, "round which corner?"* Round home, with the same boxes. The blank letter R enters only in Lemma 7' (blank cells turn the ant round one
  corner, so it cannot run into virgin ground); there it does not matter which letter is the majority. In (*) only delta=|p| matters.
- *Difference from Theorem A.* For strictly ballot words the extra term (D/delta)V_t in part 2 is absent. In general it cannot simply be dropped from this
  proof. Numerically it may be real: the ring reads of RRLLRRLLLL fall geometrically to about 10^3, then form a slowly falling plateau (check.out).
- *Consequence for attempt.md.* "Scope (iv)" there ("not proved for non-ballot words") is settled for rho != 1/2. Its section 6
  equivalence was derived for Theorem A ants; I have not re-derived it for the new ones.

## 4. rho = 1/2 (G3): what the argument still gives

**Proposition.** For every paired rule, rho = 1/2 included, from the blank grid, at every return at time t:
(a) R_t^2 + 3R_t <= t, so R_t < sqrt t. (b) V_t >= c log t. (c) If rho=1/2, then |K+ - K-| <= D V_t/4 <= n V_t/8.
*Proof.* (a) By Lemma 7' with k=0 the radius takes each value j=1,...,R_t for the first time in a different loop. In U that loop starts at r=0 and r
changes by at most 1 per step, so it reads a cell of each of the rings 0,...,j: at least j+1 reads in U, 2j+2 steps. Sum over j. (b) Proof of
Theorem A'.6. (c) Part 4 with p=0 (its proof at returns uses no hypothesis on rho). []

(c) is not enough for (K+ - K-)/S -> 0, because V_S=o(S) is not proved for rho=1/2.

## 5. Where it stops

1. **rho = 1/2.** Both the annulus inequality and the decay recursion have the factor delta on the left. At delta=0 they say nothing, because s(n_z) is
   bounded and turning does not see how often a cell is read. (a) gives only V_t <= 4(sqrt t + 1)^2, i.e. O(t), which is trivial. **Open:** V_S=o(S) for rho=1/2.
2. **Constants are poor.** For RRLLRR at 2x10^7 steps the proved radius bound is 51644; the observed radius is 15. The loss is in "8" (largest value seen: 4),
   in J_k <= B_k, and in counting every cell of an annulus as bad.
3. **Not addressed:** starts other than uniform even ones, the redraws, and convergence of other observables (still the open uniqueness question of attempt.md, section 6).

## 6. Numerical checks (evidence only; no proof uses them)

Own program check.c, in this directory. At every return it tests: [0] no run left open at a return; [1] radius grows by <=1 per loop; [2] 2R^2<=t
(stronger than (a); this form is not proved); [3] F4 and one downward crossing per loop; [4] |4(K+-K-)-pt|<=D V_t; [5] |E_k|<=8J_k and J_k<=B_k for all k;
[6] R_t<=k+(number of loops with a run outside Lambda_k) for all k. At about two checkpoints per decade it tests [7], (*) for all a<b.

    gcc -O2 -o check check.c -lm
    for r in RRLLRR RRLLLL RRLLRRLLLL ...; do nice -n 15 ./check $r 2e7 | tail -3; done > check.out
    bash sweep.sh | while read r; do nice -n 15 ./check $r 3e5 ...; done > sweep.out     # all 57 words w with w_0=R, an L, 2<=m<=6

**No violation of any test**, for 8 rules at 2x10^7 steps and all 57 words with m<=6 at 3x10^5 steps. Largest |sum eps| of a run: 4 (bound 8).
Largest left/right ratio in (*): 0.18 (RRLLLLRRRRRRRR).

| rule | rho | cells at 2x10^7 | radius | (K+ - K-)/t | (2rho-1)/4 |
|---|---|---|---|---|---|
| RRLLRR | 2/3 | 790 | 15 | +0.083335 | +0.083333 |
| RRLLLL | 1/3 | 1506 | 19 | -0.083306 | -0.083333 |
| RRLLRRLLLL | 2/5 | 2962 | 32 | -0.049940 | -0.050000 |
| RRLLLLRRRRRRRR | 5/7 | 1672 | 21 | +0.107103 | +0.107143 |
| RRLLLLLLRRRRRRRRRR | 2/3 | 1328 | 18 | +0.083290 | +0.083333 |
| RRLL | 1/2 | 39030 | 128 | +0.000492 | 0 |

Independent binary, `nice -n 15 /home/claude/slow-ants/turning RULE 1000000,100000000 1024 0 1`: at 10^8 steps 986, 1506, 3662 cells and radius 17, 19, 36 for
RRLLRR, RRLLLL, RRLLRRLLLL. From its counts (right-left)/steps = +0.083334, -0.083328, -0.049985.
