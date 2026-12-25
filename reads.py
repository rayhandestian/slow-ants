"""What the ant reads, and in which situation: a wrapper around the C program `reads`, the summary used
by reads_check.py, and the count on a wraparound board.

The conjecture says that a slow ant spends its time according to the uniform measure on the states
that share its conserved parities. Under that measure, whatever the classes of all the cells and
wherever the ant is, the colour of the cell under the ant is uniform among the colours of its class.
Josh Miller proved (for boards that wrap around, in Lean) that this, situation by situation, is
exactly what a single ant must do for its long-run behaviour to be the measure's. See docs/reads.md."""
import pathlib
import subprocess
import tempfile
from collections import Counter

import numpy as np

from slow import colour_parities

BIN = pathlib.Path(__file__).parent / "reads"


def classes_string(rule):
    """One digit per colour: 0 odd for neither conserved parity, 1 for L's, 2 for R's, 3 for both."""
    return "".join(str(l + 2 * r) for l, r in colour_parities(rule))


def parse(path):
    out = dict(steps=None, home=None, period=None, f1=Counter(), f2=Counter(), f3=Counter())
    with open(path) as f:
        for line in f:
            tag, *rest = line.split()
            v = [int(s) for s in rest]
            if tag in ("steps", "home", "period"):
                out[tag] = v[0]
            else:
                out[tag.lower()][tuple(v[:-1])] = v[-1]
    return out


