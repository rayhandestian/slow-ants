"""The mirror symmetry of ants whose runs are all even: a wrapper around the C program `mirror`, and the
statistics used by mirror_check.py. See docs/mirror.md.

Gale, Propp, Sutherland and Troubetzkoy (1995) proved that an ant whose rule has only runs of even length
comes back to its start again and again, and that the board is mirror-symmetric each time. The mirror line
is the bottom side of the starting cell: (x, y) <-> (x, 1 - y), with y downward."""
import pathlib
import subprocess
import tempfile
from collections import Counter

from slow import colour_parities

BIN = pathlib.Path(__file__).parent / "mirror"
NUMBERS = ("steps", "edge", "home", "returns", "asymmetric", "up_elsewhere", "down", "cells")


def classes_string(rule):
    return "".join(str(l + 2 * r) for l, r in colour_parities(rule))


def runs(rule):
    """The lengths of the runs of equal letters, read round the rule cyclically ([] for a rule of one letter)."""
    if len(set(rule)) < 2:
        return []
    start = next(i for i in range(len(rule)) if rule[i] != rule[i - 1])
    turned = rule[start:] + rule[:start]
    out, length = [], 1
    for a, b in zip(turned, turned[1:]):
        if a == b:
            length += 1
        else:
            out.append(length)
            length = 1
    return out + [length]


def even_runs(rule):
    """Every run of equal letters, read round the rule cyclically, has even length (and there are two letters)."""
    return bool(runs(rule)) and all(k % 2 == 0 for k in runs(rule))


def run_gcd(rule):
    """The largest number that divides the length of every run."""
    import math
    return math.gcd(*runs(rule))


def parse(path):
    out = dict(steps=0, edge=0, home=0, returns=0, asymmetric=0, up_elsewhere=0, down=0, cells=0, f1=Counter(), f2=Counter(), f3=Counter())
    with open(path) as f:
        for line in f:
            tag, *rest = line.split()
            v = [int(s) for s in rest]
            if tag in NUMBERS:
                out[tag] = v[0]
            else:
                out[tag.lower()][tuple(v[:-1])] = v[-1]
    out["edge"] = bool(out["edge"])
    return out


