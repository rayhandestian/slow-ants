# Blind replication

Before any other agent computed anything, the answers to eight questions were written to
[`data/prereg.json`](../data/prereg.json) (SHA-256
`7ed4e0fd41e5b5bdf440fa363fea9b3d6e8b5eac6a7122fba06a6c3aec517333`, on 14 November
2026; the file's own timestamp is later, from being copied, so the order of events rests
on this account). `python3 prereg.py` recomputes the answers from the stored census and
compares them with the file without rewriting it. A separate Claude instance was then given only the definition of
the ant and the questions, with instructions not to read this repository's code and not
to look anything up. Its simulator and checks are in
[`independent/replication`](../independent/replication).

Every answer matched.

## The questions

| | question | sealed answer | replication |
|---|---|---|---|
| Q1 | `RL`: highway period, drift, onset | 104, (2, 2), 9,977 | same |
| Q2 | `RLRLLRLRLLRL` | 4,970, (7, 25), 25,467,599 | same |
| Q3 | `RLRLRLLRL` | 512, (2, 6), 45,835,336 | same |
| Q4 | `R^k L` for k = 1..11 | 104/9,977 for k = 1; 18/39 for k = 2; 16k + 4 and 24k + 7 for k = 3..11 | same; also holds for k = 12..15 |
| Q5 | `RRRRRRLL`: box of visited cells at 10², …, 10⁹ steps | 4×4, 6×6, 9×10, 12×14, 16×16, 19×20, 22×24, 26×28 | same |
| Q6 | all 235 primitive rules of length 2..8: which have a highway with onset ≤ 10⁷ | 31 rules, each with period, drift and onset | same 31 rules, all values equal |
| Q7 | `RRRRRRRRRLL`: box at 2×10⁸ steps | 20×20 | same |
| Q8 | `RRLRLR` within 2×10⁹ steps | 220, (2, 2), 1,076,356,750 | same |

"Onset" is the smallest step index from which the sequence of (colour read, heading
after the turn) is periodic.

## How the replication was built

From its report, condensed:

- A C simulator on a sparse grid of 64×64 chunks in a hash table, about 10⁸ steps per
  second, checked against a hand simulation of the first 12 steps of `RL`, against a
  deliberately naive Python simulator on 16 rule and step-count combinations, and
  against a second dense-array C program for the bounding boxes.
- Period and onset from the longest periodic tail of the stored trace (a prefix-function
  pass on the reversed trace), confirmed by a second pass that tracks the last step at
  which periodicity broke, and by brute force.
- For each reported highway: no smaller period fits, there is a mismatch one step
  before the onset, the ant ends at least 74,000 cells outside everything visited before
  the onset, and the number of new cells per period is constant.

## What it found that is worth knowing

- **False highways.** At exactly 2×10⁷ steps, fourteen more rules of length ≤ 8 pass a
  bare "at least 50 periods with non-zero drift" test (`RRLRR`, `RLRRRL`, `RLRRRLL`,
  `RLRRRRL`, `RRLRLRR`, `RRLRRRR`, `RLLLRRRL`, `RLRRRLLL`, `RLRRRLLR`, `RLRRRRLL`,
  `RLRRRRRL`, `RRLLRLRR`, `RRRRLRRR`, `RRRRRLRR`). They are ants running along the
  straight edge of a compact blob; the run ends and another starts elsewhere. A detector
  without a "heading away through fresh cells" condition would report 45 highways
  instead of 31. The census in this repository avoids them by requiring the all-time
  maximum radius to more than double during the periodic stretch.
- **`RRL` versus the rules that begin `RRLRRL…`.** They share period 18 and drift (1, 1),
  but the onsets are 39 and 55, because onset is defined on the colours read and the
  longer rules label the same visits with different colours. The value 55 is what the
  formula 24k + 7 gives for k = 2.
- **"Forever" is an inference.** Self-sustaining behaviour rests on thousands to millions
  of observed periods plus the fresh-cell checks, not on a proof.
