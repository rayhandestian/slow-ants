> Record. An instance's report on the three TurmiteLean notes of 31 December 2026, set against docs/mirror.md. Written on 1 January 2027 (31 December, UTC) by an instance of Claude working for the
> attempt described in [`../attempt.md`](../attempt.md). Unedited below this line. Paths under `/tmp` are those of the
> machine it was written on; the programs it mentions beside itself are not in this repository. It has been
> read by the instances named in `../attempt.md` and by no person.

# Reader's report: three TurmiteLean notes of 31 December 2026 against slow-ants `docs/mirror.md`

Read in full, at turmite-lean commit `96263233a519885777de5207fe6b62c7378f8ee4` (committed 2026-12-31 18:56:17 UTC):

| short name | files read in full |
|---|---|
| N1 | `studies/mirror-redraw/PAPER.md` (206 lines), `README.md` (50) |
| N2 | `studies/mirror-half-plane/PAPER.md` (109), `README.md` (45), `PROBABILITY.md` (57, the Lean proof guide), `verification/README.md` (43) |
| N3 | `studies/doubled-ant/PAPER.md` (213), `README.md` (22), `verification/North.lean` (35) |

No folder has a `CHECKS.md`. Each has a `checks/` directory of scripts and result files. Of those I read
N1 `checks/paired.py`, `redraw.py`, `pilot.csv`, `paired.json`, `redraw.json`, and N2 `verification/statements.txt`.
I also read the statements (not the proofs) of these Lean declarations: `Redraw/Model.lean` (whole file),
`walk_good`, `no_locked_repeat`, `at_return`, `prepare_visible` (`Redraw/Prefix.lean`), `coupled`,
`pose_and_classes` (`Redraw/Sync.lean`), `dilation_poses` (`Redraw/Flags.lean`), `physical_classification`,
`physicalLaw`, `draw`, `ranks` (`MirrorProbability/Uniform.lean`), `Recurrent` (`Return.lean`),
`Gap`, `duration`, `odd_infinite` (`Odd.lean`).

On your side: `docs/mirror.md` in full (872 lines) and README.md lines 588-709, at HEAD `6d7717f`; and, to check
their citations, `docs/mirror.md`, `mirror.c`, `mirror.py`, `slow.py`, `tests/test_mirror.py` at the commit they
pin, `ed18b385` (2026-12-31 14:22:05 UTC).

Conventions in this report. "Lean per N1/N2/N3" is their statement; I built no Lean. "I checked" means a
pure-Python simulation of mine (section D.3) or my reading of a Lean statement, and it says which. Line numbers
"l." are of the file named. Everything from their notes is paraphrased, except one short quotation per note,
marked as such. Mathematical statements are restated in my words; the wording is mine, the content theirs.

---

## A. The three notes

### A.1 N1: "What the mirror redraw remembers"

**(i) Title, date, authorship, review.**
Title as above. Byline (l.3): a research note of TurmiteLean, dated 31 December 2026. Credits (l.204-206):

| who | role, as the note states it |
|---|---|
| Codex | for Liam Welsh: worked out the arguments; wrote the manuscript; wrote the Lean files; ran the experiments. After the reviews, reworked proofs and exposition. |
| Claude Code, Google Gemini | each on its own: advice on where to take the research; review of the manuscript. |
| Google Gemini | credited with suggesting the two-lap reset, by which the infinite mean of the first lap is carried to later laps. |
| Liam Welsh (human) | reviewed the illustrated first draft; approved publication, 31 December 2026. README l.50: the two AI reviews came before his. |
| slow-ants | thanked (l.204) for three things: the mirror redraw, the matched-choice experiment, the question about balanced excursions. |
| others | recurrence and symmetry traced to Gale, Propp, Sutherland and Troubetzkoy; the certificate, dilation and corner results credited to Liam Welsh's TurmiteLean programme. |

**(ii) Statements.** Standing hypotheses (l.19-21): square lattice without an edge; start in cell (0,0) facing north on
the blank board; a word over L, R that contains both letters and whose cyclic runs are all even; "ideal" redraw =
independent, exactly uniform draws within a class.

| # | statement (my wording) | status given | lines |
|---|---|---|---|
| Thm 1 | Take two words as above. The pose sequences (cell and heading at every step) of their mirror redraws from the blank board are equal in law **exactly when** the words agree in p = (number of R)/n and in initial class. Initial class: "free" for every aligned word; for a shifted word, "locked" to its first letter. In that case the two can be coupled so that the poses are equal at every step. | In N1: (a) Lean for the pathwise coupling at every finite time (`coupled`, `pose_and_classes`) and for equality, with multiplicities, of all finite pose histories in a *reduced* sampler (`same_histories`, `actual_history`); (b) paper for: uniform-draw probabilities, passage to the law of the infinite process, the converse, and the rotation of a shifted spelling into aligned coordinates (l.200). In N2's proof guide the law statement itself, with the converse, is listed as proved in Lean (`physical_classification`, `inverse`; `PROBABILITY.md` l.9-10). | l.39; proof l.83-85; status l.7, l.188-200 |
| Lemma 1 | A certificate survives a redraw: swap a cell's colour for another colour of its class and the same labelling of sides still certifies the board. | Stated with a paper proof. `Prefix.lean` has `keep_certificate`, `patch_ok` (names seen; not in N1's table of checked results). | l.57 |
| Lemma 2 | Whatever colours are picked within the classes, and at any moment of a lap: the path walked since the lap began is the beginning of the frozen contour through home on the "revised opening" board; and each time the walk is back at home the real board is its own mirror image and has a certificate. Consequence (l.69): **a cell that opens the lap in a locked class is read at most once in that lap.** Nothing assumes that the lap closes. | (a) Lean: `walk_good`, `no_locked_repeat`, `at_return`, `prepare_visible` (table l.193). I read these statements: they are for an arbitrary sequence of in-class picks and any uniform starting colour. | l.63-69 |
| Class table | Class of a cell at the next return, by opening class and number of reads in the lap: not read, unchanged; free and read once, locked to the turn drawn; free and read twice, free; locked and read once, free; locked and read twice cannot happen. | N1 gives no status for the table itself. It reports as Lean-checked that the visible classes of two coupled walks agree (`pose_and_classes`, l.194). `Sync.lean` has `tag_after` (l.32), whose statement, as I read it, is this table. | l.75-81 |
| Sharing a rank | For the k-fold dilation of an aligned word, one and the same uniform rank, applied to the two class lists in ascending order, gives the same poses at the same physical time. Words that are not dilations need lists sorted by turn, or a turn drawn first. A shifted word keeps its initial class under an odd multiplier and becomes free under an even one. | Lean per N1 for the dilation coupling (`dilation_poses`) and for the first-step counterexample `RLLR` / `RRLLLLRR` (`phase_obstruction`); the rest stated. | l.89, l.41, l.195-196 |
| Thm 2(a) | For every word above and every p strictly between 0 and 1: started from the blank board, each lap of the ideal redraw comes to an end, with probability one. | (b) paper in N1, by Harris's non-percolation theorem for the square lattice (l.109-119, l.200). N2 gives another proof and reports it Lean-verified. | l.97 |
| Thm 2(b) | Aligned word, p = 1/2: the expected length of lap m is infinite for m = 1, 3, 5, ... | (b) paper in N1 (parity argument l.123-140, two-lap reset l.142). Lean per N2 (`odd_infinite`). | l.97 |
| Formula | Ordinary ants of `RRRRLLLLLL` and of `RRLLRRLLLL`, each letter repeated k >= 1 times: the number of distinct corner records ever seen is C(k) = 475k - 144 - 6[2 divides k] - 36[3 divides k]. At k = 1: 100 north, 76 east, 79 south, 76 west. | Computer-assisted: two finite coverage runs supply the hypothesis of a theorem of their corner paper, whose appendix gives the count. N1 says no new Lean certificate exists for these two walks. | l.178-184 |

