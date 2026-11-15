"""The resampled ant: before each knock the cell's counter is redrawn uniformly among the values that
share its conserved parities. Checked against a slow reference that uses the same random numbers."""
import numpy as np
import pytest

from antlib import resampled_visits, visits
from reference import DX, DY

MASK = (1 << 64) - 1


def splitmix64(state):
    state = (state + 0x9E3779B97F4A7C15) & MASK
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return state, z ^ (z >> 31)


def klass(rule, c, keep):
    """Which conserved parities are odd at counter value c: bit 0 for L, bit 1 for R, if kept."""
    k = 0
    if "L" in keep:
        k |= rule[:c].count("L") % 2
    if "R" in keep:
        k |= (rule[:c].count("R") % 2) << 1
    return k


def reference(rule, steps, keep, seed):
    n = len(rule)
    members = {}
    for c in range(n):
        members.setdefault(klass(rule, c, keep), []).append(c)
    cls, count = {}, {}
    x = y = d = 0
    state = seed
    for _ in range(steps):
        m = members[cls.get((x, y), 0)]
        state, z = splitmix64(state)
        c = m[((z >> 32) * len(m)) >> 32]
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        cls[(x, y)] = klass(rule, (c + 1) % n, keep)
        count[(x, y)] = count.get((x, y), 0) + 1
        x += DX[d]
        y += DY[d]
    return count


def as_dict(arr, x0, y0):
    return {(x0 + int(j), y0 + int(i)): int(arr[i, j]) for i, j in zip(*np.nonzero(arr))}


def test_classes_by_hand():
    # RRRLL: the only value with an odd number of L's before it is 4 (between the two L's).
    assert [klass("RRRLL", c, "L") for c in range(5)] == [0, 0, 0, 0, 1]
    # RRRRLL keeping both letters: R-odd after one or three R's, L-odd between the L's, never both.
    assert [klass("RRRRLL", c, "LR") for c in range(6)] == [0, 2, 0, 2, 0, 1]
    # RLRL keeping both: all four values fall in different classes.
    assert sorted(klass("RLRL", c, "LR") for c in range(4)) == [0, 1, 2, 3]


@pytest.mark.parametrize("rule,keep,steps,seed", [
    ("RRRLL", "L", 20000, 1), ("RLLLR", "R", 20000, 2), ("RRRRLL", "LR", 20000, 3),
    ("RRRRLL", "L", 20000, 4), ("RRRRRLRLRRLL", "LR", 20000, 5), ("RRLL", "LR", 5000, 6),
])
def test_resampled_visits_match_reference(rule, keep, steps, seed):
    arr, x0, y0 = resampled_visits(rule, steps, keep, seed)
    assert as_dict(arr, x0, y0) == reference(rule, steps, keep, seed)


def test_when_every_class_holds_one_value_the_resampled_ant_is_the_ant():
    a = visits("RLRL", 11000)
    b = resampled_visits("RLRL", 11000, "LR", seed=7)
    assert as_dict(*a) == as_dict(*b)


def test_seed_matters_and_is_reproducible():
    a = resampled_visits("RRRLL", 5000, "L", seed=1)
    b = resampled_visits("RRRLL", 5000, "L", seed=1)
    c = resampled_visits("RRRLL", 5000, "L", seed=2)
    assert as_dict(*a) == as_dict(*b) != as_dict(*c)


@pytest.mark.parametrize("rule,keep", [("RRRLL", "R"), ("RRRLL", "LR"), ("RRRLL", "X"), ("RRRLL", "")])
def test_a_letter_that_occurs_an_odd_number_of_times_cannot_be_kept(rule, keep):
    with pytest.raises(Exception):
        resampled_visits(rule, 100, keep, seed=1)
