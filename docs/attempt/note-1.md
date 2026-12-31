> Record. The first note: an Opus instance's attempt at the proof (Theorems A to E). Written on 1 January 2027 (31 December, UTC) by an instance of Claude working for the
> attempt described in [`../attempt.md`](../attempt.md). Unedited below this line. Paths under `/tmp` are those of the
> machine it was written on; the programs it mentions beside itself are not in this repository. It has been
> read by the instances named in `../attempt.md` and by no person.

# Does the paired ant follow the count? What can be proved

Status words: **Theorem/Lemma/Proposition** = complete proof here (or an exact reference, always flagged);
**Conjecture**, **Heuristic**, **Numerical** = not proved. Written by an AI model; nobody has refereed it. I had no
web access, so I make no claim that any statement is new to the literature.

**Short version.**
1. The conjecture as literally stated (count = uniform over *all* allowed mirror-symmetric colourings) is **false**: the
   ant from the blank grid (and the redraw too) conserves a parity on the mirror line. A pattern on three cells occurs at
   exactly 1/2 of returns under that count and never for the ant (Theorem B). The repair is one extra condition. It does
   not change the law of the path under the count, so the home and return shares are unaffected.
2. For words w in which every prefix has strictly more of the first letter than of the other (RRRRLL, RRRRRRLL,
   RRRRRRLLRRLL, RRRRLLRRLL, every R^(2a)L^(2b) with a>b, and a suitable even starting colour of every rule with
   rho != 1/2) the *deterministic* ant from the blank grid is exponentially localised: time spent at distance > r is at
   most C theta^r of all time, it reaches radius O(log S) and O(log^2 S) cells in S steps (Theorem A).
3. For those ants some single-time averages provably converge to their value under the count, with error O(log^2 S / S):
   share of R-turns -> rho, share of each colour read -> 1/n, (returns from the right - returns from the left)/step ->
   (2rho-1)/4. The home share is pinned only between two bounds.
4. For every rho != 1/2 the repaired count is a probability measure, invariant for the ant, and **ergodic for the redraw**
   (Theorems C, D). For rho > 2/3 or < 1/3 the redraw *from the blank grid* converges to it (Theorem E; uses two cited
   theorems on the random-cluster model).
5. The conjecture for the deterministic ant remains **open**. For the ants of item 2 it is now equivalent to a uniqueness
   statement about invariant measures (section 6).

---------------------------------------------------------------------------------------------------------------------

## 1. Setup and lemmas

u = w_0 w_0 w_1 w_1 ... w_{m-1} w_{m-1}, n = 2m, w_0 = R, rho = #R(w)/m in (0,1). Write eps(R)=+1, eps(L)=-1.
y grows downward. U = {y <= 0} is the upper half. e_i = bottom side of the cell (i,0): these are the *line sides*.
Headings alternate vertical/horizontal, so each side has one crossing direction: e_i is crossed upward for i even,
downward for i odd. A letter in each cell joins its two entry sides to its two exit sides; the sides are thereby
partitioned into directed *strands*. A strand of U is **closed**, or an **arc** (from some e_{2i} to some e_{2j+1}), or
infinite. The *home lattice* is the sublattice of corners containing home = (right end of e_0); if all letters are R the
strands are clockwise circles round home-lattice corners, and a cell with L joins its two home-lattice corners.

**Lemma 1 (stack).** Reading a cell for the (k+1)-st time from blank, the ant finds colour k mod n, i.e. letter
w_{floor(k/2) mod m}. *Proof.* Each read adds 1. []
So the brief's stack picture is right. Even colour 2i = "unmarked, current letter w_i"; odd colour 2i+1 = "marked, letter w_i".

**Lemma 2 (mirror theorem; proof in docs/mirror.md, "The theorem").** At every return to the start pose (i) the
colouring is symmetric under (x,y)->(x,1-y); (ii) there is a labelling of sides by 0/1, constant on strands, all 0 at the
start, with: a cell is marked iff its two strands have different labels; (iii) the next loop is one closed strand of the
whole plane; in U it is the arc gamma from e_0 to some e_j, j odd, then its mirror image backwards; its letters do not
change before use; (iv) the loop's effect on labels is to flip the label of gamma. A cell of U read twice in a loop is
read twice by gamma and is unmarked when the loop begins. []
Hence everything is a function of the colouring on U. T denotes the return map on colourings of U: advance each cell by
the number of times gamma reads it. n_z = number of reads of z in U so far.