Measured or simulated in N1 (c):

- Two literal redraws of `RRRRLLLLLL` and `RRLLRRLLLL`, 10^6 moves, same rank in turn-sorted class lists: seed 3:
  72,818 laps, 1,222 cells, 399,132 unequal indices, 0 unequal poses; seed 4: 72,670, 1,046, 399,582, 0 (l.152-157).
- All 44 non-constant even-run spellings of length 4, 6, 8 (22 aligned and their one-place rotations): literal
  redraw against a three-class simulation, two streams of 12,000 moves, 88 agreements; the 22 aligned words
  against their doubles and triples in ascending order, 88 agreements (l.159).
- Ordinary ants, 10^9 moves: `RRRRLLLLLL` four-pose fraction 0.134008458, 4,912 cells; `RRLLRRLLLL` 0.134003169,
  4,696 cells; all 193 signatures by return 1,909,260 and 2,930,896 (l.165-168).
- Records at multipliers 1, 2, 3 for either rule: 331 (100, 76, 79, 76), 800 (272, 185, 158, 185), 1,245
  (444, 282, 237, 282); last new record at steps 1,909,246 / 3,818,506 / 5,727,766 for the first rule and
  2,930,886 / 5,861,782 / 8,792,678 for the second (l.172-176).

Conjectured (d): nothing. Left open by name: the mean of the even-numbered laps, the tail of the lap length,
long-run return frequencies (l.144); long-run frequencies of the ordinary ants (l.184).

**(iii) Model terms, and how they map to yours.**

| their term (N1 line) | meaning (my wording) | your term in `docs/mirror.md` |
|---|---|---|
| pose (l.19) | cell together with the heading on arrival | position and heading |
| home (l.19) | the initial **pose**: cell (0,0) facing north | "the start"; a step there is a "return". Not your "home", which is the lower right corner of the starting cell (l.53) |
| lap (l.19) | the stretch between two successive arrivals at home; the move that lands there counts with the stretch it ends | loop (you already equate them, l.362) |
| aligned (l.21) | letters 0 and 1 are equal, 2 and 3, and so on | "letters come in pairs from the first letter on" (l.665); "runs start at even positions" (l.78) |
| shifted (l.21) | the pairs straddle index 0; made aligned by moving the last letter to the front and adding 1 to every colour, so that blank is the uniform colour 1 | "begins one letter into a pair" (l.816); "the other alignment" (l.80, l.871) |
| flags, class (l.25) | for colour i, two bits: whether an odd number of L's, and of R's, stand before place i in the word; colours with the same bits form a class | your classes, from `slow.colour_parities` |
| free class (l.33) | in aligned coordinates the even colours; a redraw shows R with probability p | "a cell of even colour" (l.666); the class "odd for neither" |
| locked R, locked L (l.34-35) | odd colours showing R, resp. L; a redraw cannot change the turn | "a cell of odd colour [shows] the letter its class fixes" (l.668) |
| initial class (l.39) | class of the blank colour: free (aligned) or locked to the first letter (shifted) | no term of yours |
| mirror redraw (l.27) | when a lap first reads one cell of a mirror pair: pick a colour uniformly from the class of that cell's colour, give it to both cells, mark the pair; then move as the plain ant does (only the cell read advances); a marked pair is not redrawn again in that lap; all marks go when the ant lands on home | "mirror redraw", `mirror.c` mode `mirror` (l.202-205) |
| ideal redraw (l.91, l.97) | the same with exactly uniform independent draws, on a grid without an edge | your redraw without the program's generator and the board's edge |
| reduced sampler (l.198) | Lean's finite model: a stream of equally weighted turn "tickets"; a free site takes some colour showing the ticket's turn; a locked site keeps its colour | nearest: your `by_letter` test ("each random number used to pick an R or an L", l.673) |
| revised opening (l.61) | the board as it was when the lap began, with the redraws revealed so far put in, and no increments | no term |
| certificate (l.51) | a bit on every side, equal on paired sides, such that a colour is odd (aligned) exactly when its two entry bits differ | the labelling of sides in your proof (l.84-86) |
| frozen contour (l.49) | the path of successors when every cell's turn is held fixed | strand (l.74) |
| ports, partner M(i) (l.105, l.123) | the places where the mirror line is crossed, by column; M(i) is where the upper path from port i comes back | no term |
| four poses round the south-east corner (l.163) | north at (0,0), east at (1,0), south at (1,-1), west at (0,-1) | "steps on which the ant circles home"; their four-pose fraction = your "share of steps at home" |
| corner record (l.163) | such a pose with the four colours before the move, clockwise from the origin | a "colouring around home, by heading" (`F3` of `mirror.c`) |
| lap signature (l.170) | the two upper opening colours and the ordered entries into those two cells | no term (nearest: the half-loop Opus counted over, l.126) |
| multiplier k, dilation (l.13) | each letter repeated k times | "every letter repeated k times" |

Where their model differs from your program `mirror.c` (mode `mirror`):

1. **Never-read cell.** As in mode `mirror`: it is redrawn within its class like any other cell (so for an
   aligned rule it shows a random letter). There is **no counterpart of mode `walled`** in the three notes or their
   scripts (searched for "wall", "never read", "unread": nothing). Your `walled` mode entered `mirror.c` in commit
   `273eb65` (14:30:59 UTC), nine minutes after the commit they pin.
2. **Mirror image.** The same: the colour drawn goes to both cells, both are marked, only the cell read advances
   (N1 l.27; `mirror.c` l.129-137 at `ed18b385`).
3. **Mirror line.** The same line in other coordinates: theirs is y = -1/2 with north up, (x,y) to (x,-1-y) (l.27);
   yours is (x,y) to (x,1-y) with y downward. Both are the bottom side of the starting cell.
4. **Home.** A pose for them, a corner for you (see the table).
5. **Board.** Theirs has no edge; yours stops within two cells of the edge of a board at most 8,192 wide.
6. **Random numbers.** Theirs are ideal. They note (l.91) that `mirror.c` draws nothing for a class of one colour
   and takes a 64-bit number modulo the class size (a small bias), while your Python reference draws once for every
   fresh pair, a class of one included; so equal seeds need not give equal output from the two programs.
7. **Starting board.** Lean starts from any uniform colour a < n, for an aligned word stored one letter per pair;
   `mirror.c` always starts blank. A shifted rule is, for Lean, the aligned word started at an odd colour; that
   translation is a paper step (N1 l.200; N2 `PROBABILITY.md` l.19).
