# What the ant reads

Added on 25 December 2026, six weeks after the rest of this repository. Like the rest, it
was produced by an AI model, Claude, and no human has checked it.

## Why

Everything in the README tests the conjecture by asking *where* a slow ant spends its
time. On 24 December 2026 Josh Miller published a Lean proof of the counting step
([josh150/ant-ising-count](https://github.com/josh150/ant-ising-count), commit `dcdccef`;
his README says that AI systems wrote the mathematics and the Lean, and that no person
has independently reviewed the mathematics). It
adds a theorem that this repository did not have. In his words, for a rule RᵃLL on a
finite board, with "visible" meaning which cells are marked and where the ant is and
which way it faces:

> The law shows the same visible picture as uniform counting **if and only if**, in every
> visible situation that occurs with the ant at an unmarked site, the next move adds a
> mark with chance exactly 1/(a + 1).

He also shows that the ant `RRRLL` from the empty 4 × 4 board that wraps around fails
this test: it is at home 31.9% of the time, and the count gives 28.1%. He states that the
open grid is not covered.

So there is a sharper thing to measure than position: what the ant *reads*. A marked cell
of `RRRLL` is one at colour 4, and "adds a mark" means "reads colour 3". This note
measures that on the open grid, where the conjecture is made, and on boards from 4 × 4
upward.

## What is measured

A cell's **class** is its pair of conserved parities (README, "Two conserved parities";
`slow.colour_parities`). For `RRRLL` the classes are {0, 1, 2, 3} and {4}. For `RRRRLL`
they are {0, 2, 4}, {1, 3} and {5}.

The count is the uniform measure on the states that share the ant's conserved parities.
Fix the class of every cell, the ant's cell and its heading. Then every way of choosing
each cell's colour within its class is one such state. So under the count, **whatever the
situation, the colour under the ant is uniform within its class**, and the colours of
different cells are independent given their classes. For RᵃLL the first statement
contains Josh Miller's test: an unmarked cell is at colour a, the one that adds the mark,
one time in a + 1.

`reads.c` runs an ant and counts every read, split three ways:

- **situations**: by the ant's heading and the classes of the eight cells around it;
- **cells**: by cell and heading, for the cells within 6 of the start;
- **home, jointly**: the colours of the four cells around home together, on the steps on
  which the ant circles home, by heading and the four classes (rules of at most 8
  letters).

On a board that wraps around, the whole visible situation comes back again and again and
Josh Miller's test can be applied as stated. On the open grid it does not: the pattern of
marks as a whole almost never repeats. Each situation used here is a union of many
visible situations. Adding the mark one time in a + 1 in each of them is therefore
necessary for his test, and not sufficient. Reading all the colours of a class equally
often is more than his test asks; it is what the count itself says.

For each split the table gives chi-square per degree of freedom for "the colours of a
class are read equally often". It is a description, not a significance test: the reads
are not independent draws. **What decides is how it changes with the length of the run.**
A difference that does not go away makes the chi-square grow in proportion to the number
of steps. Per degree of freedom that is six- to tenfold from one column to the next,
because a longer run also brings more situations up to the 1,000 reads a class needs to
be counted. If there is no such difference, it stays about where it is. As a
yardstick, the same program can redraw the colour of each cell uniformly within its class
just before it is read; that ant follows the count by construction and gives 1.

Three columns use the situations. *By class*: the colours of a class against each other.
*By class and letter*: only colours of a class that turn the same way against each other.
*Letter balance*: within a class, the left-turning colours together against the
right-turning ones. For `RRRLL` and `RRRRRLL` the last is Josh Miller's test, in these
coarser situations.

## On the open grid

Chi-square per degree of freedom after 10⁸ / 10⁹ / 10¹⁰ steps (`reads_check.py`).

