"""The ant in a closed box with a frozen exterior: a slow reference and a wrapper around the C program
`closed`. See docs/attempt.md.

The box is given as (x0, x1, y0): the columns x0 .. x1 and the rows y0 .. 0 of the upper half, together with
their mirror images in the rows 1 .. 1 - y0 (y grows downward; the mirror line is the bottom side of row 0).
Cells outside the box never change and always turn like colour 0, which must be a right turn. A state is a
mirror-symmetric colouring of the box with the ant about to start a loop: in the starting cell (0, 0),
heading up. It is given by the colours of the upper half, in the order of `cells(box)`.

Home steps are the steps that begin at (0, 0) heading up (one in each loop), at (1, 0) heading right
(`home_right`), at (1, 1) heading down (`home_down`) and at (0, 1) heading left (`home_left`).
"""
import json
import pathlib
import subprocess
from fractions import Fraction

BIN = pathlib.Path(__file__).parent / "closed"
DX, DY = (0, 1, 0, -1), (-1, 0, 1, 0)
STATS = ("loops", "steps", "home_right", "home_down", "home_left")


def cells(box):
    """The cells of the upper half of the box, row by row from the top."""
    x0, x1, y0 = box
    if x0 > 0 or x1 < 1 or y0 > 0:
        raise ValueError("the box must hold the cells (0, 0) and (1, 0)")
    return [(x, y) for y in range(y0, 1) for x in range(x0, x1 + 1)]


def _check(rule):
    if rule[0] != "R":
        raise ValueError("the exterior turns like colour 0, which must be a right turn here")


def board(box, colours):
    """The colours of all cells of the box, both halves, by (x, y)."""
    grid = {}
    for (x, y), c in zip(cells(box), colours):
        grid[(x, y)] = grid[(x, 1 - y)] = c
    return grid


def index(rule, colours):
    """The number of a state, as the C program numbers it: the first cell is the lowest digit."""
    return sum(c * len(rule) ** k for k, c in enumerate(colours))


def _next(rule, grid, pose):
    x, y, h = pose
    letter = rule[grid.get((x, y), 0)]
    h = (h + (1 if letter == "R" else 3)) % 4
    return (x + DX[h], y + DY[h], h)


def allowed(rule, box, colours):
    """The parity rule: round every corner of home's kind that touches the box, an even number of box cells
    that are odd and turn left; round every other corner whose four cells are all in the box, an even number
    that are odd and turn right."""
    _check(rule)
    grid = board(box, colours)
    x0, x1, y0 = box
    for j in range(y0 - 1, 2 - y0):
        for i in range(x0 - 1, x1 + 1):
            around = [grid[p] for p in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)) if p in grid]
            if (i + j) % 2 == 0:
                if sum(1 for c in around if c % 2 and rule[c] == "L") % 2:
                    return False
            elif len(around) == 4 and sum(1 for c in around if c % 2 and rule[c] == "R") % 2:
                return False
    return True


def labels(rule, box, colours):
    """The definition of an allowed colouring, slowly: a label 0 or 1 for every way into a box cell (x, y,
    heading), the same along each strand, such that a box cell is odd exactly when its two strands have
    different labels. None if there is none. (It is unique up to exchanging 0 and 1.)"""
    _check(rule)
    grid = board(box, colours)
    strand = {}
    for (x, y) in grid:
        for h in ((0, 2) if (x + y) % 2 == 0 else (1, 3)):
            if (x, y, h) in strand:
                continue
            pose, mine = (x, y, h), []
            while True:
                if pose[:2] in grid:
                    mine.append(pose)
                pose = _next(rule, grid, pose)
                if pose == (x, y, h):
                    break
            for p in mine:
                strand[p] = (x, y, h)
    links = {s: [] for s in set(strand.values())}
    for (x, y), c in grid.items():
        a, b = (strand[(x, y, h)] for h in ((0, 2) if (x + y) % 2 == 0 else (1, 3)))
        if a == b:
            if c % 2:
                return None
        else:
            links[a].append((b, c % 2))
            links[b].append((a, c % 2))
    label = {}
    for start in links:
        if start in label:
            continue
        label[start], stack = 0, [start]
        while stack:
            s = stack.pop()
            for t, differ in links[s]:
                if t not in label:
                    label[t] = label[s] ^ differ
                    stack.append(t)
                elif label[t] != label[s] ^ differ:
                    return None
    return {pose: label[s] for pose, s in strand.items()}


def line_range(box):
    """The numbers i of the sides of the mirror line (the bottom sides of the cells (i, 0)) whose strands touch the box."""
    x0, x1, _ = box
    return range(x0 - 1 if x0 % 2 else x0, (x1 + 1 if x1 % 2 == 0 else x1) + 1)


def line_labels(rule, box, colours, lab):
    """The labels, from `labels`, of the strands through the sides of the mirror line in `line_range(box)`."""
    grid, out = board(box, colours), []
    for i in line_range(box):
        pose = (i, 0, 0) if i % 2 == 0 else (i, 1, 2)
        while pose[:2] not in grid:
            pose = _next(rule, grid, pose)
        out.append(lab[pose])
    return out