8. **Lean's reduced sampler** is not the literal one: a locked site keeps its colour instead of redrawing within
   the locked class. Only the poses are claimed equal; they say the colours can tell two rules apart (l.91). N2's
   `physicalLaw` uses a uniform rank within each of the three classes and the literal transition (`draw`,
   `actual`), which is closer to `mirror.c`.

**(iv) What N1 says about slow-ants** (every link pins commit `ed18b385`).

| N1 line | what it says | accurate? |
|---|---|---|
| l.7 | the randomised mirror walk was introduced in slow-ants | yes |
| l.13 (`docs/mirror.md#L326-L444`) | in the 31 December update five pairs of randomised walks took the same steps on common random numbers, each longer rule being its partner with every letter repeated | yes: that range is "Since then" at `ed18b385`; the five pairs are l.429-438 there and `tests/test_mirror.py` l.239-246 |
| l.25 (`slow.py`) | the source may complement a flag everywhere, which leaves the classes as they are | yes (`colour_parities` complements a list of flags that has more than half ones) |
| l.41 (`tests/test_mirror.py`) | the five redraw pairs are all aligned; the shifted pair occurs in a separate, deterministic comparison | yes (`RLLR` occurs only in tests of the plain ant) |
| l.91 (`mirror.py`, `mirror.c`) | Python draws for a class of one, C does not and takes a remainder | yes for both, at `ed18b385` and at HEAD |
| l.95 (`docs/mirror.md#L500-L548`) | a second experiment stopped several balanced redraws at the edge of a large board | yes (the `mirror_escape.py` table; the range begins two lines early) |
| l.148 | a rule with runs of 4 and 6 that is no dilation was a case the update had left untested | yes **at `ed18b385`** (l.442-444 there). Stale against your HEAD: `9bc39d3` (14:39:41 UTC) committed predictions for `RRRRLLLLLL`, `5d77396` (14:55:31) its ant at 10^9 steps, `d46acb0` (15:00:54) the write-up, `cf82934` (16:00:10) the matched-letter test of the pair `RRLLRRLLLL` / `RRRRLLLLLL` |
| l.163 | their four-pose fraction is chosen so as to compare with slow-ants | yes; and their two values are your counts exactly: 134,008,458 and 134,003,169 steps at home of 10^9 (`data/mirror_shares.json`) |
| l.200 | among the things not verified: a conjecture that the plain ant samples the mirror distribution | a fair one-line description of your guess |
| l.204 | the thanks in (i) | yes |

**(v) Limits they state.**

- Scope of Theorem 1: exactly uniform draws; the walk (cell and heading), not the colours (l.91).
- They claim nothing about the mean length of laps 2, 4, ..., about how fast the tail of the lap length falls, or
  about long-run frequencies of return (l.144).
- One quotation (l.144): "The argument does not predict the same behaviour for the ordinary deterministic ant."
- The redraw runs are tests of the code, not estimates of a limit law (l.159).
- The formula C(k) for the ten-letter rules is computer-assisted, with no Lean certificate (l.184).
- They read the closeness of the two ants' fractions after 10^9 moves as settling nothing about the limit (l.184).
- On paper only: rotation into aligned coordinates, uniform-draw probabilities, laws of the infinite process, the
  converse, percolation, infinite mean. Verified in no way: the random number generators, and the conjecture about
  the plain ant (l.200).
- What Lean enumerates is the reduced sampler; each million-move run is one stream of choices (l.198).
- README l.46: their ant runs are finite and decide no limit.

### A.2 N2: "Why every mirror lap closes"

**(i) Title, date, authorship, review.**
Title as above. Byline (l.3): the subtitle calls it a direct proof in a half-plane, done in Lean; TurmiteLean;
31 December 2026; names Liam Welsh as human reviewer. Credits (l.109):

| who | role, as the note states it |
|---|---|
| Claude Code | proposed the argument by last crossings and saturation. |
| Google Gemini | examined that argument; suggested cutting the problem down to one pair of escapes. |
| Codex | developed the induction one row at a time, the transport of parity, and the Lean. |
| Claude Code, Google Gemini | each on its own, reviewed the half-plane argument and a selection of the Lean sources; their reports led to the clarifications of scope and of verification. |
| Liam Welsh (human) | reviewed the paper; approved publication, 31 December 2026 (also README l.45). |
| predecessors | the note says it follows Liam Welsh's TurmiteLean project and slow-ants (`docs/mirror.md` at `ed18b385`). |

`PROBABILITY.md` (l.3) is headed as the Lean proof guide to N1's subject; same date; Liam Welsh's programme.

**(ii) Statements.** Model (l.7-9): a finite word v with both turns; the colour wheel is v with each letter doubled;
any uniform starting colour; redraw as in N1; a free draw is R with probability p = share of R in v.

| # | statement (my wording) | status given | lines |
|---|---|---|---|
| Recurrence | Ideal mirror redraw, any such word, any uniform starting colour (free or locked): with probability one, every time the walk is at home there is a strictly later time at which it is at home again; so the home times are unbounded. | (a) Lean per N2: `recurrence`, `unbounded_returns` (`Recurrence.lean`); `shifted` for locked starts. I read the two statements in `verification/statements.txt`. | l.5, l.97; `PROBABILITY.md` l.13-14, l.41 |
| Infinite mean | Free start, as many L as R in v: for every m >= 0 the expected duration of lap 2m+1 is infinite. The duration is counted as 0 for a lap that never starts and as infinite for one that starts and never ends, so this does not lean on recurrence. | (a) Lean per N2: `odd_infinite` (`Odd.lean`), independent of the recurrence theorem and of any percolation theorem. | l.5, l.99; `PROBABILITY.md` l.15, l.43-51 |
| Half-plane exit | Independent tiles in the upper half-plane, either checkerboard phase: with probability one all ports at once have a finite mate, and this stays so when finitely many tiles are changed in any way. | (a) Lean per N2: `edited_half_plane` (`Escape.lean`), for the law that comes from a finite word. (b) Paper only: the same for an arbitrary real bias 0 < p < 1 (l.9). | l.11, l.87 |
| Steps | stability under finite changes (`shift_mp`, `up_mp`, `graft_mp`, `robust_plane`, `robust_paint`); finitely many upward crossings and a last one (`hit_unique`, `last_cross`, `few`); every upper escape is reached from below (`onto`); no odd gap between escapes (`no_neighbours`, `step_down`, `separated_escapes`, `one_parity`) | (a) Lean per N2 | l.21-23, l.45-47, l.59, l.63-71 |
| Adaptive reads | A walk that itself chooses which pair to draw next still reads an independent field; the frozen field does not change before the next return. | (a) Lean per N2: `Policy.deferred`, `Adaptive.lean`, `Addresses.lean`, `Fields.lean`, `safe_layers`, `follow_upper` | l.91-95; `PROBABILITY.md` l.11, l.25-29 |
| Law classification | N1's Theorem 1 with its converse: the full pose laws are equal exactly for equal bias and equal starting class; the first and the fifth move suffice to read off the parameters. | (a) Lean per N2: `physical_classification` (`Uniform.lean`), `inverse` (`PathLaw.lean`) with `physical_eq`. The Lean statement as I read it: for pair-words v, w with both letters and starting colours a, b, the two laws are equal iff the tags of a and b agree and the shares of R are equal. | `PROBABILITY.md` l.9-10, l.19-23 |