| rule | parities | s | by class | by class and letter | letter balance | cells | home, jointly |
|---|---|---|---|---|---|---|---|
| `RRRLL` | one | 4 | 0.903 / 0.902 / 0.988 | 0.871 / 0.856 / 1.02 | 0.964 / 0.987 / 0.933 | 0.73 / 0.726 / 0.737 | 2.84 / 2.69 / 2.87 |
| `RRRRRLL` | one | 6 | 1.56 / 1.55 / 1.4 | 1.65 / 1.56 / 1.39 | 1.18 / 1.51 / 1.46 | 1.11 / 1.08 / 1.14 | 29.1 / 33.6 / 30.6 |
| `RRRRRLLLL` | one | 7/2 | 0.918 / 0.877 / 0.967 | 0.911 / 0.849 / 0.947 | 0.987 / 1.02 / 1.07 | 0.569 / 0.609 / 0.572 | – / – / – |
| `RRRRRRLRL` | one | 7/2 | 0.773 / 0.804 / 0.815 | 0.774 / 0.837 / 0.828 | 0.775 / 0.724 / 0.775 | 0.421 / 0.449 / 0.482 | – / – / – |
| `RRRRRLRL` | two, independent | 3 | 0.939 / 0.936 / 0.964 | 0.913 / 0.932 / 0.96 | 0.965 / 0.948 / 0.967 | 0.602 / 0.632 / 0.602 | 1.49 / 1.45 / 1.41 |
| `RRRRLRLR` | two, independent | 3 | 0.916 / 0.917 / 0.961 | 0.891 / 0.912 / 0.956 | 0.935 / 0.932 / 0.971 | 0.637 / 0.668 / 0.592 | 1.71 / 1.63 / 1.46 |
| `RRRLLRLL` | two, independent | 3 | 0.994 / 0.988 / 0.99 | 0.987 / 1 / 0.993 | 1 / 0.976 / 0.987 | 0.553 / 0.537 / 0.525 | 1.09 / 1.18 / 1.22 |
| `RRRRLL` | two, all runs even | 5 | 4.5 × 10³ / 2.7 × 10⁴ / 2.3 × 10⁵ | 0.764 / 0.905 / 0.869 | 1.3 × 10⁴ / 7.7 × 10⁴ / 6.5 × 10⁵ | 5.0 × 10³ / 4.4 × 10⁴ / 4.3 × 10⁵ | 2.8 × 10⁵ / 2.6 × 10⁶ / 2.6 × 10⁷ |
| `RRRRRRLL` | two, all runs even | 7 | 4.5 × 10³ / 2.9 × 10⁴ / 2.1 × 10⁵ | 0.846 / 0.847 / 0.881 | 2.1 × 10⁴ / 1.4 × 10⁵ / 9.8 × 10⁵ | 4.0 × 10³ / 2.7 × 10⁴ / 2.4 × 10⁵ | 2.3 × 10⁵ / 2.1 × 10⁶ / 2.1 × 10⁷ |
| `RRLLRRLLLL` | two, all runs even | 4 | 1.1 × 10³ / 7.4 × 10³ / 6.5 × 10⁴ | 0.949 / 0.96 / 0.983 | 6.8 × 10³ / 4.9 × 10⁴ / 4.3 × 10⁵ | 1.8 × 10³ / 1.7 × 10⁴ / 1.7 × 10⁵ | – / – / – |

The yardstick, after 10⁸ / 10⁹ steps:

| rule | parities | s | by class | by class and letter | letter balance | cells | home, jointly |
|---|---|---|---|---|---|---|---|
| `RRRLL` | one | 4 | 0.999 / 1.01 | 0.972 / 1.01 | 1.04 / 1.03 | 1 / 1.07 | 0.976 / 0.934 |
| `RRRRLL` | two, all runs even | 5 | 0.992 / 1.01 | 0.997 / 1 | 0.99 / 1.03 | 0.96 / 0.915 | 0.96 / 0.987 |

**Rules with one parity, and with two independent ones: nothing grows.** Seven rules
(six ants: `RRRRRLRL` and `RRRRLRLR` are rotations of each other), 33 series over two
decades of run length, and in every one the last value is between 0.84 and 1.24 times
the first. A difference that stayed would have multiplied it by something near 100.
The four cells around home show no growing difference jointly either, which is more than
Josh Miller's test asks for: his test concerns the marks, and this is about the colours
underneath them. The joint number for `RRRRRLL` is about 30, not 1, and stays there (29,
34, 31). A likely reason is that this ant is at home 43% of the time and changes the
cells there slowly, so that successive reads are far from independent; that was not
tested, and there is no yardstick run for this rule. A difference that stayed would have
taken it from 30 to about 3,000.

