> Record. The third note: a fifth instance on the rules with rare L's (decay by 3/a a ring; the home share to first order; what decides the second order). Written on 1 January 2027 (31 December, UTC) by an instance of Claude working for the
> attempt described in [`../attempt.md`](../attempt.md). Unedited below this line. Paths under `/tmp` are those of the
> machine it was written on; the programs it mentions beside itself are not in this repository. It has been
> read by the instances named in `../attempt.md` and by no person.

# Dilute rules R^(2a) LL: decay with ratio 3/a, first-order home share, and what decides the second order

Written by an AI model; not refereed. **Theorem / Lemma** = complete proof here. Table 1 is a finite statement (256 cases)
proved by exhaustive enumeration in `check.py`, so Theorem 3 is computer-assisted in that one place. Theorems 1 and 2 are not.
Used from `/tmp/agents/proof/attempt.md` ("the note"): Lemmas 1, 2, 4, 5a, Theorem A.2 (V_S = O(log^2 S), loops of length O(log^2 S)), Theorem C.

## 0. Notation

w = R^a L, a >= 2, eps = 1/(a+1), N = 2a+2 colours; colours 0..2a-1 show R; 2a and 2a+1 show L. Note eps/(1-eps) = 1/a.
eta := eps/a = 1/(a(a+1)), so eps^2 <= eta <= 1/a^2. gamma = arc of the loop in U, from e_0 to e_j. T = number of steps so far at a return,
K = loops so far, H = home steps so far, V = cells of U visited. n_z = reads of the cell z in U so far, lam_z = those that found L.
A_r = sum of n_z over r(z) > r, B_r = sum of lam_z over r(z) > r; A_{-1} = T/2 (mirror symmetry).
In statements about **the count**, all these are expectations for one loop under mu = (mu^0+mu^1)/2 of Theorem C (p = 1-2eps > 0), T = E|loop| < infinity.

**Lemma 0 (stacks).** Ant from blank: eps n_z - 2 < lam_z <= eps n_z. Count: lam_z = eps n_z exactly.
*Proof.* Ant: the L's stand at the end of each period: for n = Nq+s, 0<=s<N, lam = 2q + max(0,s-2a), eps n = 2q + eps s. For s <= 2a the difference
eps s is in [0,2); for s = 2a+1 it is 2-eps-1 in (0,1). Count: mu is T-invariant, n_z <= 2 in a loop, so for every function g on colours
0 = E[g(c_z after) - g(c_z before)] = sum_c q_c (g(c+1)-g(c)), q_c = E#{reads of z at colour c}. So q_c does not depend on c, and 2 of the N colours show L. []

## 1. Goal G1

**Theorem 1.** Let a >= 2. For the ant from blank at every return, and for the count, for all r >= 0:
A_r <= (3/a) A_{r-1}, hence **A_r <= (3/a)^(r+1) A_{-1}** (useful for a >= 4). Also B_r <= eps A_r.
In terms of eps: for a >= 3, A_r <= (4 eps)^(r+1) A_{-1}, i.e. C = 4, a_0 = 3. There is no additive error term.

*Proof.* B_r <= eps A_r is Lemma 0. Count the R-reads outside Lambda_r. The strand gamma uses no side twice, and its letters do not
change before use (Lemma 2).
(i) An L-read is followed in gamma by at most three R-reads before the next L-read. After the L at a cell c, gamma has a corner v of c on
its right, and as long as it reads R it goes clockwise round v; the three other cells round v come first, the fourth would be c, which shows L.
(ii) If gamma has read no L yet, it is still going round home, so it is in Lambda_0 = {(0,0),(1,0)}, or has left U.
(iii) So every R-read at a cell z with r(z) > r >= 0 comes at most three R-reads after a last L-read at some c, and c and z lie in the same 2x2 block round v.
r(x,y) = max(x-1,-x,-y) changes by at most 1 within a 2x2 block. So r(c) > r-1.
Each L-read thus serves at most three R-reads: A_r <= B_r + 3 B_{r-1} <= eps A_r + 3 eps A_{r-1}, and A_r <= (3 eps/(1-eps)) A_{r-1}. For r = 0 this reads
A_0 <= (3/a) A_{-1}. For the count take expectations (all finite). For a >= 3, 3/a = 3eps/(1-eps) <= 4 eps. []

