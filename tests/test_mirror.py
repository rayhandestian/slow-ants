"""The mirror symmetry of ants whose runs are all even: the C program `mirror` against a slow reference."""
from collections import Counter

import pytest

import mirror
import reads
from reference import DX, DY

NEIGHBOURS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
HOME = [(0, 0), (1, 0), (1, 1), (0, 1)]


def reference(rule, steps):
    """The plain ant. The mirror line is the bottom side of the starting cell: (x, y) <-> (x, 1 - y)."""
    n = len(rule)
    cls = [int(ch) for ch in reads.classes_string(rule)]
    grid = {}
    at = lambda x, y: grid.get((x, y), 0)
    x = y = d = 0
    out = dict(home=0, returns=0, asymmetric=0, up_elsewhere=0, down=0, cells=0, f1=Counter(), f2=Counter(), f3=Counter())
    visited = set()
    for _ in range(steps):
        if (x, y, d) == (0, 0, 0):
            out["returns"] += 1
            out["asymmetric"] += any(at(px, 1 - py) != v for (px, py), v in grid.items())
        out["up_elsewhere"] += (y == 0 and d == 0 and x != 0)
        out["down"] += (y == 1 and d == 2)
        visited.add((x, y))
        out["cells"] = len(visited)
        c = at(x, y)
        key = sum(cls[at(x + ex, y + ey)] << (2 * i) for i, (ex, ey) in enumerate(NEIGHBOURS))
        out["f1"][(x, y, d)] += 1
        out["f2"][(0 if y <= 0 else 1, key, d, c)] += 1
        if (x, y) == HOME[d]:
            out["home"] += 1
            out["f3"][(d,) + tuple(at(*h) for h in HOME)] += 1
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + DX[d], y + DY[d]
    return out


@pytest.mark.parametrize("rule", ["RRRRLL", "RRLLRRLLLL", "RRRLL", "RLR"])
def test_the_ant_matches_the_reference(rule):
    want = reference(rule, 5000)
    got = mirror.run(rule, [5000], side=256, radius=300)[0]
    assert got["steps"] == 5000 and not got["edge"]
    for name in ("home", "returns", "asymmetric", "up_elsewhere", "down", "cells", "f1", "f2", "f3"):
        assert got[name] == want[name], name


def test_an_all_even_ant_is_symmetric_at_every_return_and_a_one_parity_ant_is_not():
    even = mirror.run("RRRRLL", [200000], side=256, radius=0)[0]
    one = mirror.run("RRRLL", [200000], side=256, radius=0)[0]
    assert even["returns"] > 10000 and even["asymmetric"] == 0 and even["up_elsewhere"] == 0
    assert even["down"] in (even["returns"] - 1, even["returns"])      # one crossing down in each loop
    assert one["returns"] > 5000 and one["asymmetric"] > one["returns"] // 2


def test_window_and_checkpoints():
    want2, want5 = reference("RRRRLL", 2000), reference("RRRRLL", 5000)
    a, b = mirror.run("RRRRLL", [2000, 5000], side=256, radius=1)
    assert a["f2"] == want2["f2"] and b["f2"] == want5["f2"]
    assert b["f1"] == Counter({k: v for k, v in want5["f1"].items() if abs(k[0]) <= 1 and abs(k[1]) <= 1})


def test_a_run_that_reaches_the_edge_stops_and_says_so():
    got = mirror.run("RL", [10 ** 6], side=64, radius=0)[0]       # Langton's ant leaves a board this small
    assert got["edge"] and got["steps"] < 10 ** 6


def test_plain_redraw_is_the_yardstick_of_reads():
    a = mirror.run("RRRRLL", [20000], side=256, radius=0, mode="plain", seed=7)[0]
    b = reads.run("RRRRLL", [20000], side=256, radius=0, seed=7)[0]
    assert a["home"] == b["home"] and a["f3"] == b["f3"]
    assert a["asymmetric"] > 0