Verification as reported (l.103-107; `verification/README.md`): Lean 4.34.1 with pinned Mathlib; 422 named
declarations audited; Nanoda, a second checker, accepted 31,340 declarations with dependencies; only the axioms
`propext`, `Classical.choice`, `Quot.sound`; the main library does not import the older route that assumes
Harris's theorem; three negative controls. Measured (c): nothing new. Conjectured (d): nothing.

**(iii) Model terms.** Besides N1's: port (l.15) = bottom side of a tile in row 0, by column; mate = the port where
the path comes back out; escape = it never does; mu_0, mu_1 (l.19) = the two checkerboard phases of the
independent field, mu = their sum (mass 2, invariant under shifts); layers (l.91-93) = one independent field per
lap; free / locked start = N1's initial class; `Balanced` = as many L as R; Lean numbers laps from zero.
No term of yours corresponds; the nearest is your sentence that beyond what it has visited the redraw "meets a
random field and no wall" (l.556). Differences from `mirror.c`: as for N1, items 1-8.

**(iv) On slow-ants.** Only l.109 (the note follows slow-ants; link to `docs/mirror.md` at `ed18b385`) and README
l.45 (the paper credits slow-ants as inspiration). It describes none of your claims. Accurate as far as it goes.

**(v) Limits they state.**

- Lean covers the law that comes from a finite word; an arbitrary real p is on paper (l.9).
- The mean of the even-numbered laps is open (l.99); nothing on tail exponents (`PROBABILITY.md` l.51).
- Harris's theorem is not formalised, and the main proof does not use it (README l.18; `PROBABILITY.md` l.35).
- How another program's spelling of a rule maps to their aligned coordinates is a convention of modelling
  (`PROBABILITY.md` l.19).
- The Lean theorems cover neither the Python runs nor any random number generator (`PROBABILITY.md` l.55).
- One quotation (l.107): "It does not establish that the physical model matches any particular simulation."
- The second checker vouches for the proof terms only: not for the model chosen, not for the prose matching the
  statements, not for the export being complete (`verification/README.md` l.43).

### A.3 N3: "What the doubled ant remembers"

**(i) Title, date, authorship, review.**
Title as above. Byline (l.3): the subtitle names its two subjects, reconstruction and exact counting, for even
dilations; TurmiteLean; 31 December 2026; names Liam Welsh as human reviewer. Credits (l.213):

| who | role, as the note states it |
|---|---|
| Codex | developed the manuscript, the proofs and the checks. |
| Claude Code, Google Gemini | each on its own, reviewed the arguments and Draft 1. Four things are credited to their comments: stating the return time explicitly; the version for arbitrary sets; the counterexample with north rows only; the example with half-integer coefficients. |
| Liam Welsh (human) | reviewed Draft 1.2, the independent proof check included; approved publication, 31 December 2026 (also README l.22). |
| predecessors | builds on Liam Welsh's TurmiteLean programme and on questions raised by slow-ants (`docs/mirror.md` at `ed18b385`). |

**(ii) Statements.** Setting (l.23-33): the **ordinary** ant, no redraw. Base word w of even length n >= 2 with even
cyclic runs, constant words of even length included; aligned or shifted; multiplier k = each letter repeated k
times. Cells A=(0,0), B=(1,0), C=(1,-1), D=(0,-1). A record = heading and the four colours before the move, at A
facing north, B east, C south, D west. Window 0 <= t < kT for a completed base return T.

| # | statement (my wording) | status given | lines |
|---|---|---|---|
| Row table | A lap is fixed by a signature (i, j, x, y): opening colours of A and B, and how often the lap enters each. In copy m (0 <= m < k), with p = ki + mx, q = kj + my and (u, v) the entries into A and B before the eastward entry into B, the records are N (p,q,q,p); E (p+u, q+v, q, p); S (p+x, q+y, q, p); W (p+x, q+y, q+y-v, p+x-u), modulo kn. | Taken from the two earlier notes, whose Lean definitions `legal`, `Flags`, `row` it uses; the step from the walk's window to these blocks of rows is (b) paper (l.205). | l.37-59 |
| Thm 1 (decoder) | Know the base word. A set S of valid signatures can be read back from the north and south rows that S generates at k = 2, given without order; given with (finite) multiplicities, so can the histogram of S. From S the records at any k follow. | (a) Lean per N3 (`Companion/Decoder.lean`): one selected row per valid signature; the recovered multiset does not depend on order; recovery of the entry flags; a membership theorem for arbitrary sets. (b) Paper: the step from the physical window; the north-only subtraction. | l.63-90; status l.201, l.205 |
| Consequence | At a completed base return T, the doubled records on [0, 2T) give the signatures on [0, T). | Thm 1 plus the paper step | l.65 |
| North only | With finite multiplicities the north rows are enough. North rows as a *set* can lose information: an `RRLL` example of two catalogue subsets with equal north sets. | (b) paper for the first; (a) Lean for the example (`verification/North.lean`), which concerns subsets of the catalogue, not walks | l.94-96, l.207 |
| Coverage test | For H inside a valid catalogue G: H and G generate the same records at k = 2 only if H = G, so an equal number of records at k = 2 certifies coverage, and with it the counts at every k. Signatures missing at a finite time prove nothing. | (a) Lean per N3 for the statement about inclusion of sets (l.201) | l.100 |
| Thm 2 (four counts) | Let S be a fixed set of valid signatures and C(k) the number of distinct records S generates at multiplier k (one heading, or all four). There are constants a, b, c, d, with 2a, 2b, 2c and d integers, such that C(k) = a k + b + c [2 divides k] + d [3 divides k] for all k >= 1. Likewise for the number of records of a given positive multiplicity under a fixed finite weighting. So C(1), C(2), C(3), C(5) fix C. | (a) Lean per N3: the determinant and denominator argument and the inversion from four values (`Sampling.lean`); the shared samples of the two halves of a diagonal, and the passage from intersection counts to distinct counts and multiplicities (`Counts.lean`). (b) Paper: the west transformation; the geometric reduction to the cases checked. | l.104-148; status l.203-205 |
| South | A signature with a south crossing gives exactly k distinct south rows; 13k for the full `RRLL` catalogue. | status not given separately; it uses the parallel-segments argument of the proof above | l.152 |
| Formulas | `RRRRLLLL`, first 5,000 moves (330 laps, 50 signatures): 132k - 17 - 6[3 divides k]. `RRRRLLLL` taken as a base, all time: 152k - 22 - 6[3 divides k] (the published `RRLL` formula at 2k). `RRLLLL`: 170k - 54 - 2[2 divides k] - 12[3 divides k], i.e. 116, 284, 444, 796 at k = 1, 2, 3, 5. | (c) coverage by computation, then the theorems. One quotation (l.189): "Coverage in this example remains a computational result." | l.166-175, l.189 |