**Lemma 3 (what the redraw is).** In the mirror redraw from blank, (i)-(iv) hold, and its path has the law of the
following walk: each time a cell (with its mirror image) starts a new pair, the pair's letter is R with probability rho,
independently of the past. *Proof.* Redrawing within a class changes neither mark nor (for a marked cell) letter, so labels
survive and Lemma 2's induction applies. A cell first read in a loop while unmarked gets index i uniform in Z_m, i.e.
letter R with probability rho, independent of the past; if read again in that loop it still has index i. If read once, it
is marked; the next time it is read it is redrawn among odd colours of the same letter. By (iii) it is then read only once
in that loop, becomes unmarked, and its next letter is redrawn. So the index drawn at a marked read is never used. []
This also proves the point docs/mirror.md calls "observed and not proved": no cell first read at an odd colour is read
again in the same loop, for the redraw as well. The *walled* redraw is the same walk with every cell's first pair forced R.

**Lemma 4 (line labels; loops come in pairs).** From blank, for the ant and for both redraws: at every even-numbered
return (the start is number 0) all line sides have label 0; at every odd-numbered return exactly two have label 1, namely
e_0 and the side e_j by which the previous loop came down. Consequently loops number 2k+1 and 2k+2 come down through the
same side. *Proof.* All labels are 0 at the start. If all line labels are 0, the loop flips those on gamma: e_0 and e_j.
Labels are constant on strands, so the next gamma, starting at e_0 with label 1, ends at a line side with label 1, which
can only be e_j; it flips both back to 0. []

**Lemma 5 (turning).** (a) For gamma from e_0 to e_j, sum of eps over its reads is +2 if j>0 and -2 if j<0.
(b) Let r(x,y)=max(x-1,-x,-y), Lambda_r={z in U: r(z)<=r}, r>=0. Any maximal run of consecutive reads of gamma outside
Lambda_r has |sum eps| <= 8.
*Proof.* Draw gamma with quarter circles centred at cell corners, through midpoints of sides. Two strands in a cell do not
meet, so gamma is a simple C^1 curve meeting sides perpendicularly, and each R (L) turns it by 90 degrees clockwise (anti-clockwise).
(a) Close gamma by the line segment from e_j back to e_0. The result is a simple closed curve with two 90-degree corners;
the enclosed region lies above the segment. If j>0 it is run clockwise and both corners are clockwise, so by Hopf's
theorem on turning tangents 90*sum + 180 = 360. If j<0, reverse all signs.
(b) Let Q be the closed upper half-plane minus the open box covered by Lambda_r; its boundary is one line with 4 corners,
turning alternately +,-,-,+ (up to sign), so any stretch of it turns by at most 2 right angles in absolute value. A run
outside Lambda_r is a simple arc in Q touching the boundary of Q only at its two ends (at midpoints of distinct sides,
perpendicularly). Close it along the boundary of Q: a simple closed curve with total turning +-360. So the arc itself turns by at
most 4+2+2=8 right angles. []

**Lemma 6 (runs are paid for on the ring).** The number of runs of gamma outside Lambda_r is at most the number of reads by
gamma of cells with r(z)=r. *Proof.* gamma starts in Lambda_0 and r(.) changes by at most 1 per step, so each run is
immediately preceded by a read at a cell with r(z)=r. []

---------------------------------------------------------------------------------------------------------------------

## 2. Proved: the deterministic ant from the blank grid

Call w **strictly ballot** if every non-empty prefix of w has more letters w_0 than letters not w_0. Then rho>1/2. For
such w every prefix, of any length k>=1, of the periodic sequence u u u ... has sum of eps >= 1 (pair sums are >=1, and an
odd prefix adds +-1 to twice a sum >=1, or is the single letter R); the average prefix sum tends to 2rho-1 > 0. So
   delta := min_{k>=1} (1/k) sum_{i<k} eps(u_i) > 0.          (for R^(2a)L^(2b), a>b: delta = 2rho-1)

**Theorem A.** Let w be strictly ballot, theta = 8/(8+delta) < 1. For the ant from the blank grid:
 1. At every return, for all r>=0, the number of steps so far at cells z (or mirror images) with r(z)>r is at most
    theta^(r+1) times the number of steps so far.
 2. After S steps the visited radius is O(log S), the number V_S of cells visited is O(log^2 S), and every loop up to then
    has length O(log^2 S).
 3. (steps whose letter is R)/S = rho + O(log^2 S / S); for each colour c, (steps reading c)/S = 1/n + O(log^2 S / S).
 4. With K+ (K-) = number of loops up to S that came down to the right (left) of e_0:
    (K+ - K-)/S = (2rho-1)/4 + O(log^2 S / S). At every return, with no error term,
    K+ - K- >= delta S/4 (and delta = 2rho-1 for R^(2a)L^(2b)).
    So returns have lower density at least (2rho-1)/4: mean loop length at most 4/(2rho-1).
 5. 1 - 4(1-rho) <= liminf (home share) <= limsup (home share) <= 1 - (2/3)(1-rho).
 6. The visited radius is at least c sqrt(log S).