The turning number is not needed. Consequence: a cell with r(z) = r >= 1 read before a return at time T forces (3/a)^r T/2 >= 1, so the visited radius is at
most log(T/2)/log(a/3) for a >= 4.
For later use: **B_0 <= (3/2) eta T, A_1 <= (9/(2a^2)) T, B_1 <= (9/2)(eta/a) T.**

## 2. Goal G2

For a loop let h = its home steps and **d = 8*[j<0] - (4-h)**. By mirror symmetry h = 1 + 2f + [j=1], where f = 1 if gamma goes from (0,0) to (1,0) through their
common side: (0,0) heading up occurs once per loop; (1,0) heading right and (0,1) heading left are mirror images; (1,1) is read heading down iff e_1 is crossed. So
d is in {-3,-2,-1,0} for j > 0 and in {5,7} for j < 0.

**Lemma 1 (exact accounting).** H = (1-2eps) T + sum over loops of d + 4e, where 0 <= e < 2V for the ant and e = 0 for the count.
*Proof.* A loop has #R-#L = +4 (j>0) or -4 (j<0) (Lemma 5a, both halves), so its length is 4 - 8[j<0] + 2 #L. Summing, with
#L in the plane = 2B_{-1} and B_{-1} = eps T/2 - e (Lemma 0): T = 4K - 8K^- + 2 eps T - 4e, K^- = number of loops with j<0. And H = 4K - sum(4-h). Subtract. []

**Lemma 2.** If gamma reads no L outside Lambda_0, then d = 0. So the number of loops with d != 0 is at most B_0.
*Proof.* gamma reads (0,0) heading up. If L, it goes round the corner (upper left corner of (0,0)) through three cells outside Lambda_0, all R, and reads (0,0) again, heading
down, L: it goes to (1,0). If R, it goes to (1,0) at once. The same at (1,0): if L, three R's and L again, then e_1. So f = 1 and j = 1. []

**Theorem 2.** Let a >= 2. For the ant from blank
   1 - 2eps - 4.5/(a(a+1)) <= liminf (home share) <= limsup (home share) <= 1 - 2eps + 10.5/(a(a+1)),
and the home share under the count lies between the same bounds. Hence |liminf - count|, |limsup - count| <= 15/(a(a+1)) = O(1/a^2).
*Proof.* Lemmas 1, 2 and -3 <= d <= 7 give -3B_0 <= sum d <= 7B_0, with B_0 <= (3/2) eta T. For the ant 4e/T <= 8V/T -> 0, and stopping between returns changes H and T by
O(log^2 S) (Theorem A.2). []
In powers of eps: eta = eps^2/(1-eps) <= (3/2) eps^2.

## 3. Goal G3: the second-order coefficient

Names of the eight cells of Lambda_1: g=(0,0), h=(1,0); round the upper left corner of g: t=(-1,0), r=(-1,-1), b=(0,-1); round the upper right corner of h: p=(1,-1), q=(2,-1), s=(2,0).
Call a loop **clean** if gamma reads no L outside Lambda_1; the others number at most B_1. Per clean loop let
P = [gamma reads L at b and p, d = -3], C = [L at b and p, d = -2], Q = [L at b and p, d = 7]. In words, all with the bridge b,p at L:
P: g,b,p,s show L, gamma leaves by s. C: g,b,p,h show L, the L's close a circuit round (0,0),(1,0)'s common top corner. Q: h,p,b,t show L with g at R, gamma comes over the bridge and leaves by t to the left.

**Table 1 (finite check).** gamma of a clean loop is the arc found when all cells outside Lambda_1 show R. For all 256 choices of the 8 letters, with n, lam the reads of this one loop,
X := n_t - lam_t, Y := n_s, and an integer G defined by (T4):
 (T1) d = 5 lam_t - lam_s + 2(Q - P - C);  if no L is read outside Lambda_0: 2n_t = lam_g, 2n_s = lam_h, n_h >= 1.
 (T2) n_b - n_p = X - Y.      (T3) n_g - n_h = X - Y + lam_t + lam_s.
 (T4) lam_g - lam_h = 2(X-Y) + lam_t + lam_s - 2G;  |G| <= 1; G = 0 unless b and p are both read at L; G = 0 in P and in C.
 (T5) n_p - n_s is 0 or 1, and 0 unless b or p is read at L.
 (T6) if n_p = n_s then G = 0, n_b = X, and lam_b = lam_p = P + C.
 (T7) n_b - X and n_p - Y are 0 or 1, and 0 unless b or p is read at L.
 In P each of g,b,p,s, in C each of g,b,p,h, is read at L exactly once; in Q, h,p,b,t.
