"""Slow ants: the gate ratio s, the conjectured falloff factor, and the measurements that test it."""
import re

import numpy as np

from antlib import visits


NEAR = (3, 12)      # rows, counted from the busiest one, over which the factor is fitted
FAR = (8, 17)       # a second window, to show how much the choice matters


def profiles(arr):
    """Total visits per row going up and down from the busiest row, and per column going left and
    right from the busiest column. Element 0 of each is the busiest row or column itself."""
    out = {}
    for sums, names in ((arr.sum(1).astype(float), ("up", "down")), (arr.sum(0).astype(float), ("left", "right"))):
        k = int(sums.argmax())
        out[names[0]] = sums[:k + 1][::-1]
        out[names[1]] = sums[k:]
    return out


def window_factor(totals, first=NEAR[0], last=NEAR[1], floor=1e3):
    """The factor by which totals fall per row: a straight-line fit of log(total) against row number
    over rows first..last, each row weighted by its total, rows with a total below `floor` left out.
    NaN if fewer than three rows qualify.

    Why a fixed window near the busiest row and not every row with enough visits: an ant that
    wandered before settling leaves a roughly fixed number of visits in far rows. They never go
    away, they pass any absolute floor once the run is long, and they flatten the far profile."""
    totals = np.asarray(totals, dtype=float)
    r = np.arange(first, min(last, len(totals) - 1) + 1)
    r = r[totals[r] >= floor] if len(r) else r
    if len(r) < 3:
        return float("nan")
    w = totals[r]
    y = np.log(totals[r])
    rm, ym = np.average(r, weights=w), np.average(y, weights=w)
    slope = np.sum(w * (r - rm) * (y - ym)) / np.sum(w * (r - rm) ** 2)
    return float(np.exp(-slope))


def side_factors(arr, first=NEAR[0], last=NEAR[1], floor=1e3):
    """window_factor for the four directions: {'up', 'down', 'left', 'right'}."""
    return {k: window_factor(t, first, last, floor) for k, t in profiles(arr).items()}


def measure(rule, steps, lg=11):
    """Run an ant and measure how fast its visits fall with distance.

    rows: mean of the up and down factors over the NEAR window; cols: the same for left and right;
    rows_far, cols_far: the same over the FAR window (NaN where too few rows hold enough visits);
    sides: the four NEAR factors; box: width and height of the visited region."""
    arr, _, _ = visits(rule, steps, lg)
    near, far = side_factors(arr), side_factors(arr, *FAR)
    return dict(rows=(near["up"] + near["down"]) / 2, cols=(near["left"] + near["right"]) / 2,
                rows_far=(far["up"] + far["down"]) / 2, cols_far=(far["left"] + far["right"]) / 2,
                sides=near, box=[int(arr.shape[1]), int(arr.shape[0])])


def letter_runs(rule, letter):
    """Cyclic run lengths of one letter."""
    if letter not in rule:
        return []
    if set(rule) == {letter}:
        return [len(rule)]
    k = next(i for i in range(len(rule)) if rule[i] != rule[i - 1])
    s = rule[k:] + rule[:k]
    return [len(m.group()) for m in re.finditer(letter + "+", s)]


def all_runs_even(rule):
    """Every run of equal letters has even length when the rule is read cyclically."""
    return all(r % 2 == 0 for r in letter_runs(rule, "R") + letter_runs(rule, "L"))