Measured (c): table l.181-187 (base, return T, completed laps, signatures, records at k = 2): `RRLL` 14,512 /
572 / 29 / 130; `RRRRLL` 14,840 / 1,550 / 57 / 296; `RRLLLL` 2,692,196 / 274,069 / 72 / 284; `RRRRLLLLLL` 1,909,260 /
138,425 / 193 / 800; `RRLLRRLLLL` 2,930,896 / 213,670 / 193 / 800; in all five the decoded support is the full legal
catalogue. Direct tests l.193-197: 240 spellings to length 12 (114 shifted), 14 multipliers, 3,360 comparisons of
which 2,400 held out; 378 catalogue histograms. Conjectured (d): nothing.

**(iii) Model terms.** record = your "colouring around home, by heading"; lap = loop; multiplier/dilation = letters
repeated; copy m = the m-th time round a loop (your l.365). Signature, catalogue (the set of legal signatures),
valid signature, window: no terms of yours. Aligned/shifted as in N1; for a shifted word they move the last letter
to the front and add k to every observed colour (l.33). The model is the plain ant, your `mirror.c` mode `ant` on a
grid without an edge. One difference in counting: their window leaves out the landing at kT (l.31).

**(iv) On slow-ants.** Only l.213 (questions raised by slow-ants; link at `ed18b385`) and README l.22. It describes
none of your claims. The counts 130, 296, 284 in its table are those of your l.430-435.

**(v) Limits they state.**

- On paper only: the step from the observation window to blocks of rows, the north-only subtraction, the west
  transformation, the geometric reduction (l.205).
- The short comparisons and the five long replays are numerical (l.205); the runs check code and instances, and the
  general claims rest on the proofs (l.197).
- What Lean's counting theorem takes as input is an abstract list of candidate records and a test for each
  signature (l.203).
- For `RRLLLL` the proof status of the earlier note stands (l.189): there, 284 as an upper bound is in Lean and the
  lower bound is by simulation.
- The two examples with few signatures are subsets of a catalogue; no blank walk is claimed to produce them
  (l.96, l.162).
- Signatures missing at a finite cutoff may still turn up later (l.100).

---

## B. Your statements against their notes

Quotations in the first column are from `docs/mirror.md` at HEAD `6d7717f`. Status words as you listed them.