*Proof.* Enumeration: `check.py`, 256 cases, all pass. []

**Theorem 3 (second order; which joint statistic).** Let a >= 2, sum over clean loops up to a return (for the count: probabilities per loop). Then
   H/T = 1 - 2 eps + eps^2/2 + 2 (Q - P - C)/T + E,   |E| <= 80/(a^2(a+1)) + 8V/T   (no V term for the count).
*Proof.* By Lemma 1 we need sum d. For a loop that is not clean, d - 5lam_t + lam_s lies in [-13,9], so by (T1) sum d = 5 lam_t - lam_s + 2(Q-P-C) + 13 theta B_1, |theta|<=1.
(Errors O(V) from Lemma 0 are omitted below: they are multiplied by factors tending to 0 after division by T, and are not in the constant; read all inequalities for the ant with +O(V/T).)
 K^- <= B_0 and Lemma 1 give (1-2eps)T/4 <= K <= (1-2eps)T/4 + 2B_0. A second read of g (or h) in a loop needs an L in that loop, so K <= n_g <= K + B_{-1} <= K + eps T/2, and
 K - B_0 <= n_h <= K + eps T/2 (h is missed only if d != 0, by the proof of Lemma 2). So n_g/T and n_h/T lie in [1/4 - eps/2 - 1.5 eta, 1/4 + 3 eta].
 By (T1), n_t = lam_g/2 except in loops with an L outside Lambda_0, where they differ by at most 2: |n_t - lam_g/2| <= 2B_0 <= 3 eta T; same for n_s, lam_h.
 With lam = eps n: |n_t/T - eps/8|, |n_s/T - eps/8| <= 3.5 eta (use eps <= 1/3, eps^2 <= eta). So lam_t/T and lam_s/T are eps^2/8 up to 3.5 eps eta. Hence
 sum d / T = 4 eps^2/8 + 2(Q-P-C)/T up to 21 eps eta + 58.5 eta/a <= 80 eta/a. []

So the single-cell frequencies, fixed by the periodic stacks, give the explicit coefficient 1/2. The only joint statistic that could change
the eps^2 coefficient is the frequency of the simultaneous four-cell events Q, P, C. The order of magnitude they must beat is eps^2 T.

**Theorem 4 (the count).** a >= 2: home share under the count = 1 - 2eps + eps^2/2 + E', |E'| <= 86/(a^2(a+1)).
*Proof.* By Lemma 7 of the note the conditional probability under phi that an edge is open (L) given the rest is at most x/(1+x) = 2eps/(1+eps), x = 2eps/(1-eps). P, C, Q each need four given
cells at L when the loop starts, so each has probability <= 16 eps^4 per loop; every loop has at least 4 steps, so each is <= 4 eps^4 T. Then 2|Q-P-C| <= 16 eps^4 T <= 6 (eta/a) T. []

**Theorem 5 (the ant: P and C are negligible).** Let a >= 4. For the ant from blank, limsup (P+C)/T <= 95/(a^2(a+1)). Consequently
   liminf (home share) >= 1 - 2eps + eps^2/2 - 270/(a^2(a+1)),
   limsup (home share) <= 1 - 2eps + (3/4) eps^2 + 87/(a^2(a+1)),
   |home share of the ant - home share under the count| <= eps^2/4 + 356/(a^2(a+1))   (for liminf and for limsup).
