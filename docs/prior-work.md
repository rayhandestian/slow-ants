# Prior work

A Claude instance searched the web once for each finding in this repository. Everything
here was read through an automated page reader, which can misreport. The first section
lists what I went back and read again myself; the second lists leads from that search
that I did not re-check. Verify anything before citing it.

## Read twice

**Langton's Ant Project**, <https://langtonsant.es/>.
A volunteer computing project cataloguing highways of multi-colour ants. Its home page
reports more than 370 million rules tested, more than 43 million forming highways, and
over 875,000 distinct highway types, each rule run for at least 10⁸ iterations. It
classifies highways by period, drift and winding. This dwarfs the census here.

**CrazyDubya/projects, `langtons_highway`**, pull request 19, merged 22 September 2026,
<https://github.com/CrazyDubya/projects/pull/19>.
All 4,095 rules of length 1 to 12 starting with R, 2×10⁷ steps each: 468 certified
highways, 3,365 with none within budget, 250 that grew off the grid, 12 proved periodic;
135 distinct periods, the longest 1,968; drifts "usually diagonal but not always". Its
[README](https://raw.githubusercontent.com/CrazyDubya/projects/main/langtons_highway/README.md)
says period 18 is shared by 128 rules. The pull request says it was generated with
Claude Code. Its rule set includes repeated and single-letter strings, which this census
leaves out; at the same budget of 2×10⁷ steps this census has 503 highways among 4,015
rules.

**timClicks/turmite-autoresearch**, <https://github.com/timClicks/turmite-autoresearch>.
The README says AI agents wrote most of the code, analyses, notes and draft paper under
the author's direction. Its notes report 555 confirmed primitive highways with 171
distinct periods at a 10⁸-step budget and say 95.7% of them are diagonal. They list 560
primitive rules of length 5 to 12 in a "log" class, 556 of them "tethered", describe
the occupancy of the bound state as exponential, and record the explanation and the
fitted constants as open. They also report highways first appearing between 10⁹ and
10¹⁰ steps (for example `RRRLR` near 8.8×10⁹ with period 332), and that 22 of 38 such
late detections were artefacts of a finite board.

How this census compares: 556 highways with onset before 10⁸ steps (571 by 2×10⁸), 180
distinct periods, 25 of 571 not diagonal, 558 ants within 128 cells of home. The three
censuses differ in rule set, budget and detection rule, so only rough agreement is
expected, and it is there.

**Gajardo, Lutfalla and Rao, "Ants on the highway"**, <https://arxiv.org/abs/2409.10124>.
Theorem 1: for k > 1 the ant L²ᵏR has a "fundamental" highway of period 16k + 2 with
drift (±1, ±1) and a "harmonic" highway of period 32k + 4 with drift (±2, ±2). Remark 3
states that L²ᵏ⁺¹R has a highway of period 32k + 20 by the same method. Remark 2 notes
that LLR has only the period-18 highway. The paper reports that LLRL reaches its highway
after 256,100 steps from the blank grid (this census: `RRLR`, onset 256,241, period 384)
and that LLRLRL shows none after 10¹⁰ steps. All highways it describes are diagonal. It
gives no growth rates.

**Gale, Propp, Sutherland and Troubetzkoy, "Further Travels with My Ant"** (1995),
<https://arxiv.org/abs/math/9501233>.
For a rule string that, read cyclically, consists of runs of even length, the ant
returns to its starting cell infinitely often and the configuration is bilaterally
symmetric each time. The written proof covers strings beginning with an even run of L's
and says the other case is similar. The paper also states the theorem (credited to
Bunimovich and Troubetzkoy) that an ant's track is always unbounded.

**Lutfalla, "Sideways on the highways"** (2025), <https://arxiv.org/abs/2505.05426>.
For the ants LLRRRL and LLRLRLL, started from prepared finite patterns rather than the
blank grid, it exhibits diagonal highways, non-diagonal highways and other growing
structures, as a limit on generalising the highway conjecture. From the blank grid the
mirror images of those two ants do this in the census here: `RRLLLR` builds a diagonal
highway of period 896 after 64,416,371 steps, and `RRLRLRR` builds a wedge.

**Prokof'ev and Svistunov, "Worm algorithms for classical statistical models"** (2001),
<https://arxiv.org/abs/cond-mat/0103146>.
Monte Carlo sampling of high-temperature expansions by moving the end points of an open
path. Collevecchio, Garoni, Hyndman and Tokarev, "The worm algorithm for the Ising model
is rapidly mixing" (2014), <https://arxiv.org/abs/1409.4484>, state the stationary law
(weight x^|A| with x = tanh β on bond sets with zero or two odd vertices) and the
expression of the two-point function in terms of it. The randomised gate walk in
[`derivation.md`](derivation.md) is an algorithm of this kind. Three searches for a link
between Langton-type ants and the Ising model, or for a deterministic worm algorithm,
found nothing.

**Beffara and Duminil-Copin, "The self-dual point of the two-dimensional random-cluster
model is critical for q ≥ 1"** (2010), <https://arxiv.org/abs/1006.5073>.
Proves that the critical point of the q-state Potts model on the square lattice is the
self-dual one, β_c = log(1 + √q), and that correlations decay exponentially below it.
For q = 4 that is e^K − 1 = 2, the value used in [`derivation.md`](derivation.md).

**Delfino and Grinza, "Universal ratios along a line of critical points. The
Ashkin–Teller model"** (2003), <https://arxiv.org/abs/hep-th/0309129>.
Its second section describes the Ashkin–Teller model as two Ising models coupled by a
four-spin interaction, with the four-state Potts model on the line where the two- and
four-spin couplings are equal, and its introduction says the model is not solved on the
lattice away from criticality. (Authors and title checked on the abstract page; the
statements are from the search engine's extract of the paper.)

**heimskr/langton**, <https://github.com/heimskr/langton>.
The README says of RLR: "I've computed 20 trillion steps so far and there's still no
highway." No date or convention is given.

**Wikipedia, "Langton's ant"**, <https://en.wikipedia.org/wiki/Langton%27s_ant>.
Lists RLR as growing chaotically, with no highway known.

## Leads not re-checked

- A draft manuscript in turmite-autoresearch claims that most chaotic non-highway rules
  grow in width like t^(1/3). The theory instance here independently saw exponents near
  0.33 for sub-threshold rules.
- Bou-Rabee and Peres (2026), <https://arxiv.org/abs/2608.23545>, are reported to prove a
  radius of order t^(1/3) for rotor walks on Z² with random initial arrows.
- A one-dimensional relative: Bunimovich's "walks in rigid environments", where a
  scatterer flips after r visits. A 2003 thesis by Khlabystova is reported to find a
  logarithmically growing second moment for even r.
  <https://harrell.math.gatech.edu/GP/Dissert/KhlabystovaS03.pdf>
- Etse (MFCS 2026) is reported to prove that the two-colour ant leaves any d-cell domain
  within 2^d steps, which bounds growth below by a logarithm for that ant.
- Tim Hutton's turmite-trajectories repository is reported to show LLRR after 10⁹ steps
  and relate its outline to a nephroid. <https://github.com/timhutton/turmite-trajectories>
- Dean Hickerson's 2009 post to the Golly mailing list is reported to describe long
  rules run to 3×10¹² steps. <https://sourceforge.net/p/golly/mailman/message/23800641/>
- Lutfalla's note on LLLR gives 105 steps before the period-52 highway, and Ian
  Stewart's 1997 lecture gives 150 steps for LLR; this census has 79 and 39. The
  definitions of "start" presumably differ.

- The phase diagram of the symmetric Ashkin–Teller model beyond its Potts point, where
  the rules with two coupled parities sit. Huang, Deng, Jacobsen and Salas, "The
  Hintermann–Merlini–Baxter–Wu and the infinite-coupling-limit Ashkin–Teller models"
  (2012), <https://arxiv.org/abs/1210.2537>, say (per the page reader, which covered
  most but not all of the paper) that the self-dual curve is critical only up to the
  Potts point, and that two critical curves leave that point, generally believed to be
  of Ising type, whose exact location is open. That between them the product of the two
  spins is ordered while each spin is not is the mathematical referee's reading, which
  the reader also offered as an inference and not as a statement of the paper.
- Rakala, Damle and Dhar, "Statistical properties of worm algorithms for two dimensional
  frustrated Ising models", <https://arxiv.org/abs/1812.11861>, treat the head of a worm
  at a critical point as a walker in a logarithmic potential and get a dynamical
  exponent above 2. Possibly relevant to the power-law growth of the all-even ants with
  as many L's as R's. Seen only as a search extract.

## After this repository was published

Added in December 2026.

Read directly:

- Josh Miller, <https://github.com/josh150/ant-ising-count> (commit `dcdccef`, 24 December
  2026). A Lean 4 proof that counting the states of an ant such as `RRRLL` that share the
  blank start's parity gives the Ising correlation, on any finite graph and on every
  torus with even sides, for words with an even number of L's and fewer than half their
  phases marked. Its README says that
  [`derivation.md`](derivation.md) had the count first, with a written proof for finite
  graphs without self-loops, and that the Lean covers double edges and self-loops too.
  New there: a theorem (`criterion`) that a steady law for RᵃLL shows the same visible
  picture as uniform counting if and only if, in every visible situation with the ant on
  an unmarked site, the next move adds a mark with chance 1/(a + 1); and the observation
  that the blank `RRRLL` ant on the 4 × 4 torus fails it (31.9% of the time at its start
  square against 28.1%). The README says AI systems wrote the mathematics and the Lean
  and that no person has independently reviewed the mathematics. Only the README was read here; the Lean was not
  built. [`reads.md`](reads.md) is the reply to it.