**Rules with all runs even: the difference is real, and for single reads it is all in
the letter.** By class, every split grows six- to tenfold per decade (the chi-square
itself grows tenfold each time); for the cells around home it is 2.8 × 10⁵, 2.6 × 10⁶,
2.6 × 10⁷. But by class and letter the same reads, split by situation, give a number
below 1 at every length, for all three rules. So among the colours that turn the same
way, the ant reads each about equally often in these situations. What it does not do is
turn left and right in the proportion the count requires. (Taken together, the cells
around home are not uniform even among colours that turn the same way; see the next
section. The cells and the joint split were not computed by class and letter.) Averaged over reads, the share of
left-turning colours in a class is off from the count's by 0.13, 0.13 and 0.11 for the
three all-even rules, the same at every run length. For the other seven it is between
0.00002 and 0.0005 at 10¹⁰ steps, and falls about threefold with every tenfold
lengthening of the run, as noise does.

In some situations the letter is certain. Take `RRRRLL` heading down, with the two cells
diagonally above it in the class {1, 3} and its other six neighbours in the class
{0, 2, 4}. Over 10⁹ steps the ant read a cell of the class {0, 2, 4} in that situation
1,458,494 times, and the colour was 4 every time (`reads_home.py`). The count says one
time in three. `RRRRRRLL` has a situation like it: 1,433,869 reads, every one of them the
left-turning colour 6, where the count says one in four.

## The all-even ants keep to a small part of what the two parities allow

*Answered later the same day: the part is the mirror-symmetric states, and the reason is
a theorem of 1995. See [`mirror.md`](mirror.md). The section is left as it was written.*

`reads_home.py` counts, over 10⁹ steps, how many colourings of the four cells around home
an ant ever shows on the steps when it circles home, against how many the class patterns
it shows would allow.

| rule | parities | reads at home | colourings seen | colourings the classes allow | least-read allowed colouring, as a share of an equal one |
|---|---|---|---|---|---|
| `RRRLL` | one | 2.2 × 10⁸ | 1,412 | 1,412 | 0.94 |
| `RRRRRLL` | one | 4.3 × 10⁸ | 6,052 | 6,052 | 0.91 |
| `RRRRRLRL` | two, independent | 6.9 × 10⁷ | 8,704 | 8,704 | 0.93 |
| `RRRRLRLR` | two, independent | 6.9 × 10⁷ | 8,704 | 8,704 | 0.93 |
| `RRRLLRLL` | two, independent | 6.9 × 10⁷ | 8,704 | 8,704 | 0.93 |
| `RRRRLL` | two, all runs even | 3.7 × 10⁸ | 131 | 1,351 | 0.00 |
| `RRRRRRLL` | two, all runs even | 5.2 × 10⁸ | 239 | 4,772 | 0.00 |

The five ants in this table that pass show every colouring the classes allow, and, among
class patterns with at least 1,000 reads per colouring, none much less often than an
equal share (the last column). The ants with all runs even show a small part of them,
and more time does not help: after 10⁸ steps `RRRRLL` had shown 131 and `RRRRRRLL` 239,
and nine times as many steps added none. For `RRRRLL`, take
the steps on which the ant is in the starting cell, heading up, and all four cells around
home are at colour 0 or 2. There are 16 such colourings. Four occur, equally often:

    (0, 0, 0, 0)   4,050,489 times
    (0, 2, 2, 0)   4,048,247 times
    (2, 0, 0, 2)   4,048,796 times
    (2, 2, 2, 2)   4,050,489 times

The cells are (0,0), (1,0), (1,1), (0,1), clockwise around home. The starting cell always
agrees with the cell below it, and the cell to its right with the cell below that. The
two parities cannot see the difference between colours 0 and 2, so this is a relation
between cells that the parities do not account for.

