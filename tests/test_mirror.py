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


def test_dilate_repeats_each_letter():
    assert mirror.dilate("RRLL", 3) == "RRRRRRLLLLLL" and mirror.dilate("RLLR", 2) == "RRLLLLRR" and mirror.dilate("RRRLL", 1) == "RRRLL"


def test_laps_of_the_reference_ant():
    found = mirror.laps("RRRRLL", 100)
    assert found[0] == [(0, 0, 0), (1, 0, 1), (1, 1, 2), (0, 1, 3)]          # the first lap circles home
    assert sum(len(lap) for lap in found) <= 100
    assert all(lap[0] == (0, 0, 0) for lap in found)


@pytest.mark.parametrize("rule,k", [("RRRRLL", 2), ("RRLLLL", 2), ("RRLL", 2), ("RRLL", 3), ("RLLR", 2)])
def test_a_rule_with_every_letter_repeated_does_each_lap_of_the_shorter_rule_that_often(rule, k):
    # Liam Welsh's lap-repetition theorem (docs/mirror.md), for rules whose runs are all even
    base = mirror.laps(rule, 20000)
    longer = mirror.laps(mirror.dilate(rule, k), 20000 * k)
    assert len(base) > 200 and len(longer) >= k * len(base)
    for i, lap in enumerate(base):
        for m in range(k):
            assert longer[k * i + m] == lap


