"""The count over mirror-symmetric states, computed exactly and without sampling. See docs/mirror.md,
"The count these ants follow", and docs/attempt/count-report.md for the derivation.

Setting. A rule u = w_0 w_0 w_1 w_1 ... w_{m-1} w_{m-1} over {R, L} (letters in pairs, n = 2m colours,
w_0 = R), with a pairs showing R and b = m - a pairs showing L. Conventions are those of mirror.c:
heading 0 = up = y - 1, 1 = right, 2 = down, 3 = left; y grows downward; the ant starts in (0, 0) heading
up; the mirror image of (x, y) is (x, 1 - y); a "home step" is a step that begins at (0, 0) heading up,
(1, 0) heading right, (1, 1) heading down or (0, 1) heading left; a "return" is a step that begins at
(0, 0) heading up.

The closed system. Half-box B = {x0 <= x <= x1, -D+1 <= y <= 0}, Lambda = B and its mirror image. Cells
outside Lambda are frozen: they always act as one letter (R unless stated) and never change.

Four independent ways to the same integers, for a box Lambda:

  brute()      the ant itself, over every mirror-symmetric colouring of Lambda            (n^|B| states)
  tilings()    every tiling of B by the two Truchet tiles, with strands traced            (2^|B| tilings)
  spin_box()   a transfer matrix for the local model of two-valued heights on the corners (2^(D+2) states
               per column), exact integers
  strip()      the same model on a strip that is infinite in x (floating point; count_exact.c for large D)

Corners. Corner (i, j) is the lower right corner of cell (i, j). It is an R-corner if i + j is even (home is
(0, 0)) and an L-corner otherwise. A cell showing R has its two arcs round its two R-corners; a cell showing
L, round its two L-corners. The cell (x, y) has corners UL = (x-1, y-1), UR = (x, y-1), LL = (x-1, y),
LR = (x, y); if x + y is even its R-corners are UL and LR, otherwise UR and LL.
"""
import itertools
import json
import math
import pathlib
import subprocess
import sys
import time
from fractions import Fraction

import numpy as np

ROOT = pathlib.Path(__file__).parent
DX = (0, 1, 0, -1)
DY = (-1, 0, 1, 0)
HOME_POSES = ((0, 0, 0), (1, 0, 1), (1, 1, 2), (0, 1, 3))


# ----------------------------------------------------------------------------------------------------------
# rules
# ----------------------------------------------------------------------------------------------------------