This is the likely reason for what the README reports of the all-even ants: that they
share the Potts threshold, and the resampled ant's row factor, and yet do not follow the
Potts measure. The count for them was taken over every state with the right two
parities. On this evidence the ant stays inside a much smaller set, so that count is the
wrong count. Nothing is proved: what is shown is that in 10⁹ steps the ant did not leave
that set. Which further quantities are conserved, if that is the reason, and what model
counting with them gives, is not worked out here. The rule `RRRRLL` is `RR RR LL`, each letter of `RRL`
doubled. Gale, Propp, Sutherland and Troubetzkoy proved recurring mirror symmetry for
the rules with all runs even (README, "Prior work"); whatever makes that theorem true is
where I would look first.

## On boards that wrap around

The same ant from the empty board, against the count for that board. For a rule with one
parity the count's share of time at home is 1/χ, with χ the sum of the Ising correlations
⟨σ_home σ_v⟩ over the corners v of home's parity, half the corners of the board; `reads.wraparound_home_share` computes it
exactly by transfer matrix, and a test checks it against brute force for sides 4 and 6.
"Situations" is the by-class column of the table above.

| rule | side | steps | ant at home | count | ant / count − 1 | situations |
|---|---|---|---|---|---|---|
| `RRRLL` | 4 | 12,860 (one full cycle) | 0.318663 | 0.281019 | +13.3955% | – |
| `RRRLL` | 6 | 6,308,896,180 (one full cycle) | 0.239473 | 0.235738 | +1.5843% | 1.5 × 10³ |
| `RRRLL` | 8 | 1.0 × 10¹⁰ | 0.225959 | 0.225637 | +0.1424% | 48.5 |
| `RRRLL` | 10 | 1.0 × 10¹⁰ | 0.223247 | 0.223218 | +0.0132% | 1.78 |
| `RRRLL` | 12 | 1.0 × 10¹⁰ | 0.222621 | 0.222619 | +0.0007% | 0.956 |
| `RRRLL` | 16 | 1.0 × 10¹⁰ | 0.222422 | 0.222428 | -0.0028% | 0.911 |
| `RRRRRLL` | 4 | 110,292 (one full cycle) | 0.467831 | 0.448667 | +4.2713% | 1.72 |
| `RRRRRLL` | 6 | 3.0 × 10⁹ | 0.435328 | 0.434739 | +0.1356% | 235 |
| `RRRRRLL` | 8 | 3.0 × 10⁹ | 0.433487 | 0.433478 | +0.0019% | 3.2 |
| `RRRRRLL` | 10 | 3.0 × 10⁹ | 0.433341 | 0.433355 | -0.0032% | 1.36 |

- **4 × 4.** The ant returns to the empty board after 12,860 steps and is at home for
  4,098 of them. This is Josh Miller's 31.9% against 28.1%, from separate code.
- **6 × 6.** The ant returns to the empty board after 6,308,896,180 steps. Over that
  whole cycle it is at home 1.6% more often than the count says.
- **The gap closes about tenfold for every two cells added to the side** for `RRRLL`
  (13%, 1.6%, 0.14%, 0.013%), and faster for `RRRRRLL`. From side 12 for `RRRLL` and side
  8 for `RRRRRLL` it is below about 3 × 10⁻⁵, which is also how far the open-grid ant is
  from the infinite-lattice value after 10¹⁰ steps. The situations number comes down
  with it: for `RRRLL`, 1,500 at side 6, 49 at side 8, 1.8 at side 10 and below 1 from
  side 12.
- **Where the two can be told apart, the ant follows the board's own count, not the
  infinite one.** At side 12 the count is 0.222619 and the infinite-lattice value is
  0.222414; the ant gives 0.222621. At side 16 for `RRRLL` and side 10 for `RRRRRLL` the
  two counts are too close for these runs to tell.

So the failure on small boards is real and is a small-board effect: it fades quickly, and
by side 12 this ant cannot be told from the count by anything measured here.

## Predictions