def run(rule, checkpoints, side, radius=0, wrap=False, seed=0):
    """Counts at each checkpoint (see reads.c). On a wraparound board the list stops at the checkpoint
    during which the ant returned to the empty start, and that entry covers exactly one period."""
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "reads"
        cmd = [str(BIN), rule, classes_string(rule), ",".join(str(int(c)) for c in checkpoints), str(int(side)),
               "wrap" if wrap else "open", str(int(radius)), str(int(seed)), str(out)]
        done = subprocess.run(cmd, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(done.stderr.strip() or f"reads exited with {done.returncode}")
        files = [pathlib.Path(f"{out}.{i}") for i in range(len(checkpoints))]
        return [parse(p) for p in files if p.exists()]


def spread(by_colour, classes):
    """How far the colours read are from uniform within each class of two or more colours.
    worst: the largest |share of a colour - 1/(colours in the class)|; z: worst * sqrt(reads), which
    would be of order one for independent draws."""
    rows = []
    for q in sorted(set(classes)):
        colours = [c for c, ch in enumerate(classes) if ch == q]
        reads = sum(by_colour.get(c, 0) for c in colours)
        if len(colours) < 2 or reads == 0:
            continue
        worst = max(abs(by_colour.get(c, 0) / reads - 1 / len(colours)) for c in colours)
        rows.append(dict(cls=int(q), colours=colours, reads=reads, worst=worst, z=worst * reads ** 0.5))
    return rows


def wraparound_home_share(side, t):
    """The count's share of time at home on a side x side board that wraps around, for a rule with one
    conserved parity: 1 / (sum over corners v of <s_home s_v>) in the Ising model at tanh K = t on the
    corners of one parity, each cell joining two of them. Exact, by transfer matrix across the rows of
    corners (side/2 spins in a row); side up to about 20."""
    assert side % 2 == 0 and side >= 4
    m = side // 2
    spins = 1 - 2 * ((np.arange(2 ** m)[:, None] >> np.arange(m)[None, :]) & 1)       # states x sites
    even, odd = np.ones((2 ** m, 2 ** m)), np.ones((2 ** m, 2 ** m))
    for i in range(m):
        here = spins[:, i][:, None]
        # a corner (i, y) is joined to (i-1, y+1) and (i+1, y+1); which sites those are depends on the row's parity
        even *= (1 + t * here * spins[:, i][None, :]) * (1 + t * here * spins[:, (i - 1) % m][None, :])
        odd *= (1 + t * here * spins[:, i][None, :]) * (1 + t * here * spins[:, (i + 1) % m][None, :])
    step = lambda y: even if y % 2 == 0 else odd          # from row y to row y + 1
    suffix = [None] * (side + 1)                          # suffix[r]: from row 1 + r round to row 1
    suffix[side] = np.eye(2 ** m)
    for r in range(side - 1, -1, -1):
        suffix[r] = step(1 + r) @ suffix[r + 1]
    home, total = spins[:, 0].astype(float), spins.sum(axis=1).astype(float)
    prefix, chi_z = np.eye(2 ** m), 0.0                   # prefix: from row 1 to row 1 + r
    for r in range(side):
        chi_z += np.einsum("a,ab,b,ba->", home, prefix, total, suffix[r])
        prefix = prefix @ step(1 + r)
    return float(np.trace(suffix[0]) / chi_z)


def refined_groups(rule):
    """A finer grouping than the classes: the class of a colour together with the letter it turns by."""
    return [q + rule[c] for c, q in enumerate(classes_string(rule))]


def pooled(situations, groups, least=1000):
    """Chi-square of 'the colours of a group are read equally often', summed over situations.
    situations: one {colour: reads} per situation; groups: one label per colour. A group enters for a
    situation when it has two or more colours and at least `least` reads there. For independent draws
    chi2/dof would be near 1; a difference that does not go away makes chi2 grow like the reads."""
    chi2, dof, reads = 0.0, 0, 0
    labels = sorted(set(groups))
    for by_colour in situations:
        for q in labels:
            colours = [c for c, g in enumerate(groups) if g == q]
            total = sum(by_colour.get(c, 0) for c in colours)
            if len(colours) < 2 or total < least or total == 0:
                continue
            expect = total / len(colours)
            chi2 += sum((by_colour.get(c, 0) - expect) ** 2 / expect for c in colours)
            dof += len(colours) - 1
            reads += total
    return dict(chi2=chi2, dof=dof, reads=reads)


def joint_pooled(f3, groups, least=1000):
    """The same for the four cells around home together: given the ant's heading and the group of
    each of the four colours, every combination of colours within those groups should be equally
    frequent. A situation enters when it has at least `least` reads per combination."""
    import itertools
    members = {q: [c for c, g in enumerate(groups) if g == q] for q in set(groups)}
    by_situation = {}
    for (d, *colours), k in f3.items():
        by_situation.setdefault((d,) + tuple(groups[c] for c in colours), Counter())[tuple(colours)] += k
    chi2, dof, reads = 0.0, 0, 0
    for (d, *qs), counts in sorted(by_situation.items()):
        combos = list(itertools.product(*[members[q] for q in qs]))
        total = sum(counts.values())
        if len(combos) < 2 or total < least * len(combos):
            continue
        expect = total / len(combos)
        chi2 += sum((counts.get(k, 0) - expect) ** 2 / expect for k in combos)
        dof += len(combos) - 1
        reads += total
    return dict(chi2=chi2, dof=dof, reads=reads)


def balance(situations, rule, least=1000):
    """Chi-square of 'within a class, the colours that turn left and those that turn right are read in
    proportion to their numbers', summed over situations. For a rule R..RLL this is Josh Miller's test:
    in every situation, an unmarked cell is given its mark one time in (number of R's + 1)."""
    classes = classes_string(rule)
    chi2, dof, reads = 0.0, 0, 0
    for by_colour in situations:
        for q in sorted(set(classes)):
            colours = [c for c, g in enumerate(classes) if g == q]
            letters = sorted({rule[c] for c in colours})
            total = sum(by_colour.get(c, 0) for c in colours)
            if len(letters) < 2 or total < least or total == 0:
                continue
            for letter in letters:
                mine = [c for c in colours if rule[c] == letter]
                expect = total * len(mine) / len(colours)
                chi2 += (sum(by_colour.get(c, 0) for c in mine) - expect) ** 2 / expect
            dof += 1
            reads += total
    return dict(chi2=chi2, dof=dof, reads=reads)


def letter_gap(situations, rule, least=1000):
    """How far, on average over reads, the share of left-turning colours among the reads of a class is
    from its expected value (their share of the class's colours), over the situations and classes that
    balance() uses. None if there are none."""
    classes = classes_string(rule)
    weighted, reads = 0.0, 0
    for by_colour in situations:
        for q in sorted(set(classes)):
            colours = [c for c, g in enumerate(classes) if g == q]
            left = [c for c in colours if rule[c] == "L"]
            total = sum(by_colour.get(c, 0) for c in colours)
            if not left or len(left) == len(colours) or total < least or total == 0:
                continue
            weighted += abs(sum(by_colour.get(c, 0) for c in left) - total * len(left) / len(colours))
            reads += total
    return weighted / reads if reads else None


def home_colourings(f3, groups):
    """How many colourings of the four cells around home were seen, against how many the class patterns
    seen allow. Under the count every colouring with the same heading and the same four classes is
    equally likely, so with enough reads the two numbers agree."""
    size = Counter(groups)
    patterns, seen = {}, 0
    for (d, *colours), k in f3.items():
        if k:
            seen += 1
            patterns[(d,) + tuple(groups[c] for c in colours)] = 1
    allowed = 0
    for (d, *qs) in patterns:
        ways = 1
        for q in qs:
            ways *= size[q]
        allowed += ways
    return dict(patterns=len(patterns), seen=seen, allowed=allowed, reads=sum(f3.values()))