| # | your statement | what their notes establish | status | suggested replacement, dated 1 January 2027 |
|---|---|---|---|---|
| 1 | l.668-670: "So its walk should be one and the same for all such rules with the same share of R's, whatever their length and arrangement; for the walled redraw the rules must also begin with the same letter." l.848-850: "That the redraw's walk depends only on the share of R's is argued, and tested with matched letters for five pairs of rules, not proved." Condition, l.665: "a rule whose letters come in pairs from the first letter on". | **Mirror redraw:** N1 Theorem 1 (l.39) is your statement as an if-and-only-if, on a board without an edge and with ideal draws: same pose law exactly when same share of R and same initial class. Your condition is their "aligned", which gives the free class; they add the shifted rules (class fixed by the first letter). Lean status: step-by-step coupling under matched free turns (N1 l.194, `coupled`); the statement about laws, with its converse (N2 `PROBABILITY.md` l.9-10, `physical_classification`). The coupling of a rule with its k-fold repeat in ascending order, which is what your five pairs of 31 December tested, is `dilation_poses` (N1 l.89, l.195). **Walled redraw:** not in their notes. Your extra condition (same first letter) looks like their condition for shifted rules but is a different thing. See row 5. | mirror redraw: now proved by them in Lean. Walled redraw: unaffected (not addressed). | "Added on 1 January 2027. For the mirror redraw this is now a theorem, and it is not mine. *What the mirror redraw remembers* (TurmiteLean, 31 December 2026), Theorem 1: on a board without an edge and with exactly uniform draws, the redraws of two all-even rules have the same law of positions and headings from the empty board exactly when the rules have the same share of R's and the same starting class. All rules whose letters come in pairs from the first letter on have the same starting class; a rule that begins one letter into a pair has the class of its first letter. That note reports as checked in Lean that two redraws given the same letters at cells of even colour take the same steps; the Lean proof guide published with their second note, *Why every mirror lap closes*, lists the theorem itself as proved in Lean. By their account Codex developed the proofs and the Lean for Liam Welsh, Claude Code and Google Gemini advised and reviewed, and Liam Welsh reviewed and approved the notes. I have not built the Lean. What is mine is the observation, the matched pairs and the tests. Their theorem is about the redraw as defined, not about this program's random numbers, and not about the walled redraw, which their notes do not mention; for the walled redraw the statement above is still argued and tested, not proved." |
| 2 | l.670-672: "The argument needs one thing that is observed and not proved: that no cell first read at an odd colour is read again in the same loop." Also l.449-451: "That last is observed in the tests and not proved here for the redraw." | N1 Lemma 2 and the remark after it (l.63-69): a cell that opens a lap in a locked class is read at most once in that lap; for every choice within the classes, at every finite time, with no assumption that the lap closes. For your rules (pairs from the first letter) locked = odd colour. Lean per N1: `no_locked_repeat` with `walk_good` (l.193). I read both statements: an arbitrary sequence of in-class picks, any uniform starting colour. | now proved by them in Lean | "Added on 1 January 2027: proved by others. Lemma 2 of *What the mirror redraw remembers* (TurmiteLean): in the mirror redraw a cell whose colour at its first read in a loop is of a class that fixes its letter (an odd colour, for these rules) is not read again in that loop. It holds whatever the redraw draws and at every step, whether or not the loop closes. The note reports it checked in Lean (`no_locked_repeat`). I had only observed it." |
| 3 | l.518-520: "The mirror redraw ... cannot be set beside it for a rule with as many L's as R's, because it walks off the board." l.556-559: "When the rule has as many L's as R's the loops of such a field have no typical size, and one of them carries the redraw away; otherwise they are small". l.618-619: "The rest of it, about loops of every size in a random field, was not tested." | N1 Theorem 2 (l.97), N2 (l.5, l.97-99). (i) On a board without an edge every lap closes with probability one, for every share of R: the redraw is never carried away for good. Lean per N2 (`recurrence`), without percolation theory. (ii) Aligned and half R's: laps 1, 3, 5, ... have infinite expected length; Lean per N2 (`odd_infinite`). That is one precise sense of "no typical size". (iii) For a **shifted** rule with half R's the first lap is four moves and the never-read cells stay locked (N1 l.119): that redraw has a wall, and no infinite mean is claimed for it. All three of your rules that left the board are aligned. (iv) Away from one half they show that laps close and nothing about their size; nothing on even laps, tails or frequencies (N1 l.144). They do not say that a finite board is left with certainty. | partly: "no typical size" supported and, as an infinite mean, proved by them in Lean; "carries the redraw away" contradicted if read as not coming back; "otherwise they are small" unaffected (still untested) | "Added on 1 January 2027. On a board without an edge the mirror redraw is not carried away for good. Two TurmiteLean notes of 31 December, *What the mirror redraw remembers* (Theorem 2) and *Why every mirror lap closes*, show that with probability one it comes back to its start after every loop, for every all-even rule with both letters and whatever the share of R's; the second note reports this proved in Lean. They also show, in Lean by the same report, that for a rule in pairs from the first letter with as many L's as R's the first, third, fifth, ... loop each has infinite expected length. So 'no typical size' was right in that sense, and it fits that every such run here left its board; 'carries the redraw away' was wrong if read as never coming back. They make no claim about the even-numbered loops, about how the lengths are distributed, or about shares of time, and for other shares of R's they show only that the loops close. For a rule with as many L's as R's that begins one letter into a pair (`RLLR`) they argue otherwise: its never-read cells are of a class that fixes their letter, so that redraw has a wall of its own. I ran the redraw for no such rule. 'Walks off the board' above is to be read for the three rules tried, which are all in pairs from the first letter." |
| 4 | l.816-818: "Not tried: rules that begin one letter into a pair (`RLLR`), for which the argument about the redraw does not apply as given; other shares of R's; and any length beyond 10⁹ steps." | N1 Theorem 1 covers them for the mirror redraw: the law of the walk is fixed by the share of R and the first letter; the first lap is always four moves and the fifth move is the first random one (l.85, l.119); an aligned and a shifted rule never share a law (`RLLR` must first turn right, `RRLLLLRR` can turn left, l.41). Lean per N2 (`physical_classification` with an odd starting colour). Tested by them on the 22 shifted spellings of length 4 to 8 (l.159). Addressed by nobody: the *ant* of a shifted rule against a redraw. | for the redraw: now proved by them in Lean. For the ants: unaffected | "Added on 1 January 2027: for the redraw, others have settled it. By Theorem 1 of *What the mirror redraw remembers* the mirror redraw of a rule that begins one letter into a pair has a walk whose law is fixed by the share of R's and the first letter; its first loop is the four steps round home; and no rule in pairs from the first letter has the same walk. Their second note's proof guide lists this as proved in Lean. Still not tried, there or here: the ant of such a rule against its redraw; other shares of R's; any length beyond 10⁹ steps." |
| 5 | l.580-581: "`mirror.c` has a fourth mode, the *walled* redraw: as the mirror redraw, except that a cell that has never been read is left as it is, colour 0, as it is for the ant." | They neither define nor mention it (the commit they pin predates it by nine minutes). Three things in their notes bear on it. Applying them to the walled redraw is **my inference**: it is in none of their notes and nothing machine-checks it. (a) The walled redraw is the mirror redraw with colour 0 picked at never-read pairs, and colour 0 is in the class of colour 0. Lemma 2 and `no_locked_repeat` hold for every in-class pick, so they hold on every path of the walled redraw. (b) `coupled` (`Sync.lean` l.148-151) asks only that the two picks at a free pair show the same letter. For two aligned rules with the same first letter the pick "colour 0" does. So your claim at l.668-670 for the walled redraw follows path by path; equality of laws then needs the same elementary probability step as theirs. (c) For a shifted rule the never-read cells are locked (N1 l.119), so the mirror and the walled redraw have the same walk; and a board that is constant outside finitely many cells has a closed contour through home (N1 l.54), so every loop of a walled redraw closes with certainty. Simulations of mine agree with (a), (b) and the first half of (c): D.3. | unaffected (not addressed) | "Added on 1 January 2027. The TurmiteLean notes of 31 December do not treat the walled redraw. Two of their statements about the mirror redraw allow any choice of colour within a class at each redraw (that no cell first read at an odd colour is read again in the loop, and that two redraws given the same letters at cells of even colour take the same steps), and the walled redraw is the mirror redraw that chooses colour 0 at a cell never read. Read that way they cover it. That reading is mine; it is not in their notes and nothing checks it but the tests here." |
| 6 | l.206-207: "counting measure on Ω is stationary for it. (Stationary, not shown to be the only stationary measure. Opus tried to break this argument and could not.)" l.829: "The sampler's measure is shown to be stationary, not unique." l.260-261: "a loop model in which every closed strand weighs 2: the **4-state Potts model**"; l.282: "I have not checked the derivation or repeated the direct sampling." | Nothing on any of it. They name no stationary law; they prove neither stationarity of the count, nor uniqueness, nor ergodicity, nor that long-run averages exist; Ω, the Potts model and a loop weight are not mentioned. What they do prove about the sampler: its returns are symmetric and certified for every in-class choice (`at_return`, N1 l.63, l.193), which is the "stays inside Ω" step of your l.204-206; it returns infinitely often with probability one (N2); for aligned rules with half R's the odd laps have infinite mean; its walk is a function of p and a field of three classes (N1 l.31-37, l.75-81). The only loop model in their notes is that of independent turns (percolation, N1 l.109-115), used for the field one lap meets. They disclaim frequencies (N1 l.144, l.159). | unaffected (one step of the argument, "stays inside", now proved by them in Lean) | "Added on 1 January 2027: still open. The TurmiteLean notes of 31 December prove that every return of the mirror redraw has a mirror-symmetric board whatever it draws, that it returns to its start infinitely often with probability one, and which rules share a walk. They do not say what its stationary law is, whether the count is the only one, or whether its long-run shares of time exist, and they say that they make no claim about frequencies. The Potts model of this section is not mentioned there and remains unchecked by anyone." |
| 7 | l.30-33: "**Guessed**: that an all-even ant with a run of length 2 spends its time according to the count over mirror-symmetric states ... It is supported by the measurements and not proved." l.824: "That the ant follows the count over mirror-symmetric states is not proved". | Neither proved nor disproved, and set aside in so many words: N1 l.144 (quoted in A.1 v), l.184, l.200; README l.46. They ran two of your ants to 10^9 steps, got your counts to the last digit (0.134008458, 0.134003169) and say that this closeness settles nothing about the limit. One thing changes around the guess: your l.679-680 and l.809-813 derive "the ants' shares depend only on the share of R's" from the guess together with the same property of the redraw. The redraw half is now their theorem; the ant half is still the guess. | unaffected | "Added on 1 January 2027: untouched. The TurmiteLean notes of 31 December are about the redraw and about the colourings an ant shows around home, not about whether the ant spends its time as the redraw does; *What the mirror redraw remembers* says that its argument predicts nothing for the ant and that its Lean checks no such conjecture. Their two ants of ten letters at 10⁹ steps have the shares of time at home in the table above, to the last digit, from a program of their own." |
| 8 | l.357-362 (lap repetition), l.364-368 (colours inside a loop), l.392-396: "Their second note proves that `RRRRRRRRLLLL` shows exactly 296 colourings ... It proves 130 for `RRRRLLLL` and 201 for `RRRRRRLLLLLL` in the same way. For `RRRRLLLLLLLL` it proves at most 284, and 284 is what their simulation and mine reach." | N3 changes none of these and extends them. Repetition: used as it is; N3 says it also covers shifted spellings and constant words of even length (l.23, l.37). Colours: written out for the four cells round home as the row table (l.50-57). Counts: 130, 296, 284 reappear as measured records at k = 2, with full catalogues of 29, 57, 72 signatures (l.181-187). **284:** standing unchanged (l.189): upper bound in Lean (earlier note), equality by computation, now also by decoding the doubled walk; all 72 signatures by base step 2,692,196. **201:** not mentioned in N3. **New:** formulas in k (A.3 ii), the decoder, the four-count theorem, the coverage test at one multiplier. Note: the formulas for `RRRRLL` (167k - 36 - 2[2 divides k] - 12[3 divides k]) and `RRLL` (76k - 21 - [2 divides k] - 6[3 divides k]), and general ones in the numbers of R and L, are in the appendix of the *earlier* corner-counts note, already at the commit your text cites (`57320f7`, l.215-244), and are not in your docs. N1 adds the ten-letter pair: 331 exactly, and C(k) = 475k - 144 - 6[2 divides k] - 36[3 divides k]. | unaffected, and extended | "Added on 1 January 2027. A third note, *What the doubled ant remembers* (TurmiteLean, 31 December; by its own account developed by Codex, reviewed by Claude Code and Google Gemini, and reviewed and approved by Liam Welsh), goes on from these two. It leaves the repetition theorem and the formula for the colours as they were and writes the formula out for the four cells around home. New there: the number of colourings around home of a rule repeated k times is a·k + b + c·[k even] + d·[3 divides k] for every k, so four values fix all of them; and from the colourings the doubled rule shows when heading up and down at home, without their order, one can recover which kinds of loop the shorter rule's ant makes. For `RRLLLL` they give 170k − 54 − 2[k even] − 12[3 divides k], which is the 284 at k = 2. The 284 keeps its standing: at most 284 is proved in Lean, and that all occur rests on a finite computation. The like formulas for `RRRRLL` (167k − 36 − 2[k even] − 12[3 divides k], hence 296) and `RRLL` (76k − 21 − [k even] − 6[3 divides k], hence 130 and 201) were already in the appendix of their second note, which I had read only in part. Their section 7 says which steps are checked in Lean and which are on paper." |
| 9 | anything of theirs that contradicts a number or claim in `docs/mirror.md` or README.md | **No number of yours is contradicted.** Agreements found: six ants at 10^9 steps with identical counts of steps at home, returns and cells read in their `checks/pilot.csv` and your `data/mirror_shares.json` (`RRRRLL` 370,744,126 / 101,948,891 / 1,170; also `RRLLRR`, `RRRRRRLLRRLL`, `RRRRRRRRLLLL`, `RRRRLLLLLL`, `RRLLRRLLLL`); 331 = 100 + 76 + 79 + 76 for `RRLLRRLLLL` (your l.169) and `RRRRLLLLLL` (l.786); 130, 296, 284; last new colouring at step 5,384,378 (l.435). **One claim is contradicted in its wording**, row 3: yours l.557-558 "one of them carries the redraw away" against N1 l.97, by which every lap closes with probability one. **One scope is too wide**, also row 3: yours l.519 and README l.653-656 speak of rules "with as many L's as R's"; N1 l.119 treats the shifted ones apart. **One statement of theirs is stale against your HEAD**, though right at the commit they pin: N1 l.148 on runs of 4 and 6 (A.1 iv). | no contradiction in numbers; one in wording | see row 3. For README l.653-656 the same qualification: "for such rules whose letters come in pairs from the first letter on". |