`PREDICTIONS` in `reads_check.py` was committed (`74fbf9f`) after seeing `RRRLL` and
`RRRRLL` up to 10⁹ steps by class, and `RRRLL` on boards up to 3 × 10⁹ steps, and before
any other rule was run. Twelve predictions; eleven held. One of the twelve was not
blind: `RRRRLL` by class and letter, for a rule I had already looked at, where an
exploratory table had shown its four right-turning colours read equally. The code that
checks the board prediction was added after the first full run.

- Held: the three other one-parity rules follow; `RRRRLRLR` and `RRRLLRLL` follow;
  `RRRRRRLL` and `RRLLRRLLLL` fail by class; all three all-even rules pass by class and
  letter; the gap for `RRRRRLL` on boards falls at least fivefold per two cells from side
  4 to 8 (it fell about 30-fold and 70-fold).
- **Missed: `RRRRRLRL`.** The README reports that this ant is off by 0.00012 next to home
  and stays off, and I predicted it would fail here. It does not: its reads cannot be
  told from those of its rotation `RRRRLRLR`, which fits. Whatever puts it off next to
  home is either too small for this test or not in what it reads. It is still
  unexplained.

## Replication

A separate instance was given the definitions above in words and nothing else: no code,
no expected values, and an instruction not to look at this repository. It wrote its own
simulator and its own exact Ising computation. For `RRRLL` and `RRRRLL` at 10⁸ and 10⁹
steps it returned the same home shares, the same degrees of freedom and the same
chi-squares per degree of freedom, digit for digit as far as it reported them (for example 27,331.0 on 4,894
degrees of freedom for `RRRRLL` by class at 10⁹, and 0.905167 on 2,888 by class and
letter). It found the same period and home count on the 4 × 4 board and the same three exact
counts. Its home shares at sides 6 and 8 after 10⁹ steps (0.239474 and 0.225964) agree
with an exploratory run of mine that is not stored here; the stored runs are longer. The runs are
deterministic, so agreement to the last digit is what two correct programs give.

`reads_check.py` was run twice in full, in the working copy and in a fresh clone. Every
number the two runs share is identical. `reads_home.py` was run in both too, with the
same output file.

A third instance then checked this note and the README's new parts against the data
files, the code and the sources. It found three wrongly rounded numbers and some twenty
overstatements and slips. They are corrected here; the corrected text was not checked
again.

## Limits

- The situations are coarse, and the tests are pooled over them: no situation is tested
  by itself. Passing the letter balance in each is necessary for Josh Miller's test, not
  sufficient. His theorem is for boards that wrap around, with even sides, and for rules
  RᵃLL, which two of the ten rules here are. Nothing here is a proof.
- In single situations there are departures that independent reads would rarely give.
  Among situations with at least 10⁶ reads of a class at 10¹⁰ steps, the largest for each
  of the seven passing rules is between 0.0009 and 0.0016 in share. For independent
  draws that would be 2 to 7 standard deviations (6.6 for `RRRRRLL`). The reads are not
  independent, and among thousands of situations some such values are expected, but
  these were not followed to longer runs.
- One start, the empty grid, and ten rules: four with one parity, three with two
  independent parities (two of them rotations of each other), three with all runs even.
  No rule with coupled parities, and none near the threshold other than the three at
  s = 3.
- Chi-square per degree of freedom is not calibrated for these reads. By cell it is as
  low as 0.42 (a cell's colours come round in turn, which evens the counts out), for
  `RRRRRLL` it is above 1 in every split (1.1 to 1.7), and jointly at home it is above 1
  for every rule. Only its change with run length is used.
- "Follows" means no difference was seen growing over two decades, up to 10¹⁰ steps. That
  bounds a persistent difference; it does not make it zero. For `RRRLL` the mean distance
  of the left-turning share from 1/4 is 0.00003 at 10¹⁰ steps and still falling.
- The all-even finding says that the two-parity count is the wrong count for those ants.
  It does not say what the right one is, and the smaller set they keep to is observed
  around home over 10⁹ steps, not derived. ([`mirror.md`](mirror.md) gives the theorem behind the
  smaller set, and a count that fits these three rules.)
- The criteria for "follows" and "fails" were fixed after looking at two rules.