def rule_pairs(rule):
    """(a, b): the number of pair-indices showing R and showing L, for a rule whose letters come in pairs."""
    n = len(rule)
    if n % 2 or any(rule[2 * k] != rule[2 * k + 1] for k in range(n // 2)) or set(rule) - set("RL"):
        raise ValueError(f"{rule}: letters must come in pairs from the first letter on")
    a = sum(rule[2 * k] == "R" for k in range(n // 2))
    return a, n // 2 - a


def colour_class(rule, c):
    """0 for an even colour, 2 for an odd colour that shows R, 1 for an odd colour that shows L (the digits
    of mirror.classes_string)."""
    return 0 if c % 2 == 0 else (2 if rule[c] == "R" else 1)


# ----------------------------------------------------------------------------------------------------------
# the closed system and the ant in it
# ----------------------------------------------------------------------------------------------------------

class Box:
    """Half-box B = {x0..x1} x {0, -1, .., -D+1} and Lambda = B with its mirror image; frozen cells outside."""

    def __init__(self, x0, x1, D, frozen="R"):
        if not (x0 <= 0 and x1 >= 1 and D >= 1 and frozen in ("R", "L")):
            raise ValueError("need x0 <= 0, x1 >= 1, D >= 1")
        self.x0, self.x1, self.D, self.frozen = x0, x1, D, frozen
        self.upper = [(x, y) for y in range(0, -D, -1) for x in range(x0, x1 + 1)]
        self.nb = len(self.upper)
        self.cells = self.upper + [(x, 1 - y) for x, y in self.upper]      # index i + nb is the mirror of i
        self.index = {cell: i for i, cell in enumerate(self.cells)}
        self.home = self.index[(0, 0)]
        fturn = 1 if frozen == "R" else 3
        # nxt[c][d]: leaving cell c with heading d, the next cell of Lambda, the heading on arrival and the
        # number of frozen cells passed on the way
        self.nxt = []
        self.max_frozen = 0
        for (x, y) in self.cells:
            row = []
            for d in range(4):
                px, py, pd, k = x + DX[d], y + DY[d], d, 0
                while (px, py) not in self.index:
                    pd = (pd + fturn) % 4
                    px, py, k = px + DX[pd], py + DY[pd], k + 1
                    if k > 3:
                        raise AssertionError("the frozen exterior did not hand the ant back within three steps")
                self.max_frozen = max(self.max_frozen, k)
                row.append((self.index[(px, py)], pd, k))
            self.nxt.append(row)
        self.is_home = [[(x, y, d) in HOME_POSES for d in range(4)] for (x, y) in self.cells]

    def name(self):
        return f"x{self.x0}..{self.x1},D{self.D}" + ("" if self.frozen == "R" else ",frozenL")

    # -- one loop of the ant -------------------------------------------------------------------------------
    def loop(self, rule, g):
        """Run the ant from (0, 0) heading up until its next step would begin there with heading up. g, the
        colours of the cells of Lambda (list, changed in place). Returns (steps, home steps)."""
        n = len(rule)
        turn = [1 if ch == "R" else 3 for ch in rule]
        nxt, is_home = self.nxt, self.is_home
        c, d, steps, home = self.home, 0, 0, 0
        while True:
            home += is_home[c][d]
            col = g[c]
            g[c] = col + 1 if col + 1 < n else 0
            c, d, k = nxt[c][(d + turn[col]) & 3]
            steps += 1 + k
            if c == self.home and d == 0:
                return steps, home

    def unloop(self, rule, g):
        """The inverse of loop(): run the ant backwards from (0, 0) heading up to its previous return."""
        n = len(rule)
        turn = [1 if ch == "R" else 3 for ch in rule]
        fturn = 1 if self.frozen == "R" else 3
        x, y, d = 0, 0, 0
        while True:
            px, py = x - DX[d], y - DY[d]
            if (px, py) in self.index:
                i = self.index[(px, py)]
                g[i] = (g[i] - 1) % n
                d = (d - turn[g[i]]) % 4
            else:
                d = (d - fturn) % 4
            x, y = px, py
            if (x, y, d) == (0, 0, 0):
                return

    def decode(self, rule, k):
        """The k-th mirror-symmetric colouring of Lambda (base-n digits over the cells of B, first cell first)."""
        n, out = len(rule), []
        for _ in range(self.nb):
            out.append(k % n)
            k //= n
        return out + out

    def encode(self, rule, g):
        n, k = len(rule), 0
        for c in reversed(g[:self.nb]):
            k = k * n + c
        return k

    # -- the certificate by side labels (docs/mirror.md, proof of the theorem) ----------------------------
    def certified(self, rule, g):
        """Is there a labelling of the sides by 0 and 1, constant along every strand, such that a cell's colour
        is odd exactly when its two strands have different labels? Frozen cells constrain nothing. Arc
        2c + (d >> 1) is the passage through cell c entered with heading d."""
        parent = list(range(2 * len(self.cells)))
        par = [0] * len(parent)

        def find(i):
            p = 0
            path = []
            while parent[i] != i:
                path.append(i)
                p ^= par[i]
                i = parent[i]
            q = p
            for j in path:                      # path compression with parities
                parent[j], par[j], q = i, q, q ^ par[j]
            return i, p

        def union(i, j, rel):
            (ri, pi), (rj, pj) = find(i), find(j)
            if ri == rj:
                return (pi ^ pj) == rel
            parent[ri], par[ri] = rj, pi ^ pj ^ rel
            return True

        for c, (x, y) in enumerate(self.cells):
            ds = (0, 2) if (x + y) % 2 == 0 else (1, 3)
            t = 1 if rule[g[c]] == "R" else 3
            for d in ds:
                c2, d2, _ = self.nxt[c][(d + t) & 3]
                if not union(2 * c + (d >> 1), 2 * c2 + (d2 >> 1), 0):
                    return False
            if not union(2 * c, 2 * c + 1, g[c] & 1):
                return False
        return True


def charges(box, rule, upper):
    """The charges of a class pattern on the upper half: for every corner (i, j) with x0-1 <= i <= x1 and
    -D <= j <= -1, the parity of the number of cells of B round it that are odd for the *other* letter (odd
    and showing L round an R-corner, odd and showing R round an L-corner). An L-corner with a frozen R cell
    next to it belongs to the one outer face, whose total charge is fixed by the others, and is given 0 here
    (and likewise an R-corner next to a frozen L cell). The ant conserves these charges from return to return."""
    cls = {cell: colour_class(rule, upper[i]) for i, cell in enumerate(box.upper)}
    other = 1 if box.frozen == "R" else 2
    out = []
    for i in range(box.x0 - 1, box.x1 + 1):
        for j in range(-1, -box.D - 1, -1):
            inside = [c for c in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)) if c in cls]
            want = 1 if (i + j) % 2 == 0 else 2
            if want == other or len(inside) == 4:
                out.append(sum(cls[c] == want for c in inside) % 2)
            else:
                out.append(0)
    return tuple(out)


def brute(box, rule, collect=False):
    """Every mirror-symmetric colouring of Lambda, with the ant itself. Two sets are found:

      dynamic    the symmetric colourings whose whole cycle under the loop map F consists of symmetric colourings;
      certified  those with the certificate by side labels (Box.certified).

    Returns a dict: symmetric (the number of symmetric colourings), image_symmetric (how many have a symmetric
    image), dynamic, certified (the sizes of the two sets), certified_in_dynamic, certified_is_blank_sector
    (the certified colourings are exactly those with all charges 0), invariant (F maps the certified set onto
    itself, and F^-1 F is the identity where tried), charges_conserved (F never changes the charges of a
    symmetric colouring with a symmetric image), sum_steps and sum_home over the certified set, the same two
    sums over the dynamic set, by_tiling {letters of B: number of certified colourings}, max_frozen (the
    longest stay outside Lambda, in steps). With collect, also the sorted lists `members` (certified) and
    `dynamic_members`."""
    n, nb = len(rule), box.nb
    N = n ** nb
    nxt = [-1] * N
    steps = [0] * N
    home = [0] * N
    cert = bytearray(N)
    blank = bytearray(N)
    conserved = True
    for k in range(N):
        g = box.decode(rule, k)
        q = charges(box, rule, g)
        cert[k] = box.certified(rule, g)
        blank[k] = not any(q)
        steps[k], home[k] = box.loop(rule, g)
        if g[:nb] == g[nb:]:
            nxt[k] = box.encode(rule, g)
            conserved = conserved and charges(box, rule, g) == q
            if k % 97 == 0:                                   # the inverse really is the inverse
                box.unloop(rule, g)
                assert g == box.decode(rule, k)
    # on a cycle of symmetric colourings: follow F until a colouring already settled
    state = bytearray(N)                                      # 0 unknown, 1 on such a cycle, 2 not
    for k in range(N):
        if state[k]:
            continue
        path, j = [], k
        while j != -1 and state[j] == 0:
            state[j] = 3                                      # on the current path
            path.append(j)
            j = nxt[j]
        good = 1 if (j != -1 and (state[j] == 1 or state[j] == 3)) else 2   # F is one-to-one, so a path that
        for i in path:                                                    # meets itself is a cycle through k
            state[i] = good
    dyn = [k for k in range(N) if state[k] == 1]
    members = [k for k in range(N) if cert[k]]
    by_tiling = {}
    for k in members:
        g = box.decode(rule, k)
        key = "".join(rule[c] for c in g[:nb])
        by_tiling[key] = by_tiling.get(key, 0) + 1
    out = dict(symmetric=N, image_symmetric=sum(1 for j in nxt if j != -1), dynamic=len(dyn), certified=len(members),
               certified_in_dynamic=all(state[k] == 1 for k in members),
               certified_is_blank_sector=cert == blank,
               invariant=sorted(nxt[k] for k in members) == members,
               charges_conserved=conserved,
               sum_steps=sum(steps[k] for k in members), sum_home=sum(home[k] for k in members),
               dynamic_sum_steps=sum(steps[k] for k in dyn), dynamic_sum_home=sum(home[k] for k in dyn),
               by_tiling=by_tiling, max_frozen=box.max_frozen)
    if collect:
        out["members"], out["dynamic_members"] = members, dyn
    return out


def class_fibres(box, rule, members):
    """Is the set `members` (indices of symmetric colourings) a union of whole class patterns? Returns
    (number of class patterns met, True if each of them is contained whole)."""
    n, nb = len(rule), box.nb
    size = {q: sum(colour_class(rule, c) == q for c in range(n)) for q in (0, 1, 2)}
    count = {}
    for k in members:
        key = tuple(colour_class(rule, c) for c in box.decode(rule, k)[:nb])
        count[key] = count.get(key, 0) + 1
    whole = all(v == math.prod(size[q] for q in key) for key, v in count.items())
    return len(count), whole


def home_colourings(box, rule, members):
    """The distinct colourings of the four cells round home on the steps that circle it, by heading, over
    every colouring in `members` and every step of its loop (the F3 table of mirror.c)."""
    n = len(rule)
    turn = [1 if ch == "R" else 3 for ch in rule]
    four = [box.index[(x, y)] for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
    seen = [set() for _ in range(4)]
    for k in members:
        g = box.decode(rule, k)
        c, d = box.home, 0
        while True:
            if box.is_home[c][d]:
                seen[d].add(tuple(g[i] for i in four))
            col = g[c]
            g[c] = (col + 1) % n
            c, d, _ = box.nxt[c][(d + turn[col]) & 3]
            if c == box.home and d == 0:
                break
    return [len(s) for s in seen]


# ----------------------------------------------------------------------------------------------------------
# the loop model: tilings of the half-box and their strands
# ----------------------------------------------------------------------------------------------------------

def strands(box, letters):
    """The strands of a tiling in the half-plane y <= 0. letters: {cell of B: 'R' or 'L'}; every other cell
    shows the frozen letter. Returns (loops, chords): the number of closed strands that pass through B and do
    not meet the mirror line, and the list of chords that pass through B, each (start x, end x, cells passed,
    set of poses), a pose (x, y, d) being a cell and the heading on arrival."""
    letter = lambda x, y: letters.get((x, y), box.frozen)
    seen = set()
    chords = []
    # a chord starts upward through the mirror line into an even cell (x, 0); one frozen column each side
    # is as far as a chord that touches B can start
    for x in range(box.x0 - 2, box.x1 + 3):
        if x % 2:
            continue
        pose, poses = (x, 0, 0), []
        while pose[1] <= 0:
            poses.append(pose)
            px, py, d = pose
            d = (d + (1 if letter(px, py) == "R" else 3)) % 4
            pose = (px + DX[d], py + DY[d], d)
        if any((px, py) in letters for px, py, _ in poses):
            chords.append((x, pose[0], len(poses), set(poses)))
            seen.update(poses)
    loops = 0
    for (x, y) in box.upper:
        for d in ((0, 2) if (x + y) % 2 == 0 else (1, 3)):
            if (x, y, d) in seen:
                continue
            loops += 1
            pose = (x, y, d)
            while pose not in seen:
                assert pose[1] <= 0
                seen.add(pose)
                px, py, d2 = pose
                d2 = (d2 + (1 if letter(px, py) == "R" else 3)) % 4
                pose = (px + DX[d2], py + DY[d2], d2)
    return loops, chords


def tilings(box, a, b):
    """Sum over the 2^|B| tilings of B. The weight of a tiling is a^(R tiles) b^(L tiles) 2^(closed loops)
    2^(chords - 1), which is the number of colourings in Omega that show it. Returns omega (the sum of the
    weights), sum_steps and sum_home (weighted by the length of the home chord's loop and its home steps),
    by_tiling {letters: weight}, chords (their number, the same for every tiling)."""
    omega = sum_steps = sum_home = 0
    by_tiling, nchords = {}, set()
    for word in itertools.product("RL", repeat=box.nb):
        letters = dict(zip(box.upper, word))
        loops, chords = strands(box, letters)
        nchords.add(len(chords))
        w = a ** word.count("R") * b ** word.count("L") * 2 ** (loops + len(chords) - 1)
        (hc,) = [c for c in chords if c[0] == 0]
        steps = 2 * hc[2]
        home = 1 + 2 * ((1, 0, 1) in hc[3]) + (hc[1] == 1)
        omega += w
        sum_steps += w * steps
        sum_home += w * home
        by_tiling["".join(word)] = w
    assert len(nchords) == 1
    return dict(omega=omega, sum_steps=sum_steps, sum_home=sum_home, by_tiling=by_tiling, chords=nchords.pop())


# ----------------------------------------------------------------------------------------------------------
# the local model: heights on the corners, and its transfer matrix
# ----------------------------------------------------------------------------------------------------------

def cell_tensor(even, wE, wOR, wOL):
    """W[UL][UR][LL][LR], the weight of a cell given the heights (0 or 1) on its four corners. With dR the sum
    of the heights on its two R-corners and dL on its two L-corners (mod 2): wE if both are 0 (an even colour,
    either letter), wOR if only dR is 1 (an odd colour showing R), wOL if only dL is 1 (odd, showing L), and 0
    if both are 1 (no colour)."""
    W = [[[[0, 0], [0, 0]], [[0, 0], [0, 0]]], [[[0, 0], [0, 0]], [[0, 0], [0, 0]]]]
    for UL, UR, LL, LR in itertools.product((0, 1), repeat=4):
        dR, dL = (UL ^ LR, UR ^ LL) if even else (UR ^ LL, UL ^ LR)
        W[UL][UR][LL][LR] = (wE, wOR, wOL, 0)[dR + 2 * dL]
    return W


def swap_lr(W):
    """The tensor read from the right: W'[UL][UR][LL][LR] = W[UR][UL][LR][LL]."""
    return [[[[W[UR][UL][LR][LL] for LR in (0, 1)] for LL in (0, 1)] for UR in (0, 1)] for UL in (0, 1)]


def step_column(psi, tensors):
    """Carry a vector over one column of cells. psi has one axis for each corner of a column, top-down in
    y: axis k is the corner in row j = -k. tensors[k] is the tensor of the cell with rows -k-1 and -k of
    corners, k = 0..M-1. For a step to the right psi lives on the column of corners to the left of the cells;
    for a step to the left, pass tensors through swap_lr. Works for float and for object (exact) arrays."""
    M = psi.ndim - 1
    cur = np.stack([psi, psi])                                  # axes (t_0, s_0, s_1, .., s_M)
    for k in range(M):                                          # axes (t_0..t_k, s_k, s_k+1, .., s_M)
        W = tensors[k]
        shape = cur.shape
        A = cur.reshape((2 ** k, 2, 2, 2, -1))                  # (.., t_k, s_k, s_k+1, ..)
        Bn = np.zeros_like(A)                                   # (.., t_k, t_k+1, s_k+1, ..)
        for t, l, d, u in itertools.product((0, 1), repeat=4):
            w = W[d][u][l][t]                                   # UL = s_k+1, UR = t_k+1, LL = s_k, LR = t_k
            if w:
                Bn[:, t, u, d, :] += w * A[:, t, l, d, :]
        cur = Bn.reshape(shape)
    return cur.sum(axis=-1)


def corner_mask(M, fixed):
    """An array over the corners of a column (axis k = row -k) that is 1 where every row k in `fixed` holds
    the value fixed[k], else 0."""
    mask = np.ones((2,) * (M + 1), dtype=object)
    for k, v in fixed.items():
        idx = [slice(None)] * (M + 1)
        idx[k] = 1 - v
        mask[tuple(idx)] = 0
    return mask


def sign_axis(M, k):
    """(-1)^(height in row -k), as an array over the corners of a column."""
    shape = [1] * (M + 1)
    shape[k] = 2
    return np.array([1, -1], dtype=object).reshape(shape)


class SpinBox:
    """The height model on a box with its frozen margin. Heights live on the corners (i, j), x0-2 <= i <= x1+1,
    -D-1 <= j <= 0; the outer ring (i = x0-2, i = x1+1, j = -D-1) is held at 0 and everything else is summed,
    the corners on the mirror line included. Cells of B weigh a+b, a, b, 0 for dR, dL = 00, 10, 01, 11; a
    frozen cell weighs 1 if the heights on the two corners of the other letter agree and 0 if not. The sum of
    the weights is twice the number of colourings in Omega (one for each of the two labellings of a parity
    pattern). exact=True: Python integers. exact=False: floating point with the weights divided by a+b, for
    boxes too large for integers to be quick; then only ratios (h, r) mean anything."""

    def __init__(self, box, a, b, exact=True):
        self.box, self.a, self.b, self.exact = box, a, b, exact
        self.M = box.D + 1                                       # corner rows 0..-M
        fr = (1, 1, 0) if box.frozen == "R" else (1, 0, 1)
        inside_w = (a + b, a, b) if exact else (1.0, a / (a + b), b / (a + b))
        self.cols = list(range(box.x0 - 1, box.x1 + 2))          # columns of cells, margins included
        self.tensors, self.tensors_left = {}, {}
        for x in self.cols:
            ts = []
            for k in range(self.M):
                inside = box.x0 <= x <= box.x1 and k < box.D
                ts.append(cell_tensor((x - k) % 2 == 0, *(inside_w if inside else fr)))
            self.tensors[x] = ts
            self.tensors_left[x] = [swap_lr(W) for W in ts]
        cast = (lambda arr: arr) if exact else (lambda arr: arr.astype(np.float64))
        self.ring = cast(corner_mask(self.M, {self.M: 0}))       # the top row of the ring
        self.end = cast(corner_mask(self.M, {k: 0 for k in range(self.M + 1)}))
        self.sign = [cast(sign_axis(self.M, k)) for k in range(self.M + 1)]

    @staticmethod
    def _toggle(signs):
        toggled = set()
        for corner in signs:
            toggled ^= {corner}
        return toggled

    def sweep(self, signs=()):
        """The sum over heights of the weights times (-1)^(sum of the heights on the corners in `signs`)."""
        toggled = self._toggle(signs)
        for (i, j) in toggled:
            assert self.cols[0] <= i <= self.cols[-1] and 0 <= -j <= self.M, "sign outside the lattice"
        psi = self.end.copy()                                    # column x0-2: all zero
        for x in self.cols:
            psi = step_column(psi, self.tensors[x]) * self.ring
            for (i, j) in toggled:
                if i == x:
                    psi = psi * self.sign[-j]
        return (psi * self.end).sum()

    def vectors(self, signs=()):
        """left[i]: everything to the left of the column i of corners, with the signs on the columns up to and
        including i; right[i]: everything to its right, with the signs on the columns beyond i. For every i the
        sum of left[i] * right[i] is sweep(signs)."""
        toggled = self._toggle(signs)
        left, right = {}, {}
        psi = self.end.copy()
        for x in self.cols:
            psi = step_column(psi, self.tensors[x]) * self.ring
            for (i, j) in toggled:
                if i == x:
                    psi = psi * self.sign[-j]
            left[x] = psi
        phi = self.end.copy()
        right[self.cols[-1]] = phi
        for x in reversed(self.cols[1:]):
            for (i, j) in toggled:
                if i == x:
                    phi = phi * self.sign[-j]
            phi = step_column(phi, self.tensors_left[x]) * self.ring
            right[x - 1] = phi
        return left, right

    def totals(self):
        """omega, sum_steps, sum_home for the box (exact integers if exact), from two-point functions of the
        heights: two sides lie on one strand with probability <s s'>, s = (-1)^(heights on the two ends of the
        side); a loop is four steps for every vertical side on its upper half. Also `sides`: for each column i
        of corners, the list over rows k of the sum of the weights with e0 and the vertical side between the
        corners (i, -k) and (i, -k-1) on one strand."""
        box, M = self.box, self.M
        Z = self.sweep()
        g = self.sweep([(-1, 0), (0, -1)])                       # e0 and the side between (0,0) and (1,0)
        m1 = self.sweep([(-1, 0), (1, 0)])                       # e0 and the mirror side below (1, 0)
        signs = {(-1, 0), (0, 0)}                                # e0 lies between the corners (-1,0) and (0,0)
        right = {self.cols[-1]: self.end.copy()}                 # as in vectors(), but only one side is kept
        for x in reversed(self.cols[1:]):
            phi = right[x]
            for (i, j) in signs:
                if i == x:
                    phi = phi * self.sign[-j]
            right[x - 1] = step_column(phi, self.tensors_left[x]) * self.ring
        sides, tot = {}, 0
        psi = self.end.copy()
        for x in self.cols:
            psi = step_column(psi, self.tensors[x]) * self.ring
            for (i, j) in signs:
                if i == x:
                    psi = psi * self.sign[-j]
            if box.x0 - 1 <= x <= box.x1:
                w = psi * right[x]
                sides[x] = [(w * self.sign[k] * self.sign[k + 1]).sum() for k in range(M)]
                tot += sum(sides[x])
            del right[x]
        if self.exact:
            assert Z % 2 == 0 and (Z + 2 * g + m1) % 2 == 0
            return dict(omega=Z // 2, sum_steps=2 * tot, sum_home=(Z + 2 * g + m1) // 2, sides=sides)
        return dict(omega=Z / 2, sum_steps=2 * tot, sum_home=(Z + 2 * g + m1) / 2, sides=sides)

    def totals_slow(self):
        """The same with one sweep for every side (a check of vectors())."""
        box, M = self.box, self.M
        e0 = [(-1, 0), (0, 0)]
        tot = sum(self.sweep(e0 + [(i, -k), (i, -k - 1)]) for i in range(box.x0 - 1, box.x1 + 1) for k in range(M))
        Z = self.sweep()
        return dict(omega=Z // 2, sum_steps=2 * tot,
                    sum_home=(Z + 2 * self.sweep([(-1, 0), (0, -1)]) + self.sweep([(-1, 0), (1, 0)])) // 2)

    def h_r(self):
        """(h, r) of the box: exact Fractions if exact, floats otherwise."""
        t = self.totals()
        if self.exact:
            return Fraction(t["sum_home"], t["sum_steps"]), Fraction(t["omega"], t["sum_steps"])
        return float(t["sum_home"] / t["sum_steps"]), float(t["omega"] / t["sum_steps"])


def heights_brute(box, a, b):
    """The sum over heights done one configuration at a time (no transfer matrix): returns the same dict as
    SpinBox.totals(). For very small boxes only."""
    corners = [(i, j) for i in range(box.x0 - 1, box.x1 + 1) for j in range(0, -box.D - 1, -1)]
    cells = [(x, -k) for x in range(box.x0 - 1, box.x1 + 2) for k in range(box.D + 1)]
    fr = (1, 1, 0) if box.frozen == "R" else (1, 0, 1)
    tens = {(x, y): cell_tensor((x + y) % 2 == 0, *((a + b, a, b) if (x, y) in box.index and y <= 0 else fr))
            for x, y in cells}
    sides = [((i, -k), (i, -k - 1)) for i in range(box.x0 - 1, box.x1 + 1) for k in range(box.D + 1)]
    Z = G = M1 = tot = 0
    for values in itertools.product((0, 1), repeat=len(corners)):
        H = dict(zip(corners, values))
        h = lambda i, j: H.get((i, j), 0)
        w = 1
        for (x, y) in cells:
            w *= tens[(x, y)][h(x - 1, y - 1)][h(x, y - 1)][h(x - 1, y)][h(x, y)]
            if not w:
                break
        if not w:
            continue
        s = lambda *cs: -1 if sum(h(*c) for c in cs) % 2 else 1
        Z += w
        G += w * s((-1, 0), (0, -1))
        M1 += w * s((-1, 0), (1, 0))
        tot += w * sum(s((-1, 0), (0, 0), p, q) for p, q in sides)
    return dict(omega=Z // 2, sum_steps=2 * tot, sum_home=(Z + 2 * G + M1) // 2)


# ----------------------------------------------------------------------------------------------------------
# the mirror redraw's loop chain in the closed system
# ----------------------------------------------------------------------------------------------------------

def redraw_row(box, rule, k, lengths=False):
    """One loop of the mirror redraw (mirror.c, mode "mirror") from the k-th symmetric colouring, in the closed
    system: before a cell's first read since the return, its colour is redrawn uniformly within its class and
    its mirror image is given the same colour. Returns {index of the symmetric colouring at the next return, or
    -1 for an asymmetric one: probability}, exact, and the largest number of redraws on a path; with
    lengths=True also the expected number of steps and of home steps of the loop (exact)."""
    n, nb = len(rule), box.nb
    turn = [1 if ch == "R" else 3 for ch in rule]
    members = {q: [c for c in range(n) if colour_class(rule, c) == q] for q in (0, 1, 2)}
    out, deepest, mean_steps, mean_home = {}, 0, Fraction(0), Fraction(0)
    stack = [(box.decode(rule, k), box.home, 0, frozenset(), Fraction(1), 0, 0)]
    while stack:
        g, c, d, stamped, p, steps, home = stack.pop()
        if c == box.home and d == 0 and steps:
            key = box.encode(rule, g) if g[:nb] == g[nb:] else -1
            out[key] = out.get(key, 0) + p
            deepest = max(deepest, len(stamped) // 2)
            mean_steps += p * steps
            mean_home += p * home
            continue
        m = c + nb if c < nb else c - nb
        if c not in stamped:
            mine = members[colour_class(rule, g[c])]
            options = mine if len(mine) > 1 else [None]         # mirror.c redraws only if the class has a choice
            stamped = stamped | {c, m}
        else:
            options = [None]
        for col in options:
            h = list(g)
            if col is not None:
                h[c] = h[m] = col
            col = h[c]
            h[c] = (col + 1) % n
            c2, d2, frozen_steps = box.nxt[c][(d + turn[col]) & 3]
            stack.append((h, c2, d2, stamped, p / len(options), steps + 1 + frozen_steps, home + box.is_home[c][d]))
    return (out, deepest, mean_steps, mean_home) if lengths else (out, deepest)


def redraw_chain(box, rule, members):
    """The transition matrix of the loop chain on `members`, as {from: {to: probability}}, and what is asked of
    it: every row stays in the set; every column sums to 1 (so the uniform measure is stationary); the number
    of closed communicating classes (1: the stationary measure is unique); and the expected steps and home
    steps of a redrawn loop, summed over `members` (to be compared with the ant's own sums: equal means that
    under the uniform measure the redraw has the h and r of the count)."""
    inside = set(members)
    rows, sum_steps, sum_home = {}, Fraction(0), Fraction(0)
    for k in members:
        rows[k], _, steps, home = redraw_row(box, rule, k, lengths=True)
        sum_steps += steps
        sum_home += home
    stays = all(set(row) <= inside for row in rows.values())
    col = {k: Fraction(0) for k in members}
    for row in rows.values():
        for j, p in row.items():
            if j in col:
                col[j] += p
    stationary = stays and all(v == 1 for v in col.values())
    # communicating classes by Tarjan's algorithm (iterative)
    index, low, on, order, comp, counter = {}, {}, set(), [], {}, [0]
    for root in members:
        if root in index:
            continue
        work = [(root, iter(rows[root]))]
        index[root] = low[root] = counter[0]
        counter[0] += 1
        order.append(root)
        on.add(root)
        while work:
            v, it = work[-1]
            for w in it:
                if w not in inside:
                    continue
                if w not in index:
                    index[w] = low[w] = counter[0]
                    counter[0] += 1
                    order.append(w)
                    on.add(w)
                    work.append((w, iter(rows[w])))
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[v])
                if low[v] == index[v]:
                    while True:
                        w = order.pop()
                        on.discard(w)
                        comp[w] = v
                        if w == v:
                            break
    closed = {comp[k] for k in members} - {comp[k] for k in members for j in rows[k] if j in inside and comp[j] != comp[k]}
    return dict(states=len(members), stays=stays, stationary=stationary, column_sums_min=str(min(col.values())),
                column_sums_max=str(max(col.values())), classes=len(set(comp.values())), closed_classes=len(closed),
                redraw_sum_steps=str(sum_steps), redraw_sum_home=str(sum_home))


# ----------------------------------------------------------------------------------------------------------
# the strip that is infinite in x: the same model with the heights on the mirror line held at 0
# ----------------------------------------------------------------------------------------------------------
#
# With the heights on the mirror line held at 0 every chord carries label 0 and every closed loop a free
# label, so the tilings have the same weights as before (the number of chords is fixed) and
# <(-1)^(heights on the two ends of a side)> is the probability that the side lies on a chord. On a strip
# that is invariant under x -> x + 2 the mean length of the home chord is the mean total length of chords per
# chord, which makes every quantity needed a one-point function:
#
#   E[steps in a loop] = 4 * sum over the vertical sides v on two neighbouring columns of corners of <s_v>
#   E[home steps]      = 1 + 2 P(X) + P(Y)
#   P(X) = rho P(cell (0,0) even) + P(cell (0,0) odd and showing R) / rho     (the home chord leaves (0,0) to the right)
#   P(Y) = Z[height 1 at home, 0 elsewhere on the line] / Z                   (the home chord ends below (1,0))

def strip_masks(D, top):
    """For the two parities of a column of corners: 1 where the corner on the mirror line (axis 0) is 0 and the
    top corner (axis D), if it is of the kind the frozen letter holds fixed, is 0. top = 'R': frozen cells
    show R, which holds the L-corners of the top row at 0 and leaves its R-corners free; 'L': the reverse;
    'F': no frozen cells, every top corner free (not an ant's world: a second way to cut the half-plane off)."""
    out = {}
    for p in (0, 1):
        fixed = {0: 0}
        top_is_R = (p - D) % 2 == 0
        if top != "F" and (top == "R") != top_is_R:
            fixed[D] = 0
        out[p] = corner_mask(D, fixed)
    return out


def strip(D, rho, top="R", tol=1e-15, maxit=5000, dtype=np.float64):
    """h and r under the count on the strip of depth D, infinite in x, with frozen cells showing `top` above it.
    Power iteration for the dominant eigenvectors of the two-column transfer matrix, to the right and to the
    left. Returns a dict; `iterations` and `residual` say how the iteration ended."""
    rho = dtype(rho)
    one = dtype(1)
    T = {p: [cell_tensor((p - k) % 2 == 0, one, rho, one - rho) for k in range(D)] for p in (0, 1)}
    TL = {p: [swap_lr(W) for W in T[p]] for p in (0, 1)}
    m = {p: mk.astype(dtype) for p, mk in strip_masks(D, top).items()}

    def power(start, first, second, tens):
        """vec lives on columns of parity `start`; one round carries it over two columns of cells."""
        vec = m[start] / m[start].sum()
        for it in range(1, maxit + 1):
            mid = m[1 - start] * step_column(vec, tens[first])
            new = m[start] * step_column(mid, tens[second])
            lam = new.sum()
            new = new / lam
            res = float(np.abs(new - vec).max())
            vec = new
            if res < tol:
                break
        return vec, float(lam), it, res

    # psi[p]: everything to the left of a column of corners of parity p; phi[p]: everything to its right
    psi0, lam, it1, res1 = power(0, 1, 0, T)            # column 0 -> cells 1 -> column 1 -> cells 2 -> column 2
    psi = {0: psi0, 1: m[1] * step_column(psi0, T[1])}
    phi1, lam2, it2, res2 = power(1, 1, 0, TL)          # column 1 -> cells 1 -> column 0 -> cells 0 -> column -1
    phi = {1: phi1, 0: m[0] * step_column(phi1, TL[1])}
    sgn = lambda k: sign_axis(D, k).astype(dtype)

    def expect(p, obs):
        w = psi[p] * phi[p]
        return float((w * obs).sum() / w.sum())

    V, per_row = {}, {}
    for p in (0, 1):
        rows = [expect(p, sgn(k) * sgn(k + 1)) for k in range(D)]
        top_free = top != "F" and ((top == "R") == ((p - D) % 2 == 0))
        if top_free:                                           # the frozen circle round a free top corner
            rows.append(expect(p, sgn(D)))
        per_row[p] = rows
        V[p] = math.fsum(rows)
    one_at = lambda k: (1 - sgn(k)) / 2
    pR = expect(1, one_at(1)) if D >= 1 else 0.0               # height 1 at the corner (-1, -1)
    pL = expect(0, one_at(1)) if D >= 1 else 0.0               # height 1 at the corner (0, -1)
    # Y: the same two columns of cells with height 1 at home
    homemask = corner_mask(D, {0: 1}).astype(dtype)
    topmask0 = m[0] + np.flip(m[0], axis=0)                    # the mask of a column of parity 0 without its line
    den = float((m[1] * step_column(m[0] * step_column(psi[1], T[0]), T[1]) * phi[1]).sum())
    num = float((m[1] * step_column(homemask * topmask0 * step_column(psi[1], T[0]), T[1]) * phi[1]).sum())
    pY = num / den
    rho = float(rho)
    pX = rho * (1 - pR - pL) + pR / rho
    EL = 4 * (V[0] + V[1])
    EH = 1 + 2 * pX + pY
    return dict(D=D, rho=rho, top=top, h=EH / EL, r=1 / EL, steps=EL, home=EH, pX=pX, pY=pY, pR=pR, pL=pL,
                eigenvalue=lam, eigenvalue_left=lam2, iterations=[it1, it2], residual=[res1, res2],
                chord_sides_by_row=per_row)


# ----------------------------------------------------------------------------------------------------------
# the C program, the limit D -> infinity, and the data file
# ----------------------------------------------------------------------------------------------------------

BIN = ROOT / "count_exact"
DATA = ROOT / "data" / "count_exact.json"
SHARES = {"2/3": (2, 1, "R"), "3/4": (3, 1, "R"), "3/5": (3, 2, "R"), "2/5": (2, 3, "L")}   # a, b, frozen letter
MORE_SHARES = {"4/5": (4, 1, "R"), "4/7": (4, 3, "R"), "1/3": (1, 2, "L")}                   # not asked for


def strip_c(D, a, b, top="R", tol=1e-15, binary=BIN):
    """strip() by the C program count_exact (compile: gcc -O3 -march=native -o count_exact count_exact.c -lm)."""
    done = subprocess.run(["nice", "-n", "5", str(binary), str(D), str(a), str(b), top, repr(tol)], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or f"count_exact exited with {done.returncode}")
    return json.loads(done.stdout)


def aitken(x, guard=0.0):
    """Aitken's extrapolation of a sequence that converges geometrically: for each n >= 2 the limit of the
    geometric sequence through x[n-2], x[n-1], x[n]. Returns a list of the same length, with None for n < 2 and
    wherever the second difference is not larger than `guard` (there the three values cannot tell a geometric
    sequence from rounding noise)."""
    out = [None, None]
    for n in range(2, len(x)):
        d1, d2 = x[n - 1] - x[n - 2], x[n] - x[n - 1]
        out.append(x[n] - d2 * d2 / (d2 - d1) if abs(d2 - d1) > guard else None)
    return out


def extrapolate(xs, noise=2e-16):
    """The limit of x_D = x_inf + A mu^D + B nu^D + ... from the values at consecutive D, each known to about
    `noise` times its size (see run_rounding).

    Returns a dict: `ratio`, the last ratio of successive differences (mu); `raw`, the last value and
    `raw_error`, the geometric tail |last difference| mu / (1 - mu) that is still missing from it; `once`,
    Aitken's extrapolation of the last three values; `twice`, Aitken's extrapolation applied again to the
    sequence of extrapolations (which removes a second exponential), taken at the last depth where the
    differences involved are well above the rounding noise; `ratio2`, the ratio at which the extrapolations
    themselves converge; and `error`, the largest of |twice - once|, the change of `twice` over its last
    step, and the rounding noise as the extrapolation amplifies it."""
    scale = max(1.0, max(abs(v) for v in xs))
    eps = noise * scale
    n = len(xs)
    while n > 4 and abs(xs[n - 1] - xs[n - 2]) < 50 * eps:      # values that no longer change: already the limit
        n -= 1
    x = xs[:n]
    d = [x[i] - x[i - 1] for i in range(1, n)]
    ratio = d[-1] / d[-2]
    a1 = aitken(x, 20 * eps)
    once = next(v for v in reversed(a1) if v is not None)
    eps1 = eps * 4 / (1 - ratio) ** 2                           # the noise of an extrapolated value
    seq = [v for v in a1[2:] if v is not None]
    a2 = [v for v in aitken(seq, 20 * eps1) if v is not None]
    twice = a2[-1] if a2 else once
    d1 = [seq[i] - seq[i - 1] for i in range(1, len(seq))]
    clean = [i for i in range(1, len(d1)) if abs(d1[i]) > 20 * eps1 and abs(d1[i - 1]) > 20 * eps1]
    ratio2 = d1[clean[-1]] / d1[clean[-1] - 1] if clean else None
    error = max(abs(twice - once), abs(a2[-1] - a2[-2]) if len(a2) > 1 else 0.0) + 2 * eps1
    return dict(ratio=ratio, raw=xs[-1], raw_error=abs(d[-1]) * ratio / (1 - ratio) * ratio ** (len(xs) - n),
                once=once, twice=twice, ratio2=ratio2, error=error, values_used=n, noise=eps1,
                once_history=[v for v in a1 if v is not None][-6:], twice_history=a2[-6:])


def load():
    return json.loads(DATA.read_text()) if DATA.exists() else {}


def store(path, value):
    """Set data[path[0]][path[1]].. = value in the data file. Read, change and write under a lock, so that
    several commands can run at once."""
    import fcntl
    with open("/tmp/count_exact.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = load()
        node = data
        for key in path[:-1]:
            node = node.setdefault(key, {})
        node[path[-1]] = value
        tmp = DATA.with_name(DATA.name + ".tmp")
        tmp.write_text(json.dumps(data, indent=1) + "\n")
        tmp.replace(DATA)


def run_strip(shares, dmin, dmax, top=None):
    """Run the C program for the given shares of R and depths, and store what it prints under data['strip'],
    or under data['strip_top_F'] and the like if another way of closing the top is asked for."""
    section = "strip" if top is None else "strip_top_" + top
    for name in shares:
        a, b, default = {**SHARES, **MORE_SHARES}[name]
        for key, value in (("a", a), ("b", b), ("top", top or default)):
            store([section, name, key], value)
        for D in range(dmin, dmax + 1):
            t = time.time()
            row = strip_c(D, a, b, top or default)
            row["wall_seconds"] = round(time.time() - t, 2)
            store([section, name, "rows", str(D)], row)
            print(name, "top", top or default, "D", D, row["h_digits"], row["r_digits"], row["iterations"], row["wall_seconds"], "s", flush=True)


# -- validations ----------------------------------------------------------------------------------------------

BRUTE_BOXES = [                                    # rule, x0, x1, D, frozen letter
    ("RRRRLL", 0, 1, 1, "R"), ("RRRRLL", -1, 1, 1, "R"), ("RRRRLL", 0, 2, 1, "R"), ("RRRRLL", -1, 2, 1, "R"),
    ("RRRRLL", -2, 1, 1, "R"), ("RRRRLL", -2, 3, 1, "R"), ("RRRRLL", 0, 1, 2, "R"), ("RRRRLL", -1, 1, 2, "R"),
    ("RRRRLL", 0, 2, 2, "R"), ("RRRRLL", -1, 2, 2, "R"), ("RRRRLL", -2, 1, 2, "R"), ("RRRRLL", 0, 1, 3, "R"),
    ("RRRRLL", 0, 1, 4, "R"),
    ("RRRRLL", 0, 1, 1, "L"), ("RRRRLL", -1, 1, 2, "L"), ("RRRRLL", 0, 1, 3, "L"),
    ("RRLLRR", -1, 1, 2, "R"), ("RRLLLL", -1, 1, 2, "R"), ("RRLLLL", 0, 1, 3, "L"),
    ("RRRRRRLL", 0, 1, 2, "R"), ("RRRRRRLL", -1, 1, 2, "R"), ("RRRRRRLL", 0, 1, 3, "R"), ("RRRRLLRR", 0, 1, 3, "R"),
    ("RRRRLLRRLL", 0, 1, 2, "R"), ("RRRRLLRRLL", -1, 1, 2, "R"), ("RRRRLLRRLL", 0, 1, 3, "R"),
    ("RRRRRRLLLL", 0, 1, 2, "R"), ("RRRRRRLLLL", -1, 1, 2, "R"), ("RRRRRRLLLL", 0, 1, 3, "R"),
    ("RRLLRRLLLL", 0, 1, 2, "R"), ("RRLLRRLLLL", -1, 1, 2, "R"), ("RRRRLLLLLL", -1, 1, 2, "R"),
    ("RRLLRRLLLL", -1, 1, 2, "L"),
    ("RRLL", -1, 2, 2, "R"), ("RRLL", -1, 1, 3, "R"), ("RRRRRRRRLLLL", 0, 1, 2, "R"),
]
BIG_BOXES = [("RRRRLL", -1, 1, 3, "R")]            # 6^9 colourings: about a quarter of an hour


def check_box(rule, x0, x1, D, frozen, colourings=False):
    """One box by the ant (brute), by tilings and by the transfer matrix; everything compared exactly."""
    import sympy
    t0 = time.time()
    a, b = rule_pairs(rule)
    box = Box(x0, x1, D, frozen)
    br = brute(box, rule, collect=True)
    tl = tilings(box, a, b)
    sp = SpinBox(box, a, b).totals()
    patterns, whole = class_fibres(box, rule, br["members"])
    dyn_patterns, dyn_whole = class_fibres(box, rule, br["dynamic_members"])
    out = dict(rule=rule, a=a, b=b, x0=x0, x1=x1, D=D, frozen=frozen, cells=box.nb,
               symmetric=br["symmetric"], image_symmetric=br["image_symmetric"], dynamic=br["dynamic"],
               certified=br["certified"], certified_in_dynamic=br["certified_in_dynamic"],
               certified_is_blank_sector=br["certified_is_blank_sector"], certified_invariant=br["invariant"],
               charges_conserved=br["charges_conserved"], max_frozen_steps=br["max_frozen"],
               class_patterns=patterns, union_of_class_patterns=whole, dynamic_union_of_class_patterns=dyn_whole,
               chords=tl["chords"], omega=br["certified"],
               omega_factors={str(p): int(e) for p, e in sympy.factorint(br["certified"]).items()},
               loop_sum=br["certified"] // 2 ** (tl["chords"] - 1),
               loop_sum_factors={str(p): int(e) for p, e in sympy.factorint(br["certified"] // 2 ** (tl["chords"] - 1)).items()},
               dynamic_factors={str(p): int(e) for p, e in sympy.factorint(br["dynamic"]).items()},
               sum_steps=br["sum_steps"], sum_home=br["sum_home"],
               weights_equal_tilings=br["by_tiling"] == tl["by_tiling"],
               tilings_equal=(tl["omega"], tl["sum_steps"], tl["sum_home"]) == (br["certified"], br["sum_steps"], br["sum_home"]),
               transfer_equal=(sp["omega"], sp["sum_steps"], sp["sum_home"]) == (br["certified"], br["sum_steps"], br["sum_home"]),
               h=str(Fraction(br["sum_home"], br["sum_steps"])), r=str(Fraction(br["certified"], br["sum_steps"])),
               h_float=br["sum_home"] / br["sum_steps"], r_float=br["certified"] / br["sum_steps"],
               dynamic_h_float=br["dynamic_sum_home"] / br["dynamic_sum_steps"],
               dynamic_r_float=br["dynamic"] / br["dynamic_sum_steps"])
    if colourings:
        out["home_colourings"] = home_colourings(box, rule, br["members"])
    out["seconds"] = round(time.time() - t0, 1)
    out["all_equal"] = all(out[k] for k in ("certified_in_dynamic", "certified_is_blank_sector", "certified_invariant",
                                            "charges_conserved", "union_of_class_patterns", "weights_equal_tilings",
                                            "tilings_equal", "transfer_equal")) and out["max_frozen_steps"] <= 3
    return out


def run_boxes(which):
    done = load().get("boxes", {})
    for spec in which:
        rule, x0, x1, D, frozen = spec
        key = f"{rule} x{x0}..{x1} D{D} frozen {frozen}"
        if key in done:
            continue
        row = check_box(*spec, colourings=(rule in ("RRRRLL", "RRRRRRLL", "RRLLRRLLLL") and frozen == "R"))
        store(["boxes", key], row)
        print(key, "symmetric", row["symmetric"], "dynamic", row["dynamic"],
              "certified", row["certified"], "all equal", row["all_equal"], "h", row["h"], "r", row["r"],
              "home colourings", row.get("home_colourings"), row["seconds"], "s", flush=True)


def run_redraw():
    rows = []
    for rule, x0, x1, D, frozen in [("RRRRLL", 0, 1, 1, "R"), ("RRRRLL", -1, 1, 1, "R"), ("RRRRLL", 0, 1, 2, "R"),
                                    ("RRRRLL", -1, 1, 2, "R"), ("RRRRLL", 0, 2, 2, "R"), ("RRRRLL", 0, 1, 2, "L"),
                                    ("RRLLRRLLLL", 0, 1, 2, "R"), ("RRRRLLRRLL", 0, 1, 2, "R")]:
        t0 = time.time()
        box = Box(x0, x1, D, frozen)
        br = brute(box, rule, collect=True)
        row = dict(rule=rule, x0=x0, x1=x1, D=D, frozen=frozen, **redraw_chain(box, rule, br["members"]))
        row.update(ant_sum_steps=br["sum_steps"], ant_sum_home=br["sum_home"],
                   same_h_and_r=(row["redraw_sum_steps"], row["redraw_sum_home"]) == (str(br["sum_steps"]), str(br["sum_home"])))
        extra = sorted(set(br["dynamic_members"]) - set(br["members"]))
        if extra:                                           # the rest of the dynamically defined set, for contrast
            other = redraw_chain(box, rule, br["dynamic_members"])
            row.update(dynamic_states=other["states"], dynamic_stays=other["stays"], dynamic_stationary=other["stationary"])
        row["seconds"] = round(time.time() - t0, 1)
        rows.append(row)
        store(["redraw"], rows)
        print(row, flush=True)


def run_bridge(parts=("tilings", "heights", "long", "float", "home", "frozen", "minority")):
    """Checks that need no ant: tilings against the transfer matrix on boxes too large for the ant; the strip
    against long boxes; the position of home; the frozen letter. Each part is stored under data['bridge']."""
    if "tilings" in parts:
        rows = []
        for a, b, x0, x1, D, frozen in [(2, 1, -2, 3, 2, "R"), (2, 1, -1, 2, 3, "R"), (2, 1, -2, 3, 3, "R"), (2, 1, -1, 2, 4, "R"),
                                        (3, 2, -2, 3, 3, "R"), (2, 3, -2, 3, 3, "R"), (2, 3, -1, 4, 3, "L"), (3, 1, -3, 2, 3, "L"),
                                        (1, 1, -2, 3, 3, "R")]:
            t0 = time.time()
            box = Box(x0, x1, D, frozen)
            tl, sp = tilings(box, a, b), SpinBox(box, a, b)
            tot, slow = sp.totals(), sp.totals_slow()
            equal = all(tl[k] == tot[k] == slow[k] for k in ("omega", "sum_steps", "sum_home"))
            rows.append(dict(a=a, b=b, x0=x0, x1=x1, D=D, frozen=frozen, cells=box.nb, tilings=2 ** box.nb, omega=tl["omega"],
                             sum_steps=tl["sum_steps"], sum_home=tl["sum_home"], equal=equal,
                             h=str(Fraction(tl["sum_home"], tl["sum_steps"])), r=str(Fraction(tl["omega"], tl["sum_steps"])),
                             seconds=round(time.time() - t0, 1)))
            store(["bridge", "tilings_against_transfer"], rows)
            print("tilings against transfer", rows[-1], flush=True)
    if "heights" in parts:
        rows = []
        for a, b, x0, x1, D, frozen in [(2, 1, 0, 1, 1, "R"), (2, 1, -1, 1, 2, "R"), (2, 3, 0, 2, 2, "L")]:
            box = Box(x0, x1, D, frozen)
            hb, tot = heights_brute(box, a, b), SpinBox(box, a, b).totals()
            rows.append(dict(a=a, b=b, x0=x0, x1=x1, D=D, frozen=frozen, equal=all(hb[k] == tot[k] for k in hb)))
            print("heights one at a time", rows[-1], flush=True)
        store(["bridge", "heights_one_at_a_time"], rows)
    if "long" in parts:
        # the infinite strip (one-point functions, heights on the line held at 0) against long boxes (exact
        # rationals, heights on the line free, two-point functions)
        rows = []
        for name, D in [("2/3", 1), ("2/3", 2), ("2/3", 3), ("3/5", 2), ("2/5", 2), ("3/4", 3)]:
            a, b, top = SHARES[name]
            py, c = strip(D, a / (a + b), top), strip_c(D, a, b, top)
            for K in (4, 8, 16, 24, 32):
                h, r = SpinBox(Box(-K, K + 1, D, top), a, b).h_r()
                rows.append(dict(share=name, D=D, K=K, cells=(2 * K + 2) * D, h_box=float(h), r_box=float(r),
                                 h_strip=c["h"], r_strip=c["r"], h_diff=float(h) - c["h"], r_diff=float(r) - c["r"],
                                 python_minus_c=[py["h"] - c["h"], py["r"] - c["r"]],
                                 h_box_exact=str(h) if K <= 8 else None))
                print("strip against long box", {k: v for k, v in rows[-1].items() if k != "h_box_exact"}, flush=True)
            store(["bridge", "strip_against_long_boxes"], rows)
    if "float" in parts:
        rows = []
        for name, D, K in [("2/3", 8, 30), ("3/5", 8, 40), ("2/5", 8, 40), ("3/4", 10, 24)]:
            a, b, top = SHARES[name]
            c = strip_c(D, a, b, top)
            h, r = SpinBox(Box(-K, K + 1, D, top), a, b, exact=False).h_r()
            rows.append(dict(share=name, D=D, K=K, cells=(2 * K + 2) * D, h_box=h, r_box=r, h_strip=c["h"], r_strip=c["r"],
                             h_diff=h - c["h"], r_diff=r - c["r"]))
            print("strip against long box, floating point", rows[-1], flush=True)
            store(["bridge", "strip_against_long_boxes_float"], rows)
    if "home" in parts:
        # the position of home in a box of fixed size
        rows = []
        for name, D, width in [("2/3", 6, 40), ("2/5", 6, 40)]:
            a, b, top = SHARES[name]
            c = strip_c(D, a, b, top)
            for x0 in (0, -2, -6, -12, -19, -26, -32, -38):
                h, r = SpinBox(Box(x0, x0 + width - 1, D, top), a, b, exact=False).h_r()
                rows.append(dict(share=name, D=D, x0=x0, x1=x0 + width - 1, h=h, r=r, h_minus_strip=h - c["h"], r_minus_strip=r - c["r"]))
                print("home position", rows[-1], flush=True)
            store(["bridge", "home_position"], rows)
    if "frozen" in parts:
        # the frozen letter: boxes with home in the middle, 2K+2 wide and K deep, both letters
        rows = []
        limit = load().get("final", {})
        for name in ("2/3", "2/5"):
            a, b, _ = SHARES[name]
            for K in (2, 4, 6, 8, 10, 12, 14, 16, 18):
                t0 = time.time()
                vals = {fz: SpinBox(Box(-K, K + 1, K, fz), a, b, exact=False).h_r() for fz in ("R", "L")}
                rows.append(dict(share=name, K=K, D=K, cells=(2 * K + 2) * K, h_R=vals["R"][0], h_L=vals["L"][0],
                                 r_R=vals["R"][1], r_L=vals["L"][1],
                                 h_gap=vals["R"][0] - vals["L"][0], r_gap=vals["R"][1] - vals["L"][1], seconds=round(time.time() - t0, 1)))
                if name in limit:
                    rows[-1].update(h_R_minus_limit=vals["R"][0] - limit[name]["h"]["value"], h_L_minus_limit=vals["L"][0] - limit[name]["h"]["value"],
                                    r_R_minus_limit=vals["R"][1] - limit[name]["r"]["value"], r_L_minus_limit=vals["L"][1] - limit[name]["r"]["value"])
                print("frozen letter", rows[-1], flush=True)
                store(["bridge", "frozen_letter"], rows)
    if "minority" in parts:
        # the strip with the minority letter frozen: a different limit of the *strip* (see the report)
        rows = []
        for name, top in [("2/3", "L"), ("2/5", "R")]:
            a, b, _ = SHARES[name]
            for D in (4, 8, 12, 16):
                c = strip_c(D, a, b, top)
                rows.append(dict(share=name, top=top, D=D, h=c["h"], r=c["r"], home=c["home"], steps=c["steps"]))
                print("strip, minority letter frozen", rows[-1], flush=True)
        store(["bridge", "strip_minority_letter"], rows)


def run_rounding():
    """Double against 80-bit arithmetic, the tolerance of the iteration, and the Python version of the strip."""
    out = dict(rows=[])
    ld = pathlib.Path("/tmp/count_exact_ld")
    subprocess.run(["gcc", "-O3", "-march=native", "-DREAL=long double", "-o", str(ld), str(ROOT / "count_exact.c"), "-lm"], check=True)
    for name in SHARES:
        a, b, top = SHARES[name]
        for D in (8, 14, 18) + ((22,) if name in ("2/3", "3/5") else ()):
            c, l = strip_c(D, a, b, top), strip_c(D, a, b, top, tol=1e-18, binary=ld)
            loose = strip_c(D, a, b, top, tol=1e-12)
            row = dict(share=name, D=D, h_double=c["h_digits"], h_long_double=l["h_digits"], r_double=c["r_digits"],
                       r_long_double=l["r_digits"], h_diff=float(c["h_digits"]) - float(l["h_digits"]),
                       r_diff=float(c["r_digits"]) - float(l["r_digits"]),
                       h_tol_1e12_diff=loose["h"] - c["h"], r_tol_1e12_diff=loose["r"] - c["r"])
            if D <= 14:
                py = strip(D, a / (a + b), top)
                row.update(h_python_diff=py["h"] - c["h"], r_python_diff=py["r"] - c["r"])
            out["rows"].append(row)
            print("rounding", row, flush=True)
    out["largest_difference"] = max(max(abs(r["h_diff"]), abs(r["r_diff"])) for r in out["rows"])
    store(["rounding"], out)


SIMULATED = {     # from docs/mirror.md and the task: (walled redraw, its standard error, mirror redraw, its standard error, ants)
    "2/3": dict(rule="RRRRLL", h=(0.370738, 0.000008, 0.370735, 0.000008, 0.3707379), r=(0.1019479, 0.0000021, 0.1019461, 0.0000024, 0.1019472)),
    "3/5": dict(rule="RRRRLLRRLL", h=(0.247781, 0.000010, 0.247766, 0.000010, 0.2477851), r=(0.0732524, 0.0000029, 0.0732476, 0.0000030, 0.0732533)),
    "3/4": dict(rule="RRRRRRLL", h=(0.523627, 0.000027, 0.523608, 0.000020, 0.5236286), r=(None, None, None, None, 0.1368452)),
    "2/5": dict(rule="RRLLRRLLLL", h=(0.133986, 0.000008, 0.134004, 0.000020, 0.1340062), r=(None, None, None, None, 0.0732506)),
}


def run_final():
    """The limit D -> infinity for each share of R, with its error, and the comparison with the simulations."""
    data = load()
    final = {}
    for name in data["strip"]:
        entry = data["strip"][name]
        Ds = sorted(int(k) for k in entry["rows"])
        assert Ds == list(range(Ds[0], Ds[-1] + 1))
        res = dict(a=entry["a"], b=entry["b"], frozen_letter=entry["top"], depths=[Ds[0], Ds[-1]])
        other = data.get("strip_top_F", {}).get(name)
        for q in ("h", "r", "home", "steps"):
            key = q + "_digits" if q in ("h", "r") else q
            xs = [float(entry["rows"][str(D)][key]) for D in Ds]
            ex = extrapolate(xs)
            # how well the limit was already known from fewer rows: the same extrapolation stopped early
            earlier = {str(Ds[-1] - cut): extrapolate(xs[:len(xs) - cut])["twice"] for cut in (2, 4, 6, 8)}
            error = max(ex["error"], max(abs(v - ex["twice"]) for k, v in earlier.items() if int(k) >= Ds[-1] - 4))
            res[q] = dict(value=ex["twice"], error=error, digits=f"{ex['twice']:.13f}", raw=ex["raw"], raw_error=ex["raw_error"],
                          once=ex["once"], ratio=ex["ratio"], ratio_of_extrapolations=ex["ratio2"],
                          rounding_noise=ex["noise"], stopped_early=earlier, once_history=ex["once_history"], twice_history=ex["twice_history"])
            if other:                                       # the top cut off the other way: the same limit?
                Fs = sorted(int(k) for k in other["rows"])
                exF = extrapolate([float(other["rows"][str(D)][key]) for D in Fs])
                res[q]["free_top"] = dict(depths=[Fs[0], Fs[-1]], raw=exF["raw"], value=exF["twice"], ratio=exF["ratio"],
                                          minus_frozen_top=exF["twice"] - ex["twice"])
            if name in SIMULATED and q in ("h", "r"):
                sim = SIMULATED[name][q]
                cmp = dict(rule=SIMULATED[name]["rule"], ants=sim[4], ants_minus_count=sim[4] - ex["twice"])
                for label, i in (("walled", 0), ("mirror", 2)):
                    if sim[i] is not None:
                        cmp[label] = sim[i]
                        cmp[label + "_standard_error"] = sim[i + 1]
                        cmp[label + "_minus_count_in_standard_errors"] = (sim[i] - ex["twice"]) / sim[i + 1]
                res[q]["simulated"] = cmp
        # where the loop spends its steps: the expected number of steps of a loop in row -k (and again in row
        # k + 1), from the deepest strip; the tail of the strip is cut, so only rows well above its top are kept
        deepest = entry["rows"][str(Ds[-1])]
        per_row = [2 * (x + y) for x, y in zip(deepest["chord_sides_by_row_0"], deepest["chord_sides_by_row_1"])][:Ds[-1] - 8]
        res["steps_by_row"] = per_row
        res["row_ratios"] = [per_row[k + 1] / per_row[k] for k in range(len(per_row) - 1)]
        import slow
        totals = np.array(per_row) * 1e15
        res["readme_rows_factor"] = 0.5 * (slow.window_factor(totals) + slow.window_factor(np.concatenate([totals[:1], totals])))
        xs = [float(entry["rows"][str(D)]["r_digits"]) for D in Ds]
        d = [xs[i] - xs[i - 1] for i in range(1, len(xs))]
        ratios = [d[i] / d[i - 1] for i in range(1, len(d)) if abs(d[i]) > 2e-9]          # each good to about 1e-7
        mu = next(v for v in reversed(aitken(ratios, 1e-6)) if v is not None)
        res["decay_per_row"] = dict(value=mu, last_ratio=ratios[-1], error=abs(mu - ratios[-1]) * 0.1 + 2e-7)
        res["asymptotic_rows_factor"] = 1 / mu
        final[name] = res
        print(name, "h", res["h"]["digits"], "+-", f"{res['h']['error']:.1e}", "r", res["r"]["digits"], "+-", f"{res['r']['error']:.1e}",
              "ratio", res["h"]["ratio"], "rows factor", res["readme_rows_factor"], flush=True)
        for q in ("h", "r"):
            if "simulated" in res[q]:
                print("   ", q, json.dumps(res[q]["simulated"]))
            if "free_top" in res[q]:
                print("   ", q, "free top", res[q]["free_top"])
    final["r_is_symmetric"] = dict(r_3_5=final["3/5"]["r"]["value"], r_2_5=final["2/5"]["r"]["value"],
                                   difference=final["3/5"]["r"]["value"] - final["2/5"]["r"]["value"])
    store(["final"], final)


def run_predict(name, depths):
    """Before the strip is run at the depths given: what the rows already there say its h and r will be. The
    limit is extrapolated as in run_final; the distance from the limit is continued with the ratio of the last
    step, itself continued geometrically. Stored under data['prediction'], and not overwritten."""
    data = load()
    rows = data["strip"][name]["rows"]
    Ds = sorted(int(k) for k in rows)
    made = data.get("prediction", {}).get(name, {})
    for D in depths:
        if str(D) in made or D <= Ds[-1]:
            print("not predicted (already there):", name, D)
            continue
        entry = dict(from_depths=[Ds[0], Ds[-1]])
        for q in ("h", "r"):
            xs = [float(rows[str(k)][q + "_digits"]) for k in Ds]
            limit = extrapolate(xs)["twice"]
            e = [v - limit for v in xs]
            rho = [e[i] / e[i - 1] for i in range(len(e) - 3, len(e))]            # the last three ratios
            kappa = (rho[2] - rho[1]) / (rho[1] - rho[0])
            value, ratio, step = e[-1], rho[2], rho[2] - rho[1]
            for _ in range(D - Ds[-1]):
                step *= kappa
                ratio += step
                value *= ratio
            entry[q] = limit + value
            entry[q + "_limit"] = limit
        store(["prediction", name, str(D)], entry)
        print("predicted", name, "D", D, f"h {entry['h']:.15f} r {entry['r']:.15f}", flush=True)


def run_compare_prediction():
    data = load()
    for name, made in data.get("prediction", {}).items():
        for D, entry in made.items():
            row = data["strip"][name]["rows"].get(D)
            if row:
                entry.update(h_computed=float(row["h_digits"]), r_computed=float(row["r_digits"]),
                             h_computed_minus_predicted=float(row["h_digits"]) - entry["h"],
                             r_computed_minus_predicted=float(row["r_digits"]) - entry["r"],
                             h_last_step=float(row["h_digits"]) - float(data["strip"][name]["rows"][str(int(D) - 1)]["h_digits"]))
                store(["prediction", name, D], entry)
                print(name, "D", D, "computed - predicted: h", f"{entry['h_computed_minus_predicted']:+.2e}", "r",
                      f"{entry['r_computed_minus_predicted']:+.2e}", "(the step from the depth before:", f"{entry['h_last_step']:+.2e})")


def tables():
    """The tables of the report, in Markdown, from the data file."""
    data = load()
    fac = lambda f: " · ".join(p if e == 1 else f"{p}^{e}" for p, e in sorted(f.items(), key=lambda kv: int(kv[0]))) or "1"
    out = []
    out.append("### boxes\n")
    out.append("| rule | box | frozen | cells | symmetric | with a symmetric image | dynamic set | certified = Ω_Λ | chords | Ω_Λ factorised | h_Λ | r_Λ | h_Λ, r_Λ | all checks | seconds |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for key, r in data["boxes"].items():
        out.append(f"| `{r['rule']}` | x {r['x0']}..{r['x1']}, D {r['D']} | {r['frozen']} | {r['cells']} | {r['symmetric']:,} | {r['image_symmetric']:,} | "
                   f"{r['dynamic']:,} | {r['certified']:,} | {r['chords']} | {fac(r['omega_factors'])} | {r['h']} | {r['r']} | "
                   f"{r['h_float']:.6f}, {r['r_float']:.6f} | {'yes' if r['all_equal'] else 'NO'} | {r['seconds']} |")
    out.append("\n### colourings round home\n")
    out.append("| rule | box | by heading: up, right, down, left |")
    out.append("|---|---|---|")
    for key, r in data["boxes"].items():
        if r.get("home_colourings"):
            out.append(f"| `{r['rule']}` | x {r['x0']}..{r['x1']}, D {r['D']} | {' + '.join(map(str, r['home_colourings']))} = {sum(r['home_colourings'])} |")
    out.append("\n### redraw\n")
    out.append("| rule | box | frozen | states (Ω_Λ) | stays in Ω_Λ | every column sums to 1 | communicating classes | steps and home steps of the redrawn loops, summed, equal the ant's | dynamic set: states, stays, stationary | seconds |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in data["redraw"]:
        out.append(f"| `{r['rule']}` | x {r['x0']}..{r['x1']}, D {r['D']} | {r['frozen']} | {r['states']:,} | {r['stays']} | {r['stationary']} "
                   f"(min {r['column_sums_min']}, max {r['column_sums_max']}) | {r['classes']} | {r['same_h_and_r']} ({r['redraw_sum_steps']}, {r['redraw_sum_home']}) | "
                   f"{r.get('dynamic_states', '')}, {r.get('dynamic_stays', '')}, {r.get('dynamic_stationary', '')} | {r['seconds']} |")
    b = data["bridge"]
    out.append("\n### tilings against the transfer matrix\n")
    out.append("| a, b | box | frozen | cells | tilings | Ω_Λ | h_Λ | r_Λ | equal | seconds |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in b["tilings_against_transfer"]:
        out.append(f"| {r['a']}, {r['b']} | x {r['x0']}..{r['x1']}, D {r['D']} | {r['frozen']} | {r['cells']} | {r['tilings']:,} | {r['omega']:,} | {r['h']} | {r['r']} | {r['equal']} | {r['seconds']} |")
    out.append("\n### strip against long boxes (exact rationals)\n")
    out.append("| share of R | D | box x -K..K+1, K | cells | h box - h strip | r box - r strip |")
    out.append("|---|---|---|---|---|---|")
    for r in b["strip_against_long_boxes"]:
        out.append(f"| {r['share']} | {r['D']} | {r['K']} | {r['cells']} | {r['h_diff']:.2e} | {r['r_diff']:.2e} |")
    out.append("\n### strip against long boxes (floating point)\n")
    out.append("| share of R | D | K | cells | h box - h strip | r box - r strip |")
    out.append("|---|---|---|---|---|---|")
    for r in b["strip_against_long_boxes_float"]:
        out.append(f"| {r['share']} | {r['D']} | {r['K']} | {r['cells']} | {r['h_diff']:.2e} | {r['r_diff']:.2e} |")
    out.append("\n### home position\n")
    out.append("| share of R | D | box | h | r | h - strip | r - strip |")
    out.append("|---|---|---|---|---|---|---|")
    for r in b["home_position"]:
        out.append(f"| {r['share']} | {r['D']} | x {r['x0']}..{r['x1']} | {r['h']:.9f} | {r['r']:.9f} | {r['h_minus_strip']:+.2e} | {r['r_minus_strip']:+.2e} |")
    out.append("\n### frozen letter\n")
    out.append("| share of R | box x -K..K+1, D = K | cells | h, R frozen | h, L frozen | gap | r, R frozen | r, L frozen | gap | h - limit: R, L | r - limit: R, L |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in b["frozen_letter"]:
        lim = f"{r['h_R_minus_limit']:+.1e}, {r['h_L_minus_limit']:+.1e} | {r['r_R_minus_limit']:+.1e}, {r['r_L_minus_limit']:+.1e}" if "h_R_minus_limit" in r else " | "
        out.append(f"| {r['share']} | {r['K']} | {r['cells']} | {r['h_R']:.7f} | {r['h_L']:.7f} | {r['h_gap']:+.1e} | {r['r_R']:.7f} | {r['r_L']:.7f} | {r['r_gap']:+.1e} | {lim} |")
    out.append("\n### strip with the minority letter frozen\n")
    out.append("| share of R | frozen | D | home steps per loop | steps per loop | h | r |")
    out.append("|---|---|---|---|---|---|---|")
    for r in b["strip_minority_letter"]:
        out.append(f"| {r['share']} | {r['top']} | {r['D']} | {r['home']:.6f} | {r['steps']:.4f} | {r['h']:.6f} | {r['r']:.6f} |")
    out.append("\n### rounding\n")
    out.append("| share of R | D | h: double - 80 bit | r: double - 80 bit | h: tolerance 1e-12 - 1e-15 | h: Python - C |")
    out.append("|---|---|---|---|---|---|")
    for r in data["rounding"]["rows"]:
        py = f"{r['h_python_diff']:+.1e}" if "h_python_diff" in r else ""
        out.append(f"| {r['share']} | {r['D']} | {r['h_diff']:+.1e} | {r['r_diff']:+.1e} | {r['h_tol_1e12_diff']:+.1e} | {py} |")
    for name, entry in data["strip"].items():
        Ds = sorted(int(k) for k in entry["rows"])
        hs = [float(entry["rows"][str(D)]["h_digits"]) for D in Ds]
        rs = [float(entry["rows"][str(D)]["r_digits"]) for D in Ds]
        out.append(f"\n### strip, share of R {name} (a = {entry['a']}, b = {entry['b']}, frozen {entry['top']})\n")
        out.append("| D | h_D | r_D | h_D - h_(D-1) | ratio | h extrapolated once | twice | r extrapolated once | twice | seconds |")
        out.append("|---|---|---|---|---|---|---|---|---|---|")
        for i, D in enumerate(Ds):
            line = f"| {D} | {hs[i]:.15f} | {rs[i]:.15f} | "
            line += f"{hs[i] - hs[i - 1]:+.3e} | " if i >= 1 else " | "
            line += f"{(hs[i] - hs[i - 1]) / (hs[i - 1] - hs[i - 2]):.7f} | " if i >= 2 and abs(hs[i] - hs[i - 1]) > 1e-12 else " | "
            if i >= 4:
                eh, er = extrapolate(hs[:i + 1]), extrapolate(rs[:i + 1])
                line += f"{eh['once']:.15f} | {eh['twice']:.15f} | {er['once']:.15f} | {er['twice']:.15f} | "
            else:
                line += " | | | | "
            out.append(line + f"{entry['rows'][str(D)]['wall_seconds']} |")
    out.append("\n### limits\n")
    out.append("| share of R | frozen | depths | h | error | r | error | home steps per loop | steps per loop | decay per row | h: last depth, missing tail | free top: h, r minus these |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, f in data["final"].items():
        if name == "r_is_symmetric":
            continue
        ft = f"{f['h']['free_top']['minus_frozen_top']:+.1e}, {f['r']['free_top']['minus_frozen_top']:+.1e}" if "free_top" in f["h"] else ""
        out.append(f"| {name} | {f['frozen_letter']} | {f['depths'][0]}..{f['depths'][1]} | {f['h']['value']:.13f} | {f['h']['error']:.1e} | {f['r']['value']:.13f} | {f['r']['error']:.1e} | "
                   f"{f['home']['value']:.12f} | {f['steps']['value']:.12f} | {f['decay_per_row']['value']:.8f} | {f['h']['raw']:.12f}, {f['h']['raw_error']:.1e} | {ft} |")
    out.append("\n### against the simulations\n")
    out.append("| share of R | rule | quantity | count (exact) | ants | ants - count | walled redraw | in its standard errors | mirror redraw | in its standard errors |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for name, f in data["final"].items():
        if name == "r_is_symmetric":
            continue
        for q in ("h", "r"):
            c = f[q].get("simulated")
            if not c:
                continue
            w = f"{c['walled']} ± {c['walled_standard_error']} | {c['walled_minus_count_in_standard_errors']:+.2f}" if "walled" in c else " | "
            m = f"{c['mirror']} ± {c['mirror_standard_error']} | {c['mirror_minus_count_in_standard_errors']:+.2f}" if "mirror" in c else " | "
            out.append(f"| {name} | `{c['rule']}` | {q} | {f[q]['value']:.10f} | {c['ants']} | {c['ants_minus_count']:+.2e} | {w} | {m} |")
    out.append("\n### rows\n")
    out.append("| share of R | steps of a loop in rows 0, -1, -2, ... (and again in rows 1, 2, 3, ...) | factor per row, fitted as the README fits it (rows 3 to 12) | factor per row far away (1 / decay) |")
    out.append("|---|---|---|---|")
    for name, f in data["final"].items():
        if name == "r_is_symmetric":
            continue
        out.append(f"| {name} | {', '.join(f'{v:.6g}' for v in f['steps_by_row'][:8])}, ... | {f['readme_rows_factor']:.5f} | {f['asymptotic_rows_factor']:.6f} |")
    print("\n".join(out))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "strip":
        names = sys.argv[2].split(",") if sys.argv[2] != "all" else list(SHARES)
        run_strip(names, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else None)
    elif command == "boxes":
        run_boxes(BIG_BOXES if len(sys.argv) > 2 and sys.argv[2] == "big" else
                  [s for s in BRUTE_BOXES if len(sys.argv) < 3 or s[0] in sys.argv[2].split(",")])
    elif command == "redraw":
        run_redraw()
    elif command == "bridge":
        run_bridge(*([sys.argv[2].split(",")] if len(sys.argv) > 2 else []))
    elif command == "rounding":
        run_rounding()
    elif command == "final":
        run_final()
    elif command == "predict":
        run_predict(sys.argv[2], [int(v) for v in sys.argv[3].split(",")])
    elif command == "compare":
        run_compare_prediction()
    elif command == "tables":
        tables()
    else:
        print("usage: count_exact.py boxes [RULES|big] | redraw | bridge [PARTS] | rounding | strip SHARES|all DMIN DMAX [TOP] | predict SHARE DEPTHS | compare | final | tables", file=sys.stderr)
        sys.exit(2)