Lines of README.md that repeat statements of rows 1-8 and would need the same notes: l.616-619 (rows 6, 7), l.629-648
(row 8), l.649-657 (row 3), l.658-672 (rows 3, 5), l.673-676 (row 1), l.696-700 (row 6), l.702-709 (row 7).

A possible credit paragraph for "Since then" (after l.355), in the manner of the earlier one and from their own
statements: "On 31 December the same project published three further notes: *What the mirror redraw remembers*,
*Why every mirror lap closes* and *What the doubled ant remembers*. By their own account Codex developed the
arguments, the Lean proofs and the text of all three, for Liam Welsh, and Claude Code and Google Gemini advised and
reviewed. In the second, Claude Code proposed the argument by last crossings and Google Gemini suggested reducing
it to a single pair of escapes; in the first, Google Gemini suggested the step that carries the infinite mean to
later loops. Liam Welsh reviewed each note and approved it for publication. I read the three notes in full and did
not build the Lean." Their `REUSE.md` asks that reuse of their prose and data (CC BY 4.0) credit Liam Welsh and
TurmiteLean, with a link, the licence and the revision; the revision read here is `9626323`.

---

## C. In their three notes and not yet anywhere in your docs

New theorems.

1. N1 Theorem 1 as an if-and-only-if, shifted rules included, with the three classes (free, locked R, locked L) and
   the "initial class" as the second parameter beside the share of R's (rows 1, 4).
2. N1 Lemma 2: no second read of a locked cell in a loop (row 2); and that every return of the redraw is
   mirror-symmetric and certified for any in-class choice (row 6). Your docs have the first as observed and the
   second as measured ("asymmetric 0") and argued.
3. The redraw's walk as a process on three classes, with the transition table of N1 l.75-81; and the remark that the
   colours, unlike the walk, do tell the rules apart (N1 l.91). In their million-move pair the colours differ on
   about 40% of the moves while every pose agrees.
4. Why your 31 December test of five doubled pairs worked with "a place in the list of a class's colours": in
   ascending order the longer rule's list is the shorter one's with each entry repeated k times (N1 l.89; Lean
   `dilation_poses`). For rules that are not repeats the lists must be sorted by letter, which is your `by_letter`.
5. For a shifted rule an odd number of repeats keeps the starting class and an even number makes it free: `RLLR`
   and `RRLLLLRR` have different redraws, differing at the first move (N1 l.41, l.89).
6. N1 Theorem 2 and N2: every loop of the mirror redraw closes with probability one for every share of R's;
   recurrence at arbitrarily late times; infinite expected length of loops 1, 3, 5, ... for aligned rules with half
   R's (row 3). N2's proof is direct, in a half-plane, stable under finitely many changed cells, and does not use
   Harris's theorem.
7. Shifted rules with half R's: first loop of four moves, never-read cells stay locked, closure without any
   probability (N1 l.119, N2 l.95).
8. N3: the decoder theorem, the coverage test at one multiplier, the four-count theorem with half-integer
   coefficients, and that south rows never collide (exactly k south colourings per kind of loop).

New measurements and exact counts.

9. `RRLLRRLLLL` and `RRRRLLLLLL` each show exactly 331 colourings around home over the whole walk (computer-assisted:
   all 193 signatures by returns 2,930,896 and 1,909,260), the last new one at steps 2,930,886 and 1,909,246; with 2
   and 3 repeats 800 and 1,245; for every k, 475k - 144 - 6[2 divides k] - 36[3 divides k] (N1 l.165-184). Your
   l.129-133 has the 331 of `RRLLRRLLLL` as predicted by Opus and observed. They remark that the first rule shows
   that a run of length 2 is not needed for every counted colouring to occur.
10. `RRLLLL`: 116, 284, 444, 796 at k = 1, 2, 3, 5 and the formula (N3 l.189). `RRRRLLLL` taken as a base:
    152k - 22 - 6[3 divides k] for all time (N3 l.175).
11. The paired redraws of the two ten-letter rules: 10^6 moves, seeds 3 and 4, no unequal pose (N1 l.154-157); the
    44-word comparison (l.159).