def test_mirror_redraw_keeps_every_return_symmetric_and_is_repeatable():
    a = mirror.run("RRRRLL", [200000], side=256, radius=0, mode="mirror", seed=7)[0]
    b = mirror.run("RRRRLL", [200000], side=256, radius=0, mode="mirror", seed=7)[0]
    c = mirror.run("RRRRLL", [200000], side=256, radius=0, mode="mirror", seed=8)[0]
    ant = mirror.run("RRRRLL", [200000], side=256, radius=0)[0]
    assert a["returns"] > 10000 and a["asymmetric"] == 0 and a["up_elsewhere"] == 0
    assert a["f2"] == b["f2"] and a["f2"] != c["f2"] and a["f2"] != ant["f2"]


def test_mirror_redraw_draws_first_visits_uniformly_within_the_class():
    # in the upper half an ant reads a cell of the class {0, 2, 4} only on its first visit of the loop
    got = mirror.run("RRRRLL", [400000], side=256, radius=0, mode="mirror", seed=3)[0]
    by_colour = Counter()
    for (half, key, d, c), k in got["f2"].items():
        if half == 0:
            by_colour[c] += k
    total = by_colour[0] + by_colour[2] + by_colour[4]
    for c in (0, 2, 4):
        assert abs(by_colour[c] / total - 1 / 3) < 0.01


def test_all_runs_even_read_cyclically():
    assert mirror.even_runs("RRRRLL") and mirror.even_runs("RLLR") and mirror.even_runs("RRLLRRLLLL")
    assert not mirror.even_runs("RRRLL") and not mirror.even_runs("RRRRRLRL") and not mirror.even_runs("RRRR")


def test_count_of_colourings_around_home_for_two_runs():
    # Opus's count: by heading up, right, down, left
    assert mirror.home_colourings_count(4, 2) == [36, 32, 31, 32]
    assert mirror.home_colourings_count(6, 2) == [64, 59, 57, 59]
    assert mirror.home_colourings_count(4, 6) == [100, 76, 79, 76]


def test_two_sample_chi_square():
    # two tables with the same shares give 0; a known 2 x 2 case by hand
    assert mirror.two_sample({"a": 10, "b": 30}, {"a": 20, "b": 60}, least=1) == dict(chi2=pytest.approx(0.0), dof=1)
    got = mirror.two_sample({"a": 30, "b": 70}, {"a": 50, "b": 50}, least=1)
    # pooled share of a is 0.4: (0.3 - 0.5)^2 / (0.4 * (1/100 + 1/100)) + the same for b with 0.6
    assert got == dict(chi2=pytest.approx(0.04 / 0.008 + 0.04 / 0.012), dof=1)
    assert mirror.two_sample({"a": 30, "b": 70, "c": 1}, {"a": 50, "b": 50}, least=5)["dof"] == 1


def loops(rule, steps):
    """The cells visited, in order, in each completed loop from the start back to the start."""
    n, grid = len(rule), {}
    x = y = d = 0
    out, current = [], []
    for t in range(steps):
        if (x, y, d) == (0, 0, 0) and t:
            out.append(current)
            current = []
        current.append((x, y))
        c = grid.get((x, y), 0)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + DX[d], y + DY[d]
    return out


@pytest.mark.parametrize("rule", ["RRRRLL", "RRLLRRLLLL", "RLLR", "RRLL"])
def test_each_loop_of_an_all_even_ant_is_a_half_loop_and_its_mirror_image_backwards(rule):
    found = loops(rule, 30000)
    assert len(found) > 300
    for cells in found:
        half = len(cells) // 2
        assert len(cells) % 2 == 0
        assert all(y <= 0 for x, y in cells[:half]) and all(y >= 1 for x, y in cells[half:])
        assert cells[half:] == [(x, 1 - y) for x, y in reversed(cells[:half])]


def test_common_factor_of_the_runs():
    assert mirror.run_gcd("RRRRLL") == 2 and mirror.run_gcd("RRLLRRLLLL") == 2
    assert mirror.run_gcd("RRRRRRRRLLLL") == 4 and mirror.run_gcd("RRLLLLRRRRRR") == 4 and mirror.run_gcd("RRRRLLLL") == 4
    assert mirror.run_gcd("RRRRRRLLLLLL") == 6
    assert mirror.run_gcd("RRRLL") == 1 and mirror.run_gcd("RLLR") == 2