def gate_ratio_of(rule, letter):
    """The gate ratio when `letter` is the open letter: the larger of its two pairings, as an exact
    Fraction, or None if the letter does not occur an even, positive number of times short of all."""
    from fractions import Fraction
    n = len(rule)
    pos = [i for i, ch in enumerate(rule) if ch == letter]
    b = len(pos)
    if b == 0 or b % 2 or b == n:
        return None
    best = None
    for shift in (0, 1):
        inside = sum((pos[(shift + k + 1) % b] - pos[(shift + k) % b] - 1) % n for k in range(0, b, 2))
        outside = (n - b) - inside
        s = Fraction(outside + b // 2, inside + b // 2)
        if best is None or s > best:
            best = s
    return best


def gate_ratio(rule):
    """s: near-side knocks per far-side knock that a gate receives in one cycle.

    Pick an 'open' letter that occurs an even number of times and pair its consecutive occurrences
    cyclically as (out, back). With b open letters, I other letters enclosed inside pairs and O
    outside, s = (O + b/2) / (I + b/2). The value returned is the largest over both letters and
    both pairings, as an exact Fraction, or None if neither letter occurs an even number of times."""
    both = [s for s in (gate_ratio_of(rule, "L"), gate_ratio_of(rule, "R")) if s is not None]
    return max(both) if both else None



def colour_parities(rule):
    """For each colour c, a pair (L-odd, R-odd) of 0/1 flags, for the letters whose parity is conserved.

    A letter that occurs an even number of times in the rule gives every cell a parity that only an
    actual turn of that kind changes: whether that letter occurs an odd number of times among the
    first c letters, c being the cell's colour. Which of the two parities is called 'odd' is a
    convention (it is the choice of pairing in the gate ratio); here it is the one held by fewer
    colours, and the one just defined on a tie. A letter that occurs an odd number of times, or
    that is the only letter, has no conserved parity and its flag is always 0."""
    n = len(rule)
    flags = {}
    for ch in "LR":
        k = rule.count(ch)
        bits = [rule[:c].count(ch) % 2 if k % 2 == 0 and 0 < k < n else 0 for c in range(n)]
        if 2 * sum(bits) > n:
            bits = [1 - b for b in bits]
        flags[ch] = bits
    return list(zip(flags["L"], flags["R"]))


def parity_classes(rule):
    """keep: the letters with a conserved parity ('', 'L', 'R' or 'LR'); and the number of colours that
    are odd for neither of them (n00), for L only (nL), for R only (nR), for both (nLR)."""
    n = len(rule)
    keep = "".join(ch for ch in "LR" if rule.count(ch) % 2 == 0 and 0 < rule.count(ch) < n)
    par = colour_parities(rule)
    return dict(keep=keep, n00=par.count((0, 0)), nL=par.count((1, 0)), nR=par.count((0, 1)), nLR=par.count((1, 1)))


def parity_kind(rule):
    """'no parity', 'one parity', or with two: 'two parities, all runs even' (the class weights are
    those of a four-state Potts model), 'two parities, independent' (the weights factorise into two
    Ising models, which happens exactly when one letter's gate ratio is 1) or 'two parities,
    coupled' (a symmetric Ashkin-Teller model beyond its Potts point)."""
    p = parity_classes(rule)
    if len(p["keep"]) < 2:
        return "one parity" if p["keep"] else "no parity"
    if p["nLR"] == 0 and p["n00"] == p["nL"] + p["nR"]:
        return "two parities, all runs even"
    if p["nL"] * p["nR"] == p["n00"] * p["nLR"]:
        return "two parities, independent"
    return "two parities, coupled"


THRESHOLD = 1 + 2 ** 0.5


def even_row_fit(s):
    """Fitted, NOT exact: row factor for rules whose runs are all even. Good to about 0.1% for
    s >= 4.33, 0.2 to 0.5% off at s = 4 and 0.65 to 0.94% off at s = 11/3."""
    return (1 + ((float(s) - 1) ** 2 - 3) ** 0.5) / 2


def vertex_laps(arr, x0, y0):
    """Solve N(cell) = A_u + A_w for 'laps' A on the lattice of vertices the ant circles.

    Each cell joins two diagonally opposite corner vertices of one checkerboard colour; that colour
    is chosen as the one for which the alternating sums around the *other* colour's vertices vanish.
    Laps are pinned to zero on vertices all of whose cells are unvisited. Returns (dict vertex->laps,
    worst relative misfit of the cell equations, max alternating-sum violation relative to peak)."""
    P = np.pad(arr.astype(np.float64), 3)
    X0, Y0 = x0 - 3, y0 - 3
    S = P[:-1, :-1] - P[:-1, 1:] + P[1:, 1:] - P[1:, :-1]
    yy, xx = np.mgrid[0:S.shape[0], 0:S.shape[1]]
    par = (xx + X0 + yy + Y0) % 2
    viol = [np.abs(S[par == p]).max() for p in (0, 1)]
    white = int(np.argmin(viol))
    black = 1 - white
    H, W = P.shape
    cells, verts = [], set()
    for i in range(H):
        for j in range(W):
            bl = [(vy, vx) for vy, vx in ((i - 1, j - 1), (i - 1, j), (i, j - 1), (i, j))
                  if (vx + X0 + vy + Y0) % 2 == black]
            cells.append((bl[0], bl[1], P[i, j]))
            verts.update(bl)
    verts = sorted(verts)
    idx = {v: k for k, v in enumerate(verts)}
    touched = set()
    for u, w, c in cells:
        if c > 0:
            touched.update((u, w))
    rows, rhs = [], []
    for u, w, c in cells:
        r = np.zeros(len(verts)); r[idx[u]] = 1; r[idx[w]] = 1
        rows.append(r); rhs.append(c)
    for v in verts:
        if v not in touched:
            r = np.zeros(len(verts)); r[idx[v]] = 1
            rows.append(r); rhs.append(0.0)
    M, b = np.array(rows), np.array(rhs)
    sol, *_ = np.linalg.lstsq(M, b, rcond=None)
    misfit = np.abs(M @ sol - b).max() / b.max()
    return {v: sol[idx[v]] for v in verts}, float(misfit), float(min(viol) / P.max())
