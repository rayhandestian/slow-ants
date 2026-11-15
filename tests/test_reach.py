import pytest

from antlib import reach
from reference import DX, DY


def reference_reach(rule, steps):
    """Step count at which the ant first stands on each new extreme row / column."""
    n = len(rule)
    colour = {}
    x = y = d = 0
    ext = {"U": 0, "D": 0, "L": 0, "R": 0}
    out = {k: {} for k in ext}
    for t in range(1, steps + 1):
        c = colour.get((x, y), 0)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        colour[(x, y)] = (c + 1) % n
        x += DX[d]
        y += DY[d]
        for k, v in (("U", -y), ("D", y), ("L", -x), ("R", x)):
            if v > ext[k]:
                ext[k] = v
                out[k][v] = t
    return out


def test_first_arrivals_for_langton_by_hand():
    # path: (1,0) (1,1) (0,1) (0,0) (-1,0) (-1,-1) (0,-1) (0,0) (-1,0) (-1,1) after steps 1..10
    assert reach("RL", 10) == {"R": {1: 1}, "D": {1: 2}, "L": {1: 5}, "U": {1: 6}}


@pytest.mark.parametrize("rule,steps", [("RL", 12000), ("RRRRRRLL", 60000), ("RRRLL", 60000)])
def test_first_arrivals_match_reference(rule, steps):
    assert reach(rule, steps) == reference_reach(rule, steps)