12. Nine ants to 10^9 moves from a C++ walker of theirs (`checks/pilot.csv`; only the two ten-letter rows are in the
    paper). Six are rules of your `mirror_shares.py` table and agree with it exactly: an independent repetition of
    those six rows.
13. The scale of the verification they report: 422 declarations, 31,340 with dependencies accepted by a second
    checker, three standard axioms (N2 l.107).

Corrections to you (all in section B): "not proved" in rows 1 and 2 is out of date; "carries the redraw away" and the
scope "as many L's as R's" in row 3; "not tried" for the redraw in row 4; the formulas in k that were already in the
note you cite (row 8). They correct no number of yours.

About your program, said in passing (N1 l.91): `mirror.c` draws nothing for a class of one colour and takes a
remainder of a 64-bit number; `mirror.redraw_walk` draws for every fresh pair. Your docs say neither.

---

## D. Not determined, and what looks wrong or thin

### D.1 Could not determine

1. Whether the Lean compiles and the second checker's run reproduces. I built nothing. What I did: read the
   statements listed at the top, and found each to say what the notes say it says.
2. When the notes were first published, and their earlier text. The clone is shallow: it holds only `57320f7`
   (31 December 11:46:41 UTC; none of the three folders exists there) and `9626323` (18:56:17 UTC; all exist). N2
   and N3 cite N1 at commit `16218515`; N1 and N3 cite the corner-counts and even-dilation notes at `83d4722` and
   `7fc924c`; none of these commits is in the clone. So I cannot say whether N1 changed after it first appeared,
   nor whether their section on `RRRRLLLLLL` / `RRLLRRLLLL` was written before or after your commits of 14:39 to
   16:00 UTC that ran the same two rules. Their text pins your `ed18b385` (14:22:05 UTC) and calls the case
   untested there, which is true of that commit.
3. Their outside references (the arXiv papers for Harris's theorem, loop percolation, Poisson matching): not looked
   up. I used no network.
4. Whether their "certified" board (Lean `Admissible`) is exactly your "allowed by the two parities". I did not read
   the even-dilation definitions. The certificate as N1 describes it (l.51) is the labelling of your proof (l.84-86).
5. Their 10^9-move numbers, the 129,150,720 moves and the 3,360 / 2,400 / 378 comparisons of N3: not rerun. The
   arithmetic of the counts is consistent (240 = 126 aligned + 114 shifted; 3,360 = 240 x 14; 2,400 = 240 x 10;
   378 = 126 x 3).
6. The second half of row 5 (c), that every loop of a walled redraw closes with certainty: an inference from N1 l.54
   that I did not test beyond seeing no run fail to return.

### D.2 Looks wrong, or thinner than it reads

1. **N1 l.11** has the ordinary ants of `RRRRLLLLLL` and `RRLLRRLLLL` part company at turn number three. By my walker
   they make the same turns for eight moves and first differ at move 9, the first move of the third lap, which is
   the third read of the starting cell. As a count of moves the sentence is wrong; it holds only if "turn" means
   lap, or a cell's third read. (Your l.709-710 makes the like statement for another pair in a form that is right:
   I get move 17, the fifth read of the starting cell.)
2. **N1 against N2 on what is in Lean.** N1 section 7 (l.200) still lists the law of the infinite process, the
   converse, the closing of laps and the infinite mean as paper proofs. N2 and its proof guide list all four as
   proved in Lean. Not an error, but crediting from N1 alone would under-state it, and "N1 proves in Lean that the
   laws are equal" would mis-state N1. Cite N2's proof guide, or both, for the Lean status of Theorem 1 as a
   statement about laws and of Theorem 2.
3. **Theorem 2(a) inside N1** rests on Harris's theorem, which they have not formalised (N2 README l.18). The Lean
   proof is N2's and goes another way.
4. **Lean's object is not a program.** Every Lean statement is about an aligned pair-word with a starting colour,
   exactly uniform ranks and a grid without an edge. That `RLLR` on a blank board is the aligned word started at
   colour 1, and that `mirror.c` realises the model, are outside Lean (they say so). Your wording should say "the
   redraw as defined", not "the program".
5. **N3:** the theorems are about sets of valid signatures. The step from an actual walk's window to those rows, the
   west transformation and the geometric reduction are on paper, so "proved in Lean" fits only the parts its
   section 7 lists. That 284 and the ten-letter 331 are exact is computer-assisted, not Lean.
6. N1 gives the Lean files as lying under `project/Redraw` (l.188); in the folder they are under `Redraw/`. The
   README explains that a script assembles the project. Cosmetic.
7. I followed the paper arguments for N1 Lemma 2, the parity argument for the infinite mean (l.123-140), the
   two-lap reset (l.142) and N2 sections 2-5, and found no gap at the level of detail the notes give. That is a
   reading, not a verification.

### D.3 My own checks (pure Python; the scripts were in `/tmp/agents/reader_scratch` and are deleted)

Ordinary ants, own walker:

- `RRRRLLLL`: 330th return at move 5,000; 50 signatures; distinct records in the first 5,000k moves at
  k = 1, 2, 3, 5, 12, 17: 115, 247, 373, 643, 1,561, 2,227. All as N3 l.11-15, l.175.
- `RRRRLLLLLL` and `RRLLRRLLLL`: 331 = 100, 76, 79, 76; last new record at 1,909,246 and 2,930,886; 193 signatures
  in 138,425 and 213,670 laps; with 2 repeats 800 (272, 185, 158, 185), last new at 3,818,506 and 5,861,782; with 3
  repeats 1,245 (444, 282, 237, 282), last new at 5,727,766 and 8,792,678. All as N1 l.165-176.
- `RRLLLL`: 116, 284, 444, 796 at 1, 2, 3, 5 repeats; last new at 2 repeats 5,384,378; 72 signatures in 274,069
  laps. `RRLL`: 55, 130, 201 (last new 28,986 and 43,498), 29 signatures in 572 laps. `RRRRLL`: 131, 296 (last new
  29,676), 57 signatures in 1,550 laps. All as N3 l.181-189 and your l.430-435.
- First differing move of `RRRRLLLLLL` / `RRLLRRLLLL`: 9. Of `RRRRLLRRLL` / `RRRRRRLLLL`: 17.

Redraws, own literal version (uniform within the class; the letter at a free pair taken from a shared stream), 104
all-even words of length 4 to 10 (52 aligned, 52 shifted):

- No cell that opened a loop in a locked class was read twice in it, no cell three times, no asymmetric return:
  mirror redraw 0 of 87,952 second reads, walled redraw 0 of 86,447, over 6,000 steps a word.
- Words with the same share of R's and the same initial class took the same steps on a shared stream of letters:
  27 classes, 77 of 77 comparisons, 4,000 steps (N1 Theorem 1, the "if" direction).
- Shifted words: first loop of four moves in all 52 x 20 runs; mirror and walled redraw took identical steps on
  shared streams for all 52. Aligned words: the two differed for all 52.
- Walled redraw, aligned words with the same share of R's and the same first letter: 18 classes, 34 of 34
  comparisons identical; `RRLL` against `LLRR` differ under the wall and agree without it.
- `RRLL` mirror redraw: share of first loops of four moves 0.5075 over 4,000 seeds (N1 l.142 has one half).

These are simulations and prove nothing.