def test_repeating_the_letters_of_a_rule_with_an_odd_run_does_not_repeat_its_laps():
    base = mirror.laps("RRRLL", 20000)
    longer = mirror.laps(mirror.dilate("RRRLL", 2), 40000)
    assert any(longer[2 * i:2 * i + 2] != [lap, lap] for i, lap in enumerate(base[:len(longer) // 2]))


def test_board_of_the_reference_ant():
    # RRRRLL circles home once in its first four steps and leaves colour 1 on the four cells it read
    assert mirror.board("RRRRLL", 4) == {(0, 0): 1, (1, 0): 1, (1, 1): 1, (0, 1): 1}
    assert mirror.board("RRRRLL", 0) == {}


@pytest.mark.parametrize("rule,k", [("RRRRLL", 2), ("RRLLLL", 2), ("RRLL", 3), ("RLLR", 2)])
def test_when_the_longer_rule_has_done_each_lap_k_times_its_colours_are_k_times_those_of_the_shorter(rule, k):
    ends, t = [], 0
    for lap in mirror.laps(rule, 20000):
        t += len(lap)
        ends.append(t)
    for t in ends[:3] + ends[len(ends) // 2:len(ends) // 2 + 2] + ends[-2:]:
        shorter = mirror.board(rule, t)
        assert mirror.board(mirror.dilate(rule, k), k * t) == {cell: k * c for cell, c in shorter.items()}


def colours_read(rule, steps):
    """The colours a slow ant reads, step by step."""
    n, grid, out = len(rule), {}, []
    x = y = d = 0
    for _ in range(steps):
        c = grid.get((x, y), 0)
        out.append(c)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + (0, 1, 0, -1)[d], y + (-1, 0, 1, 0)[d]
    return out


@pytest.mark.parametrize("rule,k", [("RRRRLL", 2), ("RRLLLL", 2), ("RRLL", 3), ("RLLR", 2)])
def test_what_the_longer_rule_reads_follows_from_the_laps_of_the_shorter(rule, k):
    # in its m-th time round a lap (m = 0 .. k-1) it reads k times the colour the cell had for the shorter rule
    # when the lap began, plus m times the visits the lap pays the cell, plus the visits so far this time round
    n, shorter, expected = len(rule), {}, []
    for lap in mirror.laps(rule, 20000):
        visits = Counter((x, y) for x, y, _ in lap)
        for m in range(k):
            so_far = Counter()
            for x, y, _ in lap:
                expected.append((k * shorter.get((x, y), 0) + m * visits[(x, y)] + so_far[(x, y)]) % (k * n))
                so_far[(x, y)] += 1
        for cell, v in visits.items():
            shorter[cell] = (shorter.get(cell, 0) + v) % n
    assert len(expected) > 15000 * k and colours_read(mirror.dilate(rule, k), len(expected)) == expected


def test_the_reference_redraw_keeps_the_board_symmetric_and_is_random():
    a, b = mirror.redraw_walk("RRRRLL", 20000, seed=1), mirror.redraw_walk("RRRRLL", 20000, seed=2)
    assert a["returns"] > 1000 and a["asymmetric"] == 0 and b["asymmetric"] == 0
    assert a["poses"] != b["poses"] and a["poses"] != [p for lap in mirror.laps("RRRRLL", 20000) for p in lap][:20000]
    assert a["poses"] == mirror.redraw_walk("RRRRLL", 20000, seed=1)["poses"]


@pytest.mark.parametrize("rule,k", [("RRRRLL", 2), ("RRLLLL", 2), ("RRLL", 2), ("RRLL", 3), ("RRLLRRLLLL", 2)])
def test_with_matched_choices_the_redraw_of_the_longer_rule_takes_the_same_steps_as_that_of_the_shorter(rule, k):
    # the two redraws are given the same random numbers, each used to pick a place in the list of a class's colours
    for seed in (3, 4):
        shorter, longer = mirror.redraw_walk(rule, 60000, seed), mirror.redraw_walk(mirror.dilate(rule, k), 60000, seed)
        assert shorter["poses"] == longer["poses"]
        # no cell first read at an odd colour is read again in the same loop, where the two rules could differ
        assert shorter["odd_twice"] == 0 and longer["odd_twice"] == 0 and shorter["twice"] > 100


def program_redraw(rule, steps, seed, walled):
    """mirror.c's modes "mirror" and "walled" over again, with its own random numbers (splitmix64, one number for
    each redraw of a class with more than one colour). Walled: a cell that has never been read is left as it is."""
    mask = (1 << 64) - 1
    state = seed

    def draw():
        nonlocal state
        state = (state + 0x9E3779B97F4A7C15) & mask
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
        return z ^ (z >> 31)

    n = len(rule)
    cls = [int(ch) for ch in reads.classes_string(rule)]
    members = {q: [c for c in range(n) if cls[c] == q] for q in set(cls)}
    grid, stamp, visited = {}, {}, set()
    x = y = d = tour = 0
    out = dict(home=0, returns=0, asymmetric=0, cells=0, f1=Counter())
    for _ in range(steps):
        p, m = (x, y), (x, 1 - y)
        if (x, y, d) == (0, 0, 0):
            out["returns"] += 1
            tour += 1
            out["asymmetric"] += any(grid.get((px, 1 - py), 0) != v for (px, py), v in grid.items())
        fresh = p not in visited
        visited.add(p)
        c = grid.get(p, 0)
        if stamp.get(p) != tour:
            mine = members[cls[c]]
            if len(mine) > 1 and not (walled and fresh):
                c = mine[draw() % len(mine)]
                grid[p] = grid[m] = c
            stamp[p] = stamp[m] = tour
        out["f1"][(x, y, d)] += 1
        out["home"] += (x, y) == HOME[d]
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[p] = (c + 1) % n
        x, y = x + DX[d], y + DY[d]
    out["cells"] = len(visited)
    return out


def same_counts(got, want, radius):
    near = {k: v for k, v in want["f1"].items() if abs(k[0]) <= radius and abs(k[1]) <= radius}
    return (all(got[k] == want[k] for k in ("home", "returns", "asymmetric", "cells")) and dict(got["f1"]) == near)


@pytest.mark.parametrize("rule", ["RRRRLL", "RRLL", "RRLLRRLLLL"])
def test_the_mirror_redraw_matches_a_slow_version_with_the_same_random_numbers(rule):
    got = mirror.run(rule, [30000], side=1024, radius=6, mode="mirror", seed=11)[0]
    assert not got["edge"] and same_counts(got, program_redraw(rule, 30000, 11, walled=False), 6)


@pytest.mark.parametrize("rule", ["RRRRLL", "RRLL", "RRLLRRLLLL"])
def test_the_walled_redraw_leaves_cells_alone_until_they_have_been_read_once(rule):
    got = mirror.run(rule, [30000], side=1024, radius=6, mode="walled", seed=11)[0]
    want = program_redraw(rule, 30000, 11, walled=True)
    assert not got["edge"] and got["asymmetric"] == 0 and same_counts(got, want, 6)
    assert not same_counts(got, program_redraw(rule, 30000, 11, walled=False), 6)


def test_the_walled_redraw_is_not_the_ant_and_depends_on_its_seed():
    a = mirror.run("RRLL", [30000], side=1024, radius=6, mode="walled", seed=1)[0]
    b = mirror.run("RRLL", [30000], side=1024, radius=6, mode="walled", seed=2)[0]
    ant = mirror.run("RRLL", [30000], side=1024, radius=6)[0]
    assert a["f1"] != b["f1"] and a["f1"] != ant["f1"] and a["up_elsewhere"] == 0


@pytest.mark.parametrize("first,second", [("RRLL", "RRRRLLRRLLLL"), ("RRRRLL", "RRRRRRLLRRLL"), ("RRLLRRLLLL", "RRRRLLLLLL"),
                                          ("RRRRLLRRLL", "RRRRRRLLLL"), ("RRRRLL", "RRLLRR")])
@pytest.mark.parametrize("walled", [False, True])
def test_two_rules_in_pairs_with_the_same_share_of_rs_have_the_same_redraw(first, second, walled):
    # each random number is used to pick a place in the list of a class's colours, those that show R first: then the
    # two redraws show the same letter at every redraw, and take the same steps
    assert first.count("R") * len(second) == second.count("R") * len(first)
    for seed in (5, 6):
        a = mirror.redraw_walk(first, 40000, seed, walled=walled, by_letter=True)
        b = mirror.redraw_walk(second, 40000, seed, walled=walled, by_letter=True)
        assert a["poses"] == b["poses"] and a["odd_twice"] == 0 == b["odd_twice"] and a["asymmetric"] == 0 == b["asymmetric"]


def test_a_different_share_of_rs_gives_a_different_redraw():
    a = mirror.redraw_walk("RRRRLL", 40000, 5, by_letter=True)
    b = mirror.redraw_walk("RRRRRRLL", 40000, 5, by_letter=True)
    assert a["poses"] != b["poses"]


def test_the_walled_reference_redraw_leaves_new_cells_alone():
    # with the wall the first loop is the ant's own: four steps round home on cells never read before
    a = mirror.redraw_walk("RRLL", 2000, 1, walled=True)
    assert a["poses"][:5] == [(0, 0, 0), (1, 0, 1), (1, 1, 2), (0, 1, 3), (0, 0, 0)]
    assert a["poses"] != mirror.redraw_walk("RRLL", 2000, 1)["poses"]
