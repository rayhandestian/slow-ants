"""Laws of an ant whose letters come in pairs that follow from the turning of its loops: a slow reference,
and a wrapper around the C program `turning`. See docs/attempt.md.

A lap runs from one step that begins in the starting cell with heading up to the next. The mirror line is
the bottom side of the starting row; y grows downward. A right turn counts +1 and a left turn -1.
"""
import json
import pathlib
import subprocess
from fractions import Fraction

import mirror

BIN = pathlib.Path(__file__).parent / "turning"


def pair_letters(rule):
    """The rule's letters, one for each pair. Raises ValueError unless rule[2i] == rule[2i + 1] for all i."""
    if len(rule) % 2 or any(rule[i] != rule[i + 1] for i in range(0, len(rule), 2)):
        raise ValueError(f"the letters of {rule} do not come in pairs from the first letter on")
    return rule[::2]


def sums(rule):
    """s[k] = (right turns) - (left turns) among a cell's first k reads from colour 0, for k = 0 .. len(rule)."""
    out = [0]
    for letter in rule:
        out.append(out[-1] + (1 if letter == "R" else -1))
    return out


def drift(rule):
    """A cell's average turn per read over a whole round of its colours: 2 * (share of R's) - 1."""
    return Fraction(sums(rule)[-1], len(rule))


def most_off(rule):
    """The most that a cell's turns so far can differ from drift * (its reads so far)."""
    d = drift(rule)
    return max(abs(s - d * k) for k, s in enumerate(sums(rule)))


def delta(rule):
    """For a rule in pairs in which every beginning of the pair letters has more of the first letter than of
    the other: the least value, over k >= 1, of (turns towards the first letter, net, among a cell's first k
    reads) / k. None if some beginning does not have more of the first letter."""
    w = pair_letters(rule)
    sign = 1 if w[0] == "R" else -1
    net = 0
    for letter in w:
        net += 1 if letter == w[0] else -1
        if net <= 0:
            return None
    s = sums(rule)
    return min(Fraction(sign * s[k], k) for k in range(1, len(rule) + 1))


def pattern(grid, rule):
    """[c(2,0) odd and turns left] + [c(3,0) odd] + [c(4,0) odd and turns right], mod 2."""
    c2, c3, c4 = grid.get((2, 0), 0), grid.get((3, 0), 0), grid.get((4, 0), 0)
    return ((c2 % 2 and rule[c2] == "L") + c3 % 2 + (c4 % 2 and rule[c4] == "R")) % 2


def lap_facts(rule, steps):
    """A slow reference: for each lap completed within `steps` steps, its `length`, its `path` (x, y, heading
    at the start of each step), its `turns` (1 right, 3 left), its `turning` (rights minus lefts), the number
    of `crossings` of the mirror line downward, the column `down` of the first of them (0 if none), the set of
    `cells` it read, and `z`, the three-cell pattern on the board when the lap ends."""
    n, grid, out = len(rule), {}, []
    for path in mirror.laps(rule, steps):
        turns, cells, crossings, down = [], set(), 0, 0
        for x, y, d in path:
            c = grid.get((x, y), 0)
            turn = 1 if rule[c] == "R" else 3
            grid[(x, y)] = (c + 1) % n
            turns.append(turn)
            cells.add((x, y))
            if y == 0 and (d + turn) % 4 == 2:
                crossings += 1
                if crossings == 1:
                    down = x
        out.append(dict(length=len(path), path=path, turns=turns, turning=sum(1 if t == 1 else -1 for t in turns),
                        crossings=crossings, down=down, cells=cells, z=pattern(grid, rule)))
    return out


def beyond(reads_by_distance):
    """A[r + 1] = reads at distance greater than r, for r = -1, 0, 1, ...; so A[0] is all reads."""
    out, total = [], sum(reads_by_distance)
    for count in reads_by_distance:
        out.append(total)
        total -= count
    return out


def run(rule, checkpoints, side, bound=None):
    """The fast program: one row of counts at the first return at or after each checkpoint (a number of steps).
    `bound`: a Fraction d; the row's `bad_delta` then counts the returns at which 4 * (laps down on the right
    minus laps down on the left) < d * steps. A run that reaches the edge of the board stops, with edge = 1 in
    its last row."""
    d = Fraction(0) if bound is None else Fraction(bound)
    cmd = [str(BIN), rule, ",".join(str(int(c)) for c in checkpoints), str(int(side)), str(d.numerator), str(d.denominator)]
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or f"turning exited with {done.returncode}")
    return [json.loads(line) for line in done.stdout.splitlines() if line.strip()]


def rings_ok(rule, reads_by_distance):
    """The ring inequality of docs/attempt.md for every pair of rings a < b: with B[i] the reads on ring i,
    |2 * share of R's - 1| * (B[a+1] + ... + B[b]) <= 8 * (B[a] + B[b]) + most_off * (cells on rings a+1 .. b).
    Ring i, the cells of the upper half at distance exactly i from the two cells above home, has 4i + 2 cells."""
    d, off = abs(drift(rule)), most_off(rule)
    reads = list(reads_by_distance) + [0]
    for a in range(len(reads)):
        between = cells = 0
        for b in range(a + 1, len(reads)):
            between += reads[b]
            cells += 4 * b + 2
            if d * between > 8 * (reads[a] + reads[b]) + off * cells:
                return False
    return True
