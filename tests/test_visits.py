import numpy as np
import pytest

from antlib import visits
from reference import DX, DY


def reference_visits(rule, steps):
    n = len(rule)
    colour, count = {}, {}
    x = y = d = 0
    for _ in range(steps):
        c = colour.get((x, y), 0)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        colour[(x, y)] = (c + 1) % n
        count[(x, y)] = count.get((x, y), 0) + 1
        x += DX[d]
        y += DY[d]
    return count


def as_dict(arr, x0, y0):
    return {(x0 + int(j), y0 + int(i)): int(arr[i, j]) for i, j in zip(*np.nonzero(arr))}


def test_visit_counts_for_langton_after_10_steps_by_hand():
    # path worked out on paper: (0,0) (1,0) (1,1) (0,1) (0,0) (-1,0) (-1,-1) (0,-1) (0,0) (-1,0)
    arr, x0, y0 = visits("RL", 10)
    assert as_dict(arr, x0, y0) == {(0, 0): 3, (1, 0): 1, (1, 1): 1, (0, 1): 1,
                                    (-1, 0): 2, (-1, -1): 1, (0, -1): 1}


@pytest.mark.parametrize("rule,steps", [("RL", 12000), ("RRRRRRLL", 50000), ("RRLL", 30000), ("RLLLR", 40000)])
def test_visit_counts_match_reference(rule, steps):
    arr, x0, y0 = visits(rule, steps)
    assert as_dict(arr, x0, y0) == reference_visits(rule, steps)


def test_ant_leaving_the_counter_grid_is_an_error_not_a_wrong_answer():
    with pytest.raises(Exception):
        visits("RL", 200_000, lg=8)      # the highway runs off a 256-cell grid