*Proof.* A **stretch** is a maximal run of consecutive clean loops; there are at most B_1 + 1. In a stretch Table 1 applies to every loop, so its linear relations hold for sums over any span of loops in it.
For a cell let psi(c) = c for c <= 2a, psi(2a+1) = a. One read changes psi(colour) by 1 - (a+1)[letter is L]. So over any span n_z - (a+1) lam_z = change of psi(c_z). Put
u = X-Y = n_b-n_p, w = lam_t+lam_s, delta = (change of psi(c_g)) - (change of psi(c_h)). Inserting T3 and T4 in n_g - n_h = (a+1)(lam_g-lam_h) + delta:
   (*)  (2a+1) u + a w - 2(a+1) G = -delta.

*P.* Let Z = (n_p - n_s since the start of the stretch) + (c_p - c_s at the start). By T5, Z never decreases, and it grows by at most 1 per loop, only in loops with an L at b or p.
Claim: for one value of Z there are at most two loops of type P or C. Suppose three, l_0, l_1, l_2, consecutive among those, and take the span from just before l_0 to just before l_2. All its loops have n_p = n_s, so by T6 G = 0,
n_b = X, and b and p are read at L once in each of l_0, l_1 and never else. Each of b, p shows L at both ends of the span and has two L-reads in it, so n_b = n_p = N. So u = 0, X = N,
n_s = n_p = N, so lam_s = 2; and n_t = X + lam_t >= N, so lam_t >= 2; w >= 4. In P and C g shows L at the start, so at both ends psi(c_g) is a or 2a; psi(c_h) is in [0,2a]. So -delta <= 2a + a = 3a and (*) gives w <= 3.
Contradiction.
At a P-loop p and s both show L, so Z = c_p - c_s is -1, 0 or 1 mod N. If Z grows by D in the stretch, it takes at most 3(D/N+1) such values. So P <= 6(D/N+1) in the stretch. The D's add up to at most B_0 (b, p are outside Lambda_0). In total
P <= 6(B_1+1) + 6B_0/N <= (27 eta/a + 4.5 eta/a) T + 6.

*C.* Take seven C-loops C_0,...,C_6 in one stretch, consecutive among C-loops, the span from just before C_0 to just before C_6, and W = lam_t+lam_s+lam_b+lam_p in it. Claim: W >= (a-2)/2. Suppose W < (a-2)/2.
g,h,b,p show L at both ends, so delta = a e with e an integer, |e| <= 2, and u is in {-2,...,2} mod N. By T4 |G| <= lam_b <= W. By (*) (2a+1)|u| <= 2(a+1)W + 2a < a^2 + a, so |u| < 2a = N-2, so
|u| <= 2. Rewrite (*) as a(2u + w - 2G + e) = 2G - u. The right side has size <= 2W+2 < a, so it is 0: 2G = u, w = -e - u <= 4.
On the other hand b shows L at both ends and has at least 6 L-reads, so n_b >= 3N; likewise n_p. By T7 n_t >= X >= 3N - W >= 2N and n_s = Y >= 3N - W >= 2N. Any 2N consecutive reads of a cell contain 4 L's, so w >= 8. Contradiction.
So a stretch with M C-loops contains floor((M-1)/6) disjoint spans of this kind, each with W >= (a-2)/2, and M <= 6 + 12 W_stretch/(a-2). As t,s,b,p are outside Lambda_0,
C <= 6(B_1+1) + 12 B_0/(a-2) <= (27 eta/a + 36 eta/a) T + 6, using 1/(a-2) <= 2/a.
Sum: (P+C)/T <= 94.5 eta/a + o(1).

*Conclusion.* Theorem 3 with Q >= 0 gives the lower bound (80 + 189 < 270). A Q-loop reads t at L, so Q <= lam_t <= (eps^2/8 + 3.5 eps eta)T + o(T): 2Q/T <= eps^2/4 + 7 eta/a, the upper bound. Between returns: Theorem A.2. The
last line compares with Theorem 4 (87+86 above, 270+86 below). []

**Corollary.** The eps^2 coefficients of ant and count agree if and only if Q/T = o(eps^2) for the ant as a -> infinity (along the times that realise the limsup). The ant's coefficient lies in [1/2, 3/4]; the count's is 1/2.

The constants are crude: 270/(a^2(a+1)) is below eps^2/2 only for a above about 540. The statements concern the limit of large a; at moderate a they are weak.

## 4. Where it stops