*Proof.* 1. At a return let A_r = number of reads so far of cells of U with r(z)>r, A_{-1} = all reads in U = half the
steps. A cell z of U is advanced only by its own reads, so by Lemma 1 its reads contribute sum_{i<n_z} eps(u_i) >= delta n_z.
Sum over cells outside Lambda_r, then regroup the same reads into runs (Lemmas 5b, 6):
   delta A_r <= sum over runs of (sum eps) <= 8 #runs <= 8 (A_{r-1} - A_r).
So A_r <= theta A_{r-1}, hence A_r <= theta^(r+1) A_{-1}. The lower half is the mirror image.
2. If a cell with r(z)=r>=1 has been read by a return at time t then 1 <= A_{r-1} <= theta^r t/2, so r <= log t / log(1/theta).
A loop reads each cell at most twice, so a loop ending at time t has length <= 4|Lambda_R| = 8(R+1)^2 with R = O(log t). If
t <= S < t' are consecutive returns then t'-t = O(log^2 t'), so t' <= 2S + O(1), and everything holds at time S.
3. For any k, |sum_{i<k} eps(u_i) - (2rho-1)k| <= 2n, and the number of i<k with i = c mod n is k/n + O(1). Sum over the V_S cells.
4. By Lemma 5a (both halves turn alike) the reads up to a return at time t have sum of eps equal to 4(K+ - K-). By the first
line of 3 this is (2rho-1)t + O(V_t). It is also >= delta t, because each cell
contributes at least delta n_z. Between returns use 2. The density bound follows from K >= K+ - K-.
5. A loop is a closed curve reading L_g letters L; its length is 4+2L_g if it comes down on the right and 2L_g-4 if on the
left (from #R-#L=+-4). L_g is even by mirror symmetry. The only right-hand loop of length 4 is the home loop. By 4,
 t - 4(K+ - K-) = sum_{right}(|g|-4) + sum_{left}(|g|+4) = 2(1-rho)t + O(log^2 t). A right-hand loop other than home has
|g|>=8, so |g|-4 >= |g|/2. Thus loops other than the home loop use at most 4(1-rho)t + O(log^2 t) steps: lower bound.
Upper bound: a loop has at most 4 home steps (each directed side is used at most once). So it has at least |g|-4 = 2L_g
other steps if right-hand; if left-hand, at least 2L_g-8 >= (2/3)L_g for L_g>=6, and for L_g=4 it is the four-step
left circle, with 3 = (3/4)L_g other steps. Summing, non-home steps are >= (2/3)(number of L reads) = (2/3)(1-rho)t + O(log^2 t).
6. The visited set is unbounded: the step map on (pose, colouring) is injective, so a bounded orbit would be periodic and
every visited cell would be read at both letters. In the top visited row take the rightmost visited cell z. If z is
entered vertically it is always entered from below, and some such read is R, leading right; if horizontally, always from
the left, and some such read is L, leading up. Either way an unvisited cell is entered, a contradiction. So no state
repeats; the number of returns before leaving Lambda_R is at most n^{|Lambda_R|}, each loop then has length
<= 4|Lambda_R|, so S <= exp(O(R^2)). []

**Scope.** (i) RRRRLL, RRRRRRLL, RRRRRRLLRRLL, RRRRLLRRLL, RRRRRRLLLL are strictly ballot. RRLLRR, RRLLRRLLLL, RRLLLL are not (nor
is any word with w_0=R, rho<1/2). (ii) By the cycle lemma (Dvoretzky-Motzkin) every cyclic word with rho>1/2 has a
rotation that is strictly ballot with first letter R, and with rho<1/2 one with first letter L. So **every** paired rule with
rho != 1/2 satisfies Theorem A (with R/L and right/left exchanged if rho<1/2) from the uniform grid of a suitable even colour.
(iii) Part 4 explains why the ants of one family agree so well in these quantities: all have the same limit with an
error bounded by a constant times V_S/S. (Heuristic: for the redraw the R-share should fluctuate like S^(-1/2).) (iv) For arbitrary w, parts 3
and 4 hold at returns with error O(V_S/S), so they hold whenever V_S = o(S). That is not proved for non-ballot words.

---------------------------------------------------------------------------------------------------------------------

## 3. Proved: the literal conjecture is false; the repaired count

**Theorem B.** At a return put
   Z = [c(2,0) odd and L] + [c(3,0) odd] + [c(4,0) odd and R]   mod 2.
For the ant from blank (any paired u), and for both redraws from blank, Z=0 at every return. Under the uniform measure on
the mirror-symmetric colourings allowed by the parities (in any finite box containing these cells, cells outside frozen
at one letter), Z=1 at exactly half of all returns. So the time average of the local observable [ant at e_0 heading up, Z=1] is 0 for the ant,
while under that count it is half the share of returns, which is positive for rho != 1/2.
*Proof.* The label changes between two sides of a cell iff the cell is marked and the letter does not pair them; opposite
sides of a marked cell always differ. Going e_2 -> right side of (2,0) -> left side of (4,0) -> e_4: at (2,0) (entered vertically) R
pairs bottom with right; at (4,0) R pairs bottom with right, so L pairs bottom with left. Hence Z = label(e_2)+label(e_4).
By Lemma 4 at most one line side besides e_0 has label 1 and its index is odd, so Z=0. Under the count: given the letters,
the allowed colourings correspond (up to a global flip, irrelevant to Z) to free labels on all strands, each with the same
number of colourings (m rho per R cell, m(1-rho) per L cell, marked or not). e_2 and e_4 are both *starting* sides of arcs,
so they lie on different arcs, whose labels are independent and fair. Positivity of the share of returns: Theorem C. []
For example the board with (2,0),(3,0) (and mirror images) at colour 1 and all else 0 is allowed, and is never met.

**The repaired count.** Assume rho>1/2 (exchange R and L otherwise). In a box Lambda_N, cells outside frozen at R, let
Omega_N^0 = colourings admitting a labelling with all line labels 0, Omega_N^1 = those admitting one with label 1 on exactly the two ends of
the arc through e_0. Lemma 4's argument gives T: Omega^0 -> Omega^1 -> Omega^0; T is injective (the step map is), so both are
bijections. Given a colouring in Omega^0 its labelling is unique, so under the uniform measure on Omega_N^0:
 (*) letters have law phi_N(omega) proportional to rho^{#R}(1-rho)^{#L} 2^{#closed strands}; given letters, closed strands have
     independent fair labels and arcs label 0; given both, colours are independent and uniform among those with the right
     letter and parity. On Omega_N^1 the same, except that the arc of e_0 has label 1.
So the repair keeps the letter law, hence the law of the loop from e_0, and with it the count's home and return shares.

**Lemma 7.** With G the graph of home-lattice corners, one edge per cell, open = L, x=2(1-rho)/rho: phi_N is proportional to
x^{#open} 4^{#clusters off the line} 2^{#clusters touching the line}. It satisfies the FKG lattice condition, and phi_N increases
stochastically with N to a measure phi, which is invariant under horizontal translation by 2, has finite energy, and is tail-trivial.
*Proof.* Closed strands are the outer contours of clusters off the line and the inner contours (#open-|V|+#clusters by
Euler), which gives the formula. The conditional odds of an edge given the rest are x if its ends are connected, x/2 if both
clusters touch the line, x/4 otherwise; this is non-decreasing in the rest, i.e. the lattice condition. phi_N is phi_{N+1}
conditioned on the new edges being closed: monotone, so the limit exists, and by sandwiching it does not depend on the
exhausting boxes: translation invariance. Odds lie in [x/4,x]: finite energy. Tail-triviality: for A increasing in a box
Lambda and B depending on cells outside Lambda', Lambda in Lambda', FKG monotonicity gives phi(A and B) >= phi_{Lambda'}(A) phi(B); let
Lambda' grow with B a tail event: phi(A and B) >= phi(A)phi(B). The same for B^c; adding, equality holds. []

**Theorem C.** Let rho>1/2, p=2rho-1, theta=8/(8+p). Under phi_N, and under phi: E|gamma| <= 2/p for the arc gamma from e_0,
and E #{reads of gamma outside Lambda_r} <= (2/p) theta^(r+1). Under phi all strands are finite almost surely. Let mu^0, mu^1 be the
measures on colourings built from phi as in (*). Then T is defined a.e., T mu^0 = mu^1, T mu^1 = mu^0, and the ant's step map
preserves the probability measure mu^ = {(colouring, step of its loop)} with base (mu^0+mu^1)/2, normalised by E|loop| < infinity.
Under mu^: P(letter read is R)=rho, each colour is read with probability 1/n, and E(K+ - K-) per step is p/4.
*Proof.* Under the uniform measure on Omega_N^0 union Omega_N^1, T is a measure-preserving bijection. For a cell z of the box and any
g on Z_n, E[g(c_z(Tx)) - g(c_z(x))]=0 = sum_c q_c (g(c+1)-g(c)), q_c = E#{reads of z by gamma at colour c}. So q_c does not depend on c and
the expected sum of eps over reads of z is p times the expected number of reads. Frozen cells contribute +1 >= p per read. With a_r = E#{reads
outside Lambda_r}, Lemmas 5 and 6 give p a_r <= 8(a_{r-1}-a_r) for r>=0 and p a_{-1} <= 2 (all finite in a box). The law of gamma is the
same on both sectors, so this holds under phi_N; pass to phi by Fatou on local events.
 *Strands finite.* The bound shows e_0's strand is finite. Suppose with positive probability the strand of a given side f is
infinite forwards. All cells of U are reachable from e_0 by directed paths (from a vertically entered cell (x,y) one reaches (x+-1,y),
then (x+-1,y+-1)), using each cell at most once (both exits are available from either entry, so repeats can be cut). Take such a path to
the cell that f leaves. The ray along the strand from f starts at a cell of the path and meets the path finitely often; let c be the path cell it leaves last,
and g the side by which it then leaves c. Set the letters on the path up to c so that e_0's strand follows the path to c and leaves by g; from g on the ray uses no path cell, so it is unchanged. Finitely many letters are changed, so by finite energy e_0's strand is infinite with positive probability: contradiction. Infinite
backwards: apply the reflection x -> 1-x combined with reversal of direction, which preserves phi_N and exchanges e_0 and e_1.
 *Invariance.* mu_N^i -> mu^i on local events: by (*) this needs only that strands through a fixed box stay in a larger box with
probability near 1 uniformly in N; for a fixed larger box that is a local event, so it follows from finiteness under phi. T acts locally
on the event that gamma stays in a box, so T mu_N^0 = mu_N^1 passes to the limit, likewise the other way. A tower over a
measure-preserving map with integrable height has a finite invariant measure. The last sentence is q_c = const and Lemma 5a. []
(The decay statement is an elementary proof, by turning number, of off-critical decay for this q=4 loop model at its boundary.)

**Corollary (route v).** For mu^-almost every start, time averages along the deterministic ant exist, and their mu^-mean is the count's value
(Birkhoff). That the limit is constant needs ergodicity of T^2 under mu^0, which I cannot prove (section 6).

---------------------------------------------------------------------------------------------------------------------

## 4. Proved: the redraw side

Describe a state by the labels sigma of the sides of U (this determines which cells are marked and the letters of marked cells). One loop of
the redraw: draw omega given sigma (letters of unmarked cells i.i.d. rho), let gamma be the strand of e_0, replace sigma by sigma^gamma. P = this kernel.
We say omega is compatible with sigma if sigma is constant on its strands.

**Lemma 8 (reversibility).** P is reversible for mu^0 -> mu^1; more precisely the involution iota(sigma,omega)=(sigma^{gamma(omega)},omega) carries the
law M^0 of (sigma,omega) [sigma from mu^0, omega drawn given sigma] to M^1. On states of finite support P is reversible for
pi(sigma)=rho^{#marked R}(1-rho)^{#marked L}. *Proof.* By (*), M^i is: letters phi, fair labels on closed strands, fixed labels on arcs; iota keeps
omega and changes the label of one arc. For finite support: pi(sigma)Pr(letters on gamma | sigma) = product of the weights of letters over cells
marked or on gamma, and this set is the same for sigma^gamma. []

**Lemma 9 (every closed strand can be flipped).** Let sigma have all nonclosed strands labelled 0 (an even return), omega compatible with sigma, all
forward rays finite, lambda a closed strand of omega. Then sigma^lambda is reached from sigma by an even number of moves of P, each of positive probability.
*Proof.* Fix a directed path P: f_0=e_0, f_1,... in U using each cell at most once and ending on lambda; cut it at its first side f_k on lambda. Let c_i be
the cell between f_i and f_{i+1}. Induction on k, for all labels at fixed omega. The closed strands met by f_0..f_{k-1} have smaller index, so by
induction we may first flip them to label 0, and at the end flip back those that were changed. Now suppose f_i, f_{i+1} (i<=k-2) are not joined by the letter of c_i. They
lie on the two passages through c_i (of two strands, or of one strand passing twice), and neither is on lambda; both have label 0, so c_i is unmarked and may be
switched. Switch all such c_i: omega' is compatible, lambda is still a strand of omega' (it does not pass the switched cells), and the strand gamma' of e_0 in omega' follows the path to c=c_{k-1}, where it
meets lambda. Let omega'' be omega' with c switched: there gamma' and lambda are merged into one arc. If their labels agree: move with omega'', then with
omega'. If they differ: move with omega', then with omega''. (After the first move of the second case the labels agree, so c is unmarked.) In both cases the net effect is to flip lambda.
Compatibility with omega' persists since labels stay constant on its strands. []

**Theorem D.** For every rho != 1/2, the redraw is stationary under the repaired count and P^2 is ergodic under mu^0. Hence for mu^0-almost every
start, almost surely, time averages (per step) of bounded local observables converge to their mu^ averages.
*Proof.* Stationarity: Lemma 8. Let f=1_A with P^2 f=f a.e.; by stationarity f(X_2)=f(X_0) a.s., so for a.e. sigma, f is constant on everything
reachable by an even number of moves. View f as a function of (sigma,omega) under M^0. By Lemma 9 it is invariant under flipping any closed strand;
given omega these labels are i.i.d., so by Kolmogorov's 0-1 law f=g(omega) a.e. Let c be a cell. Given omega, c is unmarked with probability >=1/2, and
then (sigma,omega^c) is also compatible, with law absolutely continuous to M^0 and the same sigma. So g(omega)=g(omega^c) a.e. Thus g is invariant under
finite changes, so (finite energy) measurable for the tail; phi is tail-trivial (Lemma 7); f is constant. The step version is
the ergodic theorem for the ratio of loop sums, with E|loop|<infinity. []

**Theorem E.** Let rho>2/3 (or <1/3). For the mirror redraw from the *blank* grid, the time average of every bounded local observable converges in
probability to its mu^ average.
Cited inputs: p_c(q)=sqrt q/(1+sqrt q) for the random-cluster model on Z^2 (Beffara, Duminil-Copin 2012) and, for p<p_c, exponential decay of
phi^wired_{box n}[0 <-> boundary] (Duminil-Copin, Raoufi, Tassion 2019). Both are quoted from memory.
*Proof.* Step 1, *localisation.* Work first in a box with frozen R outside. Up to loop K let A_r be the expected number of reads in U outside Lambda_r, F the
expected number of those that are first of a pair. First letters are fresh, so their expected eps sum is (2rho-1)F and the expected number of first R's is
rho F. Each second read repeats the letter of its first, so (sum eps) = 2(sum over first reads) - (sum over pending first reads) >=
2(sum over first reads) - #(first reads R). In expectation this is at least (3rho-2)F >= (3rho-2)A_r/2 (frozen cells contribute +1 per read, also enough). With d=(3rho-2)/2
and Lemmas 5, 6: d A_r <= 8(A_{r-1}-A_r), d A_{-1} <= 2K. So A_r <= (2K/d)theta^(r+1), theta=8/(8+d), uniformly in the box; hence
loops from blank in the whole plane are finite a.s. and satisfy the same bound.
Step 2, *entropy.* Let nu_j be the law of the state after j loops, Ent_j = -sum nu_j log(nu_j/pi). Since pi<=1, Ent_j <= Shannon entropy of nu_j <=
H(radius)+ (log 3) E|Lambda_radius| = O(log^2(j+2)), by step 1 (P(radius>r) <= A_r with K=j). Ent_0=0. By reversibility of P for pi,
 Ent_{j+1}-Ent_j = KL( nu_j(s)P(s,g) || nu_{j+1}(s^g)P(s^g,g) ) >= 0,
where g is the loop *with its letters*, P(s,g) its probability, and both sides are laws of the pair (s,g). (One must keep g: s and s^g do not always
determine it.) The identity is just pi(s)P(s,g)=pi(s^g)P(s^g,g), Lemma 8. So these divergences sum to O(log^2 K) over j<K.
Step 3, *limits are reversible.* Let nubar^0, nubar^1 be a subsequential weak limit of the averages of nu_j over even, odd j<K (labels form a
compact space). By convexity and lower semicontinuity of KL, and because P is local up to small error (step 1), nubar^0(ds)P(s,g) is
carried to nubar^1(ds')P(s',g) by (s,g)->(s^g,g). In the limit too, e_0's strand is finite a.s. on both sectors and labels of arcs are 0 on sector 0 (line labels are local).
Let M^i be the joint law of (sigma,omega). Given sigma and gamma with its letters, the letters still free are those of cells
unmarked and not on gamma, and these cells are the same for sigma^gamma. So iota carries M^0 to M^1. Switching a letter at an unmarked cell multiplies M^i by the odds (rho/(1-rho))^{+-1}.
Step 4, *identification.* First, no strand is infinite forwards: else follow a path from e_0 to the first side f on such a strand; as in Lemma 9 all earlier strands can be made
to have label 0 (closed ones flipped; nonclosed ones end on the line forwards, so have label 0), one more move adjusts to the label of f's strand if that is 1,
and a switch then puts e_0 on an infinite strand, with positive probability since all operations are nonsingular: contradiction. So
every nonclosed strand ends on the line and has label 0 on sector 0. Lemma 9 applies. The sequence of operations it uses switches each cell back, so
the odds cancel, and flipping a closed strand at fixed omega preserves M^0: closed strands have i.i.d. fair labels given omega. Comparing omega with omega^c on the
event "c unmarked" (probability 1/2 if the two strands at c differ and one is closed, 1 otherwise) gives for the letter law psi of M^0: odds of L to R at
c given the rest = ((1-rho)/rho) 2^{change in number of closed strands}. A strand keeps one L-cluster on its right (at c with
letter R these are the clusters of the two ends of c). So the change is +1 iff the ends of c are already connected, and it is 0 rather than -1 iff both strands at c are nonclosed, which
forces both clusters to touch the line or be infinite, and holds if both touch the line. So by Holley's criterion phi_N <= psi <= phi^1 :=
limit of the model with the outer boundary wired and counted as a line cluster.
Step 5, *phi^1=phi.* phi^1 is tail-trivial (as Lemma 7) and in a ball about a corner at height h is dominated by the fully wired model, so P(corner is joined to distance h/2)<=
e^{-ch} (x<2 is p<p_c(4)). For X>0, with h0 fixed large, the probability that an infinite L-cluster has a corner on one of the columns next to x=+-X above height h0 is <1/4;
closing the boundedly many edges of those columns below h0 costs a constant factor. So with probability >= eps' not depending on X no infinite cluster crosses column X or -X. So with
probability >= eps' it happens for infinitely many X; then an infinite cluster, having a corner with |x|<X for some such X, would lie in a vertical strip and contain corners at all large heights, which has
probability 0 by Borel-Cantelli. So with probability >=eps' there is no infinite cluster, hence by triviality almost surely none. Then a box is a.s. surrounded, inside
a larger one, by closed edges (explore the clusters meeting the outer boundary), and given these the law inside is a free one, <= phi. So phi^1=phi, psi=phi, and nubar^0=mu^0; likewise nubar^1=mu^1.
Step 6, *averages.* The empirical measures Theta_K of (X_j), j even, are random elements of a compact space; any limit in law Theta is a.s. P^2-invariant
(martingale differences, and step 1 for the locality of P^2) and E Theta = mu^0. mu^0 is ergodic, hence extreme among invariant measures, so Theta=mu^0. Loop sums: the reads made by loops leaving Lambda_r
number in expectation, per loop, O((r+1)^2 theta^r), so truncation is harmless. []

What E does not cover: rho in [1/3,2/3], where step 1 lacks a bound on pending R's, and the *walled* redraw, for which pi is not reversible.
RRRRLL sits exactly at the excluded value 2/3.

---------------------------------------------------------------------------------------------------------------------

## 5. The case against

1. **Literal form: false** (Theorem B). The repository's sampler starts from blank, so it obeys the same constraint and could not reveal it.
2. **Repeated letters: false for colours.** If w is a shorter word with every letter repeated k>=2 times, the TurmiteLean dilation theorem (cited,
   not re-proved) confines the colours further. *Numerical:* for RRRRRRRRLLLL the colours of five cells near home at even returns leave 4344 of 7776 predicted combinations empty.
   So the hypothesis "w is not a letterwise repetition" is necessary for colour observables.
3. **Further hidden conservation laws?** I looked for a third one: at even returns, given parities and letters, the repaired count makes
   the colours of (0,0),(1,0),(0,-1),(1,-1),(2,0) uniform. *Numerical* (9x10^7 steps): chi2/df = 0.74 for the ant of RRRRLL (redraws: 1.31, 1.39), 1.29 for
   RRRRRRLL (redraw 1.21); no predicted combination missing. No sign of one.
4. **A systematic offset from periodic dealing.** Theorem A shows there is none, up to O(log^2 S/S), in R-share, colour shares and net returns. In other observables an O(1) offset is not
   excluded by proof. The possible mechanism: the home share depends on the *joint* phases of neighbouring cells, and those are
   driven by the same loops (a home loop advances (0,0) and (1,0) together). Nothing here shows that joint phases equidistribute; the test in 3 says they do to the precision of the run.
5. rho=1/2: the identity gives net returns o(1) per step if V_S=o(S), and no localisation. No finite invariant count is available, consistent with shares tending to 0.

## 6. Routes tried and where each stops

(i) *Invariance*: done for rho != 1/2 (Theorem C).
(ii) *Redraw*: ergodic (D); from blank for rho>2/3 (E). Stops at **Missing Lemma 1**: for rho in (1/2,2/3], E V_K = o(K) and uniform integrability of loop lengths for the redraw
from blank. I expect steps 2-6 to go through then (step 2 needs only Ent_K=o(K)); not written out.
(iii) *Derandomisation a la Holroyd-Propp*: stops at the start. Their bound compares visit counts through a function harmonic for a fixed finite-range
kernel, each site's discrepancy being bounded by its rotor. Here the walk is Markov only on the infinite space of boards; the
discrepancy to be controlled is that of a stack indexed by (cell, local board pattern), and the ant deals letters by cell, not by pattern. What survives is
the case where the test function depends on the letter alone: Theorem A(3,4). The entropy argument of E has no deterministic analogue: a deterministic bijection produces no entropy.
(iv) *Large a in R^(2a)LL*: gives Theorem A(5): 1-4/(a+1) <= home share <= 1-(2/3)/(a+1), and the same proof gives these bounds under mu^. So ant and count
agree to O(1/a). Even the coefficient of 1/a is not determined: it needs the frequency with which two neighbouring cells show L *simultaneously*, a joint-phase statement.
(v) *Almost every start*: reduced to **Missing Lemma 2**: if w is not a letterwise repetition, T^2 is ergodic under mu^0. The proof of D breaks because the ant cannot choose letters:
an invariant function need not be invariant under single flips. Even ergodicity would not settle the blank grid, which is mu^0-null.
(vi) *Rearrangements*: words with equal rho have the same limits in A(3,4); I found no exact relation beyond that.
**Blank grid, strictly ballot w.** By A(1) the empirical measures of the ant (on colourings of U with a step mark) are tight, loop lengths are uniformly
integrable, and every limit point is a T-invariant probability measure on the repaired sector. So the conjecture for these ants is equivalent to
**Missing Lemma 3**: the only limit point is mu^. Invariance alone cannot give it unless one shows unique ergodicity or uses the blank start; tools for
unique ergodicity need equicontinuity or a specification-type property, and neither is available for T.

## 7. Formal statement of the repaired conjecture

    Letter := {R, L};  w : Fin m -> Letter, m >= 1;  u : ZMod (2m) -> Letter, u c = w (c.val / 2)
    State  := (Int x Int) x ZMod 4 x (Int x Int -> ZMod (2m))         -- position, heading (0 up,1 right,2 down,3 left), colouring
    step (z,d,c) := let d' := if u (c z) = R then d+1 else d+3
                    (z + dir d', d', update c z (c z + 1)),   dir 0,1,2,3 = (0,-1),(1,0),(0,1),(-1,0)
    s_0 := ((0,0),0, fun _ => 0)
    rho := #{i | w i = R}/m
    Hyp: w 0 = R;  rho != 1/2, 0 < rho < 1;  not exists k >= 2, k | m, with w (k*q+a) = w (k*q) for all q, a<k.
    Box count: for N, B_N := {(x,y) : -N <= x <= N+1, -N <= y <= N+1}. frozenstep N := step, except that a cell outside B_N is
       read as colour 0 and not changed (frozen at the letter of colour 0; for rho<1/2 frozen at L instead).
       Reach N := set of states s such that s is the start pose, c = 0 off B_N, c(x,y)=c(x,1-y), and there is lab : Side -> ZMod 2 with
         lab constant along paired sides at every cell;  for z in B_N: (c z).val odd <-> the two pairs at z have different lab;
         lab = 0 on every side of the line y = 1/2, or lab = 1 exactly on the two line sides of the strand through e_0, and 0 on the others.
       cnt_N(g) := (sum_{s in Reach N} sum_{t < ret s} g(frozenstep^t s)) / (sum_{s in Reach N} ret s),  ret = first return time to the start pose.
    Conjecture: for every g : State -> Real depending only on position, heading and finitely many cells,
       exists l, Tendsto (fun N => cnt_N g) atTop (nhds l) and Tendsto (fun S => (1/S) sum_{t<S} g(step^t s_0)) atTop (nhds l).

The first limit exists: Theorem C (rho>1/2 with R frozen; exchange letters otherwise). Only the second is conjectural. For g depending on position and heading only, the non-repetition hypothesis can be dropped.

## 8. What would be needed

In order of apparent difficulty: Missing Lemma 1 (a sharper handling of pending R's); V_S=o(S) for non-ballot words; the joint equidistribution of the phases of two
neighbouring cells, the first single-time statement beyond Theorem A and enough for the 1/a coefficient; Missing Lemma 2; Missing Lemma 3.

## 9. Experiments (scripts and outputs beside this note)

* `laws.c` -> `laws.out` (3x10^7 steps; eight ants, two redraws). At every return: turning +-4, loops paired as in Lemma 4, Z=0. **No exception.**
  RRRRLL: (K+-K-)/S = 0.08334127 against 1/12; radius 14, 726 cells. RRRRRRLL: 0.12500460 against 1/8. RRLLRRLLLL (not covered by Theorem A):
  -0.04995767 against -0.05. The share of time outside radius r falls by a factor of about 5 for each 2 rows for RRRRLL (theta there is a crude 0.96).
  R^18 LL: home share 0.8045, bounds 0.6 and 0.933.
* `box_count.py` -> `box_count.out`: all colourings of a 6x1 box (RRLL, RRRRLL, RRLLLL). T bijective, sectors exchanged, colours read equally often at each cell,
  P(Z=1)=1/2 exactly. (A first version compared too few line sides and reported the sector exchange as failing; the check was wrong, not the claim.)
* `phases.c` -> `phases.out`: the test of section 5, item 3. (Its last column is uninformative: no cell reached the threshold it uses. The run of RRLLRRLL
  had too few returns to test anything.)