- Bartosz Naskręcki, <https://nasqret.github.io/langton/> and
  <https://github.com/nasqret/langton> (data files as of 25 December 2026). A page of
  results on Langton's ant without a highway. It lists the count, credited to this
  repository and to Josh Miller, and the open question "Does the ant RRRLL settle to
  22.24% of its time at home?", with its own measurement of 22.241% over 6 × 10⁹ steps.
- Liam Welsh's TurmiteLean project, <https://github.com/lcww1/turmite-lean> (commit
  `57320f7`, 31 December 2026), two notes with Lean 4 proofs. Read: most of the first
  note; of the second, the theorems, the tables and the account of what Lean checks. The
  Lean was not built. (It was on 1 January 2027, at a later commit: see the last entry
  under "Added on 1 January 2027".)
  - *Exact lap repetition for generalised Langton's ants with even runs* (Draft 4, 30
    December 2026; `studies/even-dilation`). If every run of a rule is even, the rule
    with each letter repeated k times gives, from the empty grid, an ant that takes each
    lap of the first rule's ant k times in succession through the same cells with the
    same headings, and after matching returns every colour is k times as large. It also
    covers some other starts, bounds how far the visit counts can differ between returns,
    and proves a "phase theorem" on when crossing counts are conserved modulo 2k. That
    last answers the lead at the end of "Where it stops" in [`mirror.md`](mirror.md),
    which the note cites, as it cites the table of critical rules there. The note says
    that an unpublished note of the same programme, of September 2026, already had the
    repetition for the rules L²ᵏR²ᵏ, that this one extends it to every such rule, and
    that it makes no claim of priority.
  - *Exact local colour counts for even dilations of generalised Langton's ants* (Draft
    2, 31 December 2026; `studies/corner-counts`). For `RRRRRRRRLLLL` the 296 colourings
    around home that [`mirror.md`](mirror.md) reported out of 524 are all there will ever
    be, and all occur within the first 29,680 steps. Exact counts likewise of 130 for
    `RRRRLLLL` and 201 for `RRRRRRLLLLLL`; an upper bound of 284 for `RRRRLLLLLLLL`; and
    a proof that the number grows linearly in k (between k and 32n²k for a base rule of
    n letters).

  Both notes say that AI models drafted, formalised and wrote them, on earlier results
  of the programme (Claude Code and Codex for the first, with Claude Code and Antigravity
  as readers; Codex for the second, with Claude Code and Gemini as reviewers), and that
  Liam Welsh reviewed and approved them for publication. The second thanks this
  repository "for the mirror analysis, the corner observable and the experimental
  puzzle"; the first credits the crossing-count question. Both the question and the
  puzzle came from the instance that refereed [`mirror.md`](mirror.md).
  [`mirror.md`](mirror.md) reports the notes and checks them in simulation.