**Not proved: Q/T = o(eps^2) for the ant.** Everything else in G3 is proved. The method for C fails for Q for a real reason, not for lack of care:
Q needs g at R, so psi(c_g) is free and (*) does allow a long series of Q's.
*Numerical:* such **phase locks exist**. Rule a=20, Lambda_1 with R frozen outside, one of 40 random starts (seed 19): 20 Q-loops, in pairs at loops ..., 663180, 664822, 666464, ..., spacing exactly 1642 =
2a(2a+1)+2. The ant from blank, a=20: exactly one lock in 3x10^8 steps (6.8x10^7 loops), eight pairs with spacing 1642 from loop 58150183. Within a lock Q/T is of order eps^2. A lock lasts of the order of a/4 to a/2 periods because g gains
4 colours on itself per period and must stay at R.
To finish one must show that locks are rare. In a stretch this looks feasible (n_b - n_t, which must be 0 or +-1 mod N at a Q, moves only by about 1 in about a periods). But stretches end after about a
periods too, and I have no control of what the loops with L's outside Lambda_1 do to c_b - c_t. That needs the joint phases of the next ring, where the same question returns.
*Heuristic:* most such loops only make a leaf detour, which changes none of the relations; those that matter need a second bridge and should have frequency O(eps^4).

**Conjecture.** For the ant, Q/T = O(eps^3), so home share = 1 - 2eps + eps^2/2 + O(eps^3), as for the count.

About the heuristic in the task: additivity of the two home detours is right (Lemma 2: d = 0), and a first-ring cell does show L in two of each 2a+2 of its reads. The eps^2/2 comes from the loops that leave by t (d = 5, frequency eps^2/8
per step) and by s (d = -1, same frequency), not from phases. The phase of g against h does not enter at this order. The phases of the *bridge* b, p together with t and h do enter.

## 5. Numerical checks (not part of any proof except Table 1)

Own code: `ant.c` (ant, classification of loops), `antq.c` (same, prints the loop numbers of Q), `check.py` (Table 1; exact count in boxes). All run with `nice -n 15`.

`python3 check.py 2`: Table 1 holds in all 256 cases. Exact home share of the count in the box Lambda_2 (all 2^18 letter choices, weight x^#open 4^#(clusters off the line) 2^#(clusters on it), R frozen outside); column = (share - 1 + 2eps)/eps^2.
`./ant a 300000000` from blank, no box. "pred" = 1/2 + 2(Q-P-C)/(eps^2 T).

| a | count, Lambda_2 | ant, 3x10^8 steps | pred for ant | P, C, Q each /(eps^2 T) |
|---|---|---|---|---|
| 5 | 0.4976 | 0.4183 | 0.4981 | .0007 .0011 .0008 |
| 10 | 0.4797 | 0.4552 | 0.4992 | .0002 .0004 .0003 |
| 20 | 0.4832 | 0.4766 | 0.4996 | .0001 .0001 .0000 |
| 40 | 0.4897 | 0.4884 | 0.4999 | .0000 .0001 .0000 |
| 80 | 0.4943 | 0.4957 | 0.5000 | .0000 .0000 .0000 |
| 160 | 0.4970 | - | - | - |

The ant column tends to 1/2, with a remainder near -eps^3/2 (numerical only). For a = 80 the start-up term 4e is visible: the sum of d alone gives 0.4937. The frozen outside of the box changes the count column by O(eps).
In Lambda_1 the count column is 0.830, 0.701, 0.612, 0.559, 0.530, 0.515 for the same a: also towards 1/2.

Theorem 1: largest A_r/(eps A_{r-1}) over all returns, r = 0..5 (4x10^7 steps): a=5: 1.56 1.16 1.19 1.13 1.12 1.05; a=10: 1.53 1.08 1.13 1.04 .90 .22; a=20: 1.51 1.04 1.10 .84; a=40: 1.51 1.02 1.04. Proved bound: 3(1+1/a).
So the constant 3 is not sharp; about 1.5 at r = 0. The steps (i)-(iii) of its proof and Lemma 2 were tested at every loop ("viol=0"). The repository's `turning RRRRRRRRRRRRRRRRRRRRLL 20000000 1024 0 1` gives reads_by_distance
8611798, 1251834, 122428, 12660, 1183, 99, consistent with this.