def line_differences(rule, box, colours):
    """For consecutive sides i, i + 1 of the mirror line in `line_range(box)`: 1 if their labels differ. From the
    colours of row 0 alone: for even i, [cell i odd and left] + [cell i + 1 odd and left]; for odd i, the same
    with right. Cells outside the box count as even."""
    grid, out = board(box, colours), []
    r = line_range(box)
    for i in r[:-1]:
        letter = "L" if i % 2 == 0 else "R"
        a, b = grid.get((i, 0), 0), grid.get((i + 1, 0), 0)
        out.append(((a % 2 and rule[a] == letter) + (b % 2 and rule[b] == letter)) % 2)
    return out


def pattern(rule, box, colours):
    """[c(2,0) odd and left] + [c(3,0) odd] + [c(4,0) odd and right], mod 2; cells outside the box count as even."""
    grid = board(box, colours)
    c2, c3, c4 = grid.get((2, 0), 0), grid.get((3, 0), 0), grid.get((4, 0), 0)
    return ((c2 % 2 and rule[c2] == "L") + c3 % 2 + (c4 % 2 and rule[c4] == "R")) % 2


def loop(rule, box, colours):
    """One loop of the slow ant from the state: the new `colours` of the upper half, whether the box is
    `symmetric` afterwards, the `steps`, the three kinds of home step, the column `down` where it first
    crossed the mirror line downward, and how many of the steps began `outside` the box."""
    _check(rule)
    grid, n = board(box, colours), len(rule)
    pose, out = (0, 0, 0), dict(steps=0, home_right=0, home_down=0, home_left=0, down=None, outside=0)
    while True:
        x, y, h = pose
        out["home_right"] += pose == (1, 0, 1)
        out["home_down"] += pose == (1, 1, 2)
        out["home_left"] += pose == (0, 1, 3)
        new = _next(rule, grid, pose)
        if y == 0 and new[2] == 2 and out["down"] is None:
            out["down"] = x
        if (x, y) in grid:
            grid[(x, y)] = (grid[(x, y)] + 1) % n
        else:
            out["outside"] += 1
        out["steps"] += 1
        pose = new
        if pose == (0, 0, 0):
            break
    out["colours"] = [grid[p] for p in cells(box)]
    out["symmetric"] = all(grid[(x, y)] == grid[(x, 1 - y)] for (x, y) in grid)
    return out


def slow_census(rule, box):
    """Every allowed state and the cycles of the loop map, slowly. `agreeing` counts the states whose line labels
    all agree; each cycle has the totals of STATS over its loops, whether it holds the `blank` board, the number
    `first` of its lowest state, how many of its states are `agreeing` and how many show the three-cell `pattern`."""
    import itertools
    n, size = len(rule), len(cells(box))
    seen, cycles, total, agreeing = set(), [], 0, 0
    for colours in itertools.product(range(n), repeat=size):
        colours = list(reversed(colours))        # so that states come in the order of their numbers
        if tuple(colours) in seen or not allowed(rule, box, colours):
            continue
        cycle = dict.fromkeys(STATS, 0)
        cycle.update(blank=False, first=index(rule, colours), agreeing=0, pattern=0)
        state = colours
        while tuple(state) not in seen:
            seen.add(tuple(state))
            cycle["blank"] = cycle["blank"] or not any(state)
            cycle["agreeing"] += not any(line_differences(rule, box, state))
            cycle["pattern"] += pattern(rule, box, state)
            after = loop(rule, box, state)
            cycle["loops"] += 1
            for k in STATS[1:]:
                cycle[k] += after[k]
            state = after["colours"]
        assert state == colours
        total += cycle["loops"]
        agreeing += cycle["agreeing"]
        cycles.append(cycle)
    return dict(allowed=total, agreeing=agreeing, cycles=cycles)


def _run(*args):
    done = subprocess.run([str(BIN), *map(str, args)], capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or done.stdout.strip() or f"closed exited with {done.returncode}")
    return json.loads(done.stdout)


def census(rule, box):
    """The fast program's census: as `slow_census`, with `colourings` (all, allowed or not) and `bad` (must be 0)."""
    out = _run(rule, *box, "census")
    keys = STATS + ("blank", "first", "agreeing", "pattern")
    out["cycles"] = [dict(zip(keys, row)) for row in out["cycles"]]
    for c in out["cycles"]:
        c["blank"] = bool(c["blank"])
    return out


def orbit(rule, box, maxloops, start=0):
    """Follow the loop map from state number `start` until it comes back or `maxloops` loops have passed."""
    return _run(rule, *box, "orbit", int(maxloops), int(start))


def tally(box):
    """One loop from every allowed state of the rule RRLL, whose four colours are the four classes (even right,
    odd right, even left, odd left), added up by the number k of right-turning cells in the upper half:
    [states, steps, home_right, home_down, home_left] for k = 0 .. size. Three tallies: `all` allowed states;
    `agreeing`, those whose line labels all agree; `after`, those whose next state is agreeing."""
    return _run("RRLL", *box, "tally")


def count(tallies, a, b, which="all"):
    """The count for a rule with a pairs of R's and b pairs of L's: each class pattern stands for a^k b^(size-k)
    colourings. `which`: "all", "agreeing", "after", or "reach" (agreeing and after together)."""
    rows = [tallies[which]] if which != "reach" else [tallies["agreeing"], tallies["after"]]
    size = len(rows[0]) - 1
    tot = [sum(Fraction(row[k][i]) * a ** k * b ** (size - k) for row in rows for k in range(size + 1)) for i in range(5)]
    states, steps, right, down, left = tot
    return dict(states=states, steps=steps, home_share=(states + right + down + left) / steps, returns_share=states / steps)