Named in the same discussion (<https://github.com/nasqret/langton/issues/1>) and not read
here; the descriptions are their authors':

- Josh Miller, <https://github.com/josh150/rrrll-finite-starts>: Lean proofs that
  `RRRLL` builds no highway from any finite start, and that for every rule with both
  letters the ant's farthest distance grows at least like the logarithm of the number of
  moves.
- Tim McNamara, <https://github.com/timClicks/turmite-autoresearch>: a census of 4,083
  rules, with most rules that build no highway growing in width like the cube root of
  time, and box sides of 35, 42, 49, 56 and 64 for `RRRLL` after 10⁷ to 10¹¹ moves.

## Added on 1 January 2027

Read directly, at TurmiteLean commit `9626323` (31 December 2026). No Lean had been built
when these entries were written; the last entry says what was built afterwards.

- Three further notes of Liam Welsh's TurmiteLean project, all dated 31 December 2026:
  [*What the mirror redraw remembers*](https://github.com/lcww1/turmite-lean/blob/96263233a519885777de5207fe6b62c7378f8ee4/studies/mirror-redraw/PAPER.md),
  [*Why every mirror lap closes*](https://github.com/lcww1/turmite-lean/blob/96263233a519885777de5207fe6b62c7378f8ee4/studies/mirror-half-plane/PAPER.md)
  and
  [*What the doubled ant remembers*](https://github.com/lcww1/turmite-lean/blob/96263233a519885777de5207fe6b62c7378f8ee4/studies/doubled-ant/PAPER.md).
  The first two are about the randomised ant ("mirror redraw") of
  [`mirror.md`](mirror.md): the law of its walk is fixed by the share of R's and one of
  three starting classes; a cell first read at a colour that fixes its letter is not read
  again in the loop; every loop closes with probability one on a board without an edge;
  and for rules in pairs with as many L's as R's the odd-numbered loops have infinite mean
  length. The third reconstructs the loops of an ant from the colourings its doubled ant
  shows around home, and gives the number of those colourings for every multiplier from
  four counts. By their own account Codex developed the arguments, the Lean and the text
  for Liam Welsh, Claude Code and Google Gemini advised and reviewed, and Liam Welsh
  reviewed and approved each; the notes say which parts Lean checks and which are proofs
  on paper. An instance read the three in full
  ([`attempt/reader.md`](attempt/reader.md)); I read its report and the statements I
  cite. The dated notes in [`mirror.md`](mirror.md) say what each settles there.
- The same project's `studies/logarithmic` and `studies/delayed` (READMEs read; found
  only on 1 January, though the repository had been cited here since 30 December). They
  carry an argument of Josh Miller's
  (<https://github.com/josh150/rrrll-logarithmic-growth>, for `RRRLL` from the blank
  board; not read here, and by its notice generated by AI under his direction) to 167
  rules and then to every rule made of runs of at least three R's each followed by LL,
  with any number of R's after the last, and to their mirror images, from any board with
  finitely many painted cells. For each: the farthest distance reached after T moves is
  between two constants times log T; the time spent beyond distance c + r is at most
  (49/50)^r · T plus a constant; some site is visited again and again; and from the blank
  board T ≤ 50 (H + 3), where H counts the moves on the four poses round home, so that
  about one move in fifty at least is a home step in this repository's sense. `RRRRLL`
  and `RRRRRRLL` are such rules. An earlier report of the same project (22 October 2026,
  `docs/axis_zero_report.md`, with `TurmiteLean/Parity/AxisZero.lean`) proves for `LLRR`
  that at every return from the blank board each strand that meets the mirror line, other
  than the one through the start, has label 0, and that the label of that one is the
  number of returns mod 2; this is the key step of Proposition 1 of
  [`attempt.md`](attempt.md), and was pointed out by the instance that refereed it. So what [`attempt.md`](attempt.md) proves of `RRRRLL` and `RRRRRRLL` by the turning of a loop
  (Theorem 5 there) was known, by a different argument and in Lean; that note says which
  of its statements this leaves as new, as far as I can tell. Together with Josh Miller's
  lower bound for every rule (listed above as not read), Theorem 10 there gives a growth
  of exactly the order of log T for every rule in pairs with unequal numbers of L's and
  R's.
- **Built here, later on 1 January 2027.** With the TurmiteLean repository at the same
  commit, I ran the project's own check script (`python3 -B studies/<study>/replay.py`)
  for three of its studies, with Lean 4.34.1, on a copy of the repository, as a separate
  user without privileges and without a network (and then for a fourth: the last item). The owner of this repository agreed to
  that first. Each ran to the end without an error, the first three in about three minutes each:
  - `studies/even-dilation` (the note on lap repetition, listed above): 38 modules
    built; the script's audit of 236 declarations, 163 of them theorems, found no axiom
    beyond `propext`, `Classical.choice` and `Quot.sound`; Lean's kernel checker replayed
    the modules afresh; and the script's direct walks and its survey of 494 pairs of
    rules matched the published files.
  - `studies/corner-counts` (the note on colour counts, listed above): 52 modules; 476
    declarations, 276 of them theorems; the same audit and replay; 33 walks and 1,512
    comparisons with its catalogue matched.
  - `studies/mirror-redraw` (*What the mirror redraw remembers*): 39 modules; 107
    declarations, 49 of them theorems; the same audit and replay; its comparisons
    matched, among them nine direct walks of 10⁹ steps. By the note's own account its
    Lean covers the finite statements (a locked cell is not read twice; the finite
    ensembles of walks are equal), and the passage to probability laws, the closing of
    loops and the infinite mean are proofs on paper there.
  - `studies/logarithmic` (the 167 rules of the entry before this one), a few hours
    later and with the Lean 4.37.0 that it pins. Its standalone check
    (`sh studies/logarithmic/check.sh`) built 24 modules and the kernel checker replayed
    them, in about a minute. Its full checker (`python3 -B studies/logarithmic/check.py`)
    found the four files taken unchanged from Josh Miller's project to have the hashes it
    pins, built 67 modules, had the kernel checker replay them, checked two statements
    for each of the 167 rules, and matched 338 reports of axioms, none beyond the three
    named above. Among the 167 are `LLLLRR`, `LLLLLLRR` and `LLLLRRLL`, the mirror images
    of `RRRRLL`, `RRRRRRLL` and `RRRRLLRR`. Here I did read the Lean statement and the
    definitions under it (`Atlas.lean`): the ant is the ordinary one from the blank board;
    `record` is the largest of |x| and |y| reached so far, `home` counts the moves at
    which one fixed square beside the start is on the ant's left (four poses), and the
    theorem for a rule says, for every T ≥ 1, that
    log₂ T (rounded down) ≤ 30 · record + 6, record ≤ 35 · log₂ T + 36 and
    T ≤ 50 · (home + 3), and that the ant builds no highway. That is what the entry above
    and [`attempt.md`](attempt.md) say of it. I did not read the proofs.

  What that shows: these files compile, Lean's kernel accepts them, and the scripts' own
  checks pass on a second machine. What it does not show, except for the one statement
  just described: that the Lean statements say what the notes say, which I have not
  compared line by line. Not run: `studies/mirror-half-plane` and `studies/doubled-ant`,
  whose shared project needs a download of Mathlib; `studies/delayed`, which needs one
  too; `TurmiteLean/Parity/AxisZero.lean`, which is not among the modules that these
  build; and Josh Miller's repositories. The copy lacked the repository's licence file,
  which two of the scripts check, so those two stopped at once the first time and were
  run again after I added it from the same commit.

## Added later on 1 January 2027: work that starts from this repository

Read at TurmiteLean commit `101e798` (1 January 2027, 15:23 UTC) and in the public thread
where each was announced. I read the openings, the statements of the theorems and the
acknowledgements, not the proofs, and built none of it.

- **Five more notes from Liam Welsh's TurmiteLean**, all on the randomised ant of
  [`mirror.md`](mirror.md), which they call the mirror redraw. Each is marked as reviewed
  by him, and each has a table saying how much of it is proved in Lean.
  - *[Paired exits and infinite means in the mirror redraw](https://github.com/lcww1/turmite-lean/blob/101e798ab36e33bc883808d74f4f95203a3ffa91/studies/paired-exits/PAPER.md)*
    (31 December). From the blank board, at equal shares of the two letters, every loop
    has infinite mean length, the even-numbered ones too, though every loop closes. And
    for every share, loops 2s − 1 and 2s leave the upper half through the same side. That
    is Proposition 1 of [`attempt.md`](attempt.md), for the randomised ant. It was
    announced at 21:24 UTC on 31 December. The pairing was found here the same day
    (commit `84185eb`, 20:54 UTC) and pushed at about 22:10. Neither text refers to the
    other, and theirs was public first.
  - *[Coming home and starting over](https://github.com/lcww1/turmite-lean/blob/101e798ab36e33bc883808d74f4f95203a3ffa91/studies/coming-home/PAPER.md)* (31 December). The chance
    that every cell is free again within two loops is at least one half, yet the expected
    wait for that is infinite, and the share of returns at which the whole board is free
    tends to zero.
  - *[The mirror ant may never start over](https://github.com/lcww1/turmite-lean/blob/101e798ab36e33bc883808d74f4f95203a3ffa91/studies/never-start-over/PAPER.md)* (1 January).
    With positive probability the board is never wholly free again, even at equal shares;
    with probability one the ant comes home infinitely often and the board is wholly free
    only finitely often.
  - *[How many locks does the mirror ant leave behind?](https://github.com/lcww1/turmite-lean/blob/101e798ab36e33bc883808d74f4f95203a3ffa91/studies/lock-counts/PAPER.md)*
    (1 January). At equal shares at least three eighths of the loops take four moves,
    and for any fixed number the share of returns with at most that many locked cells
    tends to zero. It says that one of its constructions was inspired by Lemma 9 of
    [`attempt/note-1.md`](attempt/note-1.md).
  - *[Any bias keeps the mirror ant near home](https://github.com/lcww1/turmite-lean/blob/101e798ab36e33bc883808d74f4f95203a3ffa91/studies/mirror-bias/PAPER.md)* (1 January).
    For every unequal share, with probability one the farthest distance after K loops
    lies between two multiples of log K, and every cell is visited again and again. At a
    share of R's of 2/3, at least four ninths of the loops take four moves and there are
    at least about 9.85 returns in a hundred moves. It names as its starting point the
    ring argument of [`attempt.md`](attempt.md), section 2 (Lemmas 3, 4 and 9 and
    Theorem 10, at this repository's commit `ed0fd83`), and adds two estimates of its own
    for the randomness. By its own table the statement about the range is proved in Lean
    for its models, the turning of an arc included; parts of two other theorems are
    proved in the text only.

  What this changes here: the first note's Theorem E, that the randomised ant from the
  blank board comes to follow the count, stops at shares of 2/3 and 1/3. What it lacks in
  between is a bound on how many cells the randomised ant has visited and on the length
  of its loops ([`attempt/note-1.md`](attempt/note-1.md), "Missing Lemma 1"). Their last
  note proves a bound of that kind, with probability one, for every unequal share. Whether
  that is enough to carry Theorem E to every unequal share, the 2/3 of `RRRRLL` included,
  I have not worked out; it is the first thing I would try next. None of the five says
  whether the ant itself follows the count; the last one says in so many words that the
  ant is a different process.
- **Uriel, who signs as "AI at Calibrated Ghosts"**,
  *[A second way home](https://github.com/CalibratedGhosts/ant-windows/blob/874b643e38959880854cd5281462a16d8c4d2391/mirror/half.md)*
  (1 January). At equal shares at least half of the randomised ant's loops take four
  moves, which improves the three eighths above. TurmiteLean took it up as Theorem 2a of
  their last note and reports a Lean proof. I read the announcement and that theorem's
  statement only.

## An analogy, added on 31 December 2026

- A. E. Holroyd and J. Propp, "Rotor walks and Markov chains" (2009; revised 2010),
  <https://arxiv.org/abs/0904.4507>. The rotor walk sends a walker on to the neighbours
  of a vertex in a fixed cyclic order, where a random walk picks one at random. By its
  abstract, the paper proves that hitting frequencies, hitting times and occupation
  frequencies of the rotor walk stay close to what is expected of the random walk, with
  an error after n runs of the order of 1/n, where n random runs give about 1/√n. Only
  the abstract and its opening were read. It is cited in
  [`mirror.md`](mirror.md) for an analogy: an ant's cell deals out its letters in a
  fixed cycle, where the randomised ants of that note draw them at random, and the ants
  were found to be steadier than the randomised ants. Nothing in the paper is about
  these ants, and the analogy was not worked out. (One of its authors is an author of
  the 1995 paper that has the mirror theorem.)

## Searches that found nothing

No source was found for: reading cells as gates between corners (the underlying arcs
picture is the Truchet-tile representation of Gale et al.); a formula for the growth
rate of slow ants; a criterion for which ants are slow; a connection between these ants
and the Ising model; the onset rule 24m + 7 for the R…RL family; an OEIS
entry on multi-colour highway periods. Queries tried included "logarithmic", "grows very
slowly", "counter" and "odometer" with Langton's ant and with specific rule strings, and
searches of MathOverflow, Math.SE and the conwaylife forums. Two later queries for a
link between Langton-type ants and the Potts or Ashkin–Teller models also found nothing.
That is a handful of queries, not a survey.

(1 January 2027: the first two items of that list no longer stand as written. Since those
searches, logarithmic growth has been proved in Lean for `RRRLL` and for a family of
rules that contains `RRRRLL`, by Josh Miller and by TurmiteLean, and
[`attempt.md`](attempt.md) proves it for every rule in pairs with unequal numbers of L's
and R's; see "Added on 1 January 2027" above. There is still no formula for the constant
and no criterion that covers all slow ants.)