def run(rule, checkpoints, side, radius=0, mode="ant", seed=0):
    """Counts at each checkpoint (see mirror.c). mode: "ant"; "plain" (each cell's colour redrawn within its
    class before every read); "mirror" (redrawn within its class, together with its mirror image, before its
    first read in each loop); "walled" (as "mirror", but a cell that has never been read is left as it is). A
    run that reaches the edge of the board stops there, with edge=True."""
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "mirror"
        cmd = [str(BIN), rule, classes_string(rule), ",".join(str(int(c)) for c in checkpoints), str(int(side)),
               str(int(radius)), mode, str(int(seed)), str(out)]
        done = subprocess.run(cmd, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(done.stderr.strip() or f"mirror exited with {done.returncode}")
        files = [pathlib.Path(f"{out}.{i}") for i in range(len(checkpoints))]
        return [parse(p) for p in files if p.exists()]


def home_colourings_count(r, l):
    """How many colourings of the four cells around home an all-even ant with r letters R and l letters L can
    show on the steps where it circles home, by arrival heading (up, right, down, left). Worked out by Claude
    Opus 5.6 from the mirror symmetry, as upper bounds; that all are reached is observed."""
    n = r + l
    up = n * n
    right = r * n + (l // 2) * (n + r // 2)
    down = r * r + (l // 2) * (3 * r // 2) + (l // 2) * (3 * r // 2 + l // 2) + l * l // 2
    return [up, right, down, right]


def two_sample(a, b, least=1000):
    """Chi-square for 'two tables of counts have the same shares', over the keys with at least `least`
    counts in the two tables together. Not calibrated for these counts, which are not independent draws:
    compare its value for two runs of the same randomised ant."""
    keys = sorted(k for k in set(a) | set(b) if a.get(k, 0) + b.get(k, 0) >= least)
    ta, tb = sum(a.get(k, 0) for k in keys), sum(b.get(k, 0) for k in keys)
    chi2 = 0.0
    for k in keys:
        pooled = (a.get(k, 0) + b.get(k, 0)) / (ta + tb)
        chi2 += (a.get(k, 0) / ta - b.get(k, 0) / tb) ** 2 / (pooled * (1 / ta + 1 / tb))
    return dict(chi2=chi2, dof=len(keys) - 1)


def dilate(rule, k):
    """The rule with each letter repeated k times."""
    return "".join(letter * k for letter in rule)


def laps(rule, steps):
    """A slow reference ant: the completed laps within `steps` steps. A lap runs from one step that begins
    in the starting cell with heading up to the next; each lap is the list of (x, y, heading) at the start
    of its steps, with x to the right, y downward and heading 0 = up, 1 = right, 2 = down, 3 = left."""
    n, grid = len(rule), {}
    x = y = d = 0
    out, current = [], []
    for t in range(steps):
        if (x, y, d) == (0, 0, 0) and t:
            out.append(current)
            current = []
        current.append((x, y, d))
        c = grid.get((x, y), 0)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + (0, 1, 0, -1)[d], y + (-1, 0, 1, 0)[d]
    if (x, y, d) == (0, 0, 0) and current:
        out.append(current)
    return out


def board(rule, steps):
    """The same slow reference ant: the colours of the cells that are not 0 after `steps` steps, by (x, y)."""
    n, grid = len(rule), {}
    x = y = d = 0
    for _ in range(steps):
        c = grid.get((x, y), 0)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + (0, 1, 0, -1)[d], y + (-1, 0, 1, 0)[d]
    return {cell: c for cell, c in grid.items() if c}


def redraw_walk(rule, steps, seed, walled=False, by_letter=False):
    """A slow reference for the mirror redraw of mirror.c (mode "mirror"): before a cell's first read since
    the last return its colour is redrawn within its class, and its mirror image (x, 1 - y) is given the same
    colour. Every redraw uses one random number U, and takes the colour at place floor(U * size) in the
    ascending list of its class, so that two rules can be given the same choices. Returns the poses
    (x, y, heading) at the start of each step, the number of returns, the number of returns at which the board
    was not its own mirror image, how many times a cell was read a second time within a loop (`twice`), and
    how many of those cells had been first read at an odd colour (`odd_twice`).
    walled: a cell that has never been read is left as it is, as in mirror.c's mode "walled".
    by_letter: the list of a class's colours has those that show R first, so that two rules with the same
    share of R's among the colours of each class are given the same letters."""
    import random
    rng = random.Random(seed)
    n, classes = len(rule), classes_string(rule)
    members = {q: [c for c in range(n) if classes[c] == q] for q in set(classes)}
    if by_letter:
        members = {q: sorted(mine, key=lambda c: (rule[c] != "R", c)) for q, mine in members.items()}
    grid, stamp, first, reads, visited = {}, {}, {}, {}, set()
    x = y = d = tour = returns = asymmetric = twice = odd_twice = 0
    poses = []
    for _ in range(steps):
        if (x, y, d) == (0, 0, 0):
            returns += 1
            tour += 1
            asymmetric += any(c != grid.get((cx, 1 - cy), 0) for (cx, cy), c in grid.items())
        p, m = (x, y), (x, 1 - y)
        c = grid.get(p, 0)
        fresh = p not in visited
        visited.add(p)
        if stamp.get(p) != tour:
            if not (walled and fresh):
                mine = members[classes[c]]
                c = mine[int(rng.random() * len(mine))]
                grid[m] = c
            stamp[p] = stamp[m] = tour
            first[p] = first[m] = c
            reads[p] = reads[m] = 0
        reads[p] += 1
        if reads[p] == 2:
            twice += 1
            odd_twice += first[p] % 2
        poses.append((x, y, d))
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[p] = (c + 1) % n
        x, y = x + (0, 1, 0, -1)[d], y + (-1, 0, 1, 0)[d]
    return dict(poses=poses, returns=returns, asymmetric=asymmetric, twice=twice, odd_twice=odd_twice)
