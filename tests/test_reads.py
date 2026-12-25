"""What the ant reads, and in which situation: the C program `reads` against a slow reference."""
import itertools
from collections import Counter

import pytest

import reads
from reference import DX, DY

NEIGHBOURS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
HOME = [(0, 0), (1, 0), (1, 1), (0, 1)]          # the cell in which the ant has heading 0, 1, 2, 3 while it circles home


def reference(rule, steps, wrap=None):
    """Counts of (dx, dy, heading, colour), (neighbour classes, heading, colour) and the joint colours
    of the four cells around home, one entry per step, taken before the ant turns."""
    n = len(rule)
    cls = [int(ch) for ch in reads.classes_string(rule)]
    grid = {}

    def at(x, y):
        if wrap:
            x, y = x % wrap, y % wrap
        return grid.get((x, y), 0)

    x = y = d = 0
    f1, f2, f3, home, period = Counter(), Counter(), Counter(), 0, None
    for t in range(1, steps + 1):
        c = at(x, y)
        key = sum(cls[at(x + ex, y + ey)] << (2 * i) for i, (ex, ey) in enumerate(NEIGHBOURS))
        f1[(x, y, d, c)] += 1
        f2[(key, d, c)] += 1
        if (x, y) == HOME[d]:
            home += 1
            f3[(d,) + tuple(at(*h) for h in HOME)] += 1
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + DX[d], y + DY[d]
        if wrap:
            x, y = x % wrap, y % wrap
            if (x, y, d) == (0, 0, 0) and not any(grid.values()):
                period = t
                break
    return dict(f1=f1, f2=f2, f3=f3, home=home, period=period)


def test_classes_of_a_rule_with_one_parity():
    assert reads.classes_string("RRRLL") == "00001"


def test_classes_of_a_rule_with_two_parities():
    # colours 0..5 of RRRRLL: odd for R after one or three R's, odd for L between the two L's
    assert reads.classes_string("RRRRLL") == "020201"


def test_classes_of_a_rule_with_no_parity():
    assert reads.classes_string("RL") == "00"


@pytest.mark.parametrize("rule", ["RRRLL", "RRRRLL", "RLR", "RRRRRLRL"])
def test_open_grid_counts_match_the_reference(rule):
    want = reference(rule, 6000)
    got = reads.run(rule, [6000], side=256, radius=300)[0]
    assert got["steps"] == 6000
    assert got["home"] == want["home"]
    assert got["f1"] == want["f1"]
    assert got["f2"] == want["f2"]
    assert got["f3"] == want["f3"]


def test_window_keeps_only_cells_within_the_radius():
    want = reference("RRRLL", 6000)
    got = reads.run("RRRLL", [6000], side=256, radius=1)[0]
    assert got["f1"] == Counter({k: v for k, v in want["f1"].items() if abs(k[0]) <= 1 and abs(k[1]) <= 1})


def test_checkpoints_are_cumulative():
    a, b = reads.run("RRRLL", [2000, 6000], side=256, radius=300)
    assert a["f2"] == reference("RRRLL", 2000)["f2"]
    assert b["f2"] == reference("RRRLL", 6000)["f2"]


def test_wraparound_board_finds_the_period_of_the_empty_start():
    want = reference("RRRLL", 10**6, wrap=4)
    got = reads.run("RRRLL", [10**6], side=4, wrap=True)[0]
    assert want["period"] is not None
    assert got["period"] == want["period"] == got["steps"]
    assert got["home"] == want["home"]
    assert got["f2"] == want["f2"]
    assert got["f3"] == want["f3"]


def test_wraparound_board_without_a_period_in_reach():
    want = reference("RRRLL", 20000, wrap=6)
    got = reads.run("RRRLL", [20000], side=6, wrap=True)[0]
    assert want["period"] is None and got["period"] is None
    assert got["home"] == want["home"]
    assert got["f2"] == want["f2"]


def test_open_grid_refuses_a_board_the_ant_would_leave():
    with pytest.raises(RuntimeError):
        reads.run("RL", [20000], side=16, radius=2)          # Langton's ant builds its highway


def test_seed_zero_is_the_ant_and_a_seed_is_repeatable():
    plain = reads.run("RRRLL", [5000], side=256, radius=4)[0]
    assert plain["f2"] == reference("RRRLL", 5000)["f2"]
    a = reads.run("RRRLL", [5000], side=256, radius=4, seed=7)[0]
    b = reads.run("RRRLL", [5000], side=256, radius=4, seed=7)[0]
    c = reads.run("RRRLL", [5000], side=256, radius=4, seed=8)[0]
    assert a["f2"] == b["f2"] and a["f2"] != c["f2"] and a["f2"] != plain["f2"]


def test_redrawn_colours_are_uniform_within_their_class():
    got = reads.run("RRRRLL", [400000], side=512, radius=4, seed=3)[0]
    by_colour = Counter()
    for (key, d, c), k in got["f2"].items():
        by_colour[c] += k
    for group in ([0, 2, 4], [1, 3]):
        total = sum(by_colour[c] for c in group)
        for c in group:
            assert abs(by_colour[c] / total - 1 / len(group)) < 0.01


def test_spread_of_one_situation():
    # 40 reads of colours 0..3 in one class, 10 of colour 4 alone in its class
    rows = reads.spread({0: 13, 1: 9, 2: 10, 3: 8, 4: 10}, "00001")
    assert rows == [dict(cls=0, colours=[0, 1, 2, 3], reads=40, worst=pytest.approx(13 / 40 - 1 / 4),
                         z=pytest.approx((13 / 40 - 1 / 4) * 40 ** 0.5))]


def brute_force_share(side, t):
    """1 / (sum over corners v of <s_home s_v>) for the Ising model on the corners of one parity of a
    side x side wraparound board, each cell joining two of its corners, at tanh K = t."""
    verts = [(i, j) for i in range(side) for j in range(side) if (i + j) % 2 == 0]
    idx = {v: k for k, v in enumerate(verts)}
    edges = []
    for x in range(side):
        for y in range(side):
            a, b = ((x, y), (x + 1, y + 1)) if (x + y) % 2 == 0 else ((x + 1, y), (x, y + 1))
            edges.append((idx[(a[0] % side, a[1] % side)], idx[(b[0] % side, b[1] % side)]))
    z = s = 0.0
    for spins in itertools.product((1, -1), repeat=len(verts)):
        w = 1.0
        for a, b in edges:
            w *= 1 + t * spins[a] * spins[b]
        z += w
        s += w * spins[idx[(1, 1)]] * sum(spins)
    return z / s


def test_count_on_a_wraparound_board_against_brute_force():
    assert reads.wraparound_home_share(4, 0.25) == pytest.approx(brute_force_share(4, 0.25), rel=1e-12)
    assert reads.wraparound_home_share(4, 1 / 6) == pytest.approx(brute_force_share(4, 1 / 6), rel=1e-12)
    assert reads.wraparound_home_share(6, 0.25) == pytest.approx(brute_force_share(6, 0.25), rel=1e-10)


def test_count_on_a_large_wraparound_board_is_the_infinite_lattice_value():
    # 0.222414: the reciprocal of the Ising susceptibility at tanh K = 1/4, from the referee (docs/derivation.md).
    # At side 20 the board's own correction is about 1e-6, and it shrinks about fourfold for each two cells.
    assert reads.wraparound_home_share(20, 0.25) == pytest.approx(0.222414, abs=2e-6)


def test_pooled_chi_square_over_situations():
    one = {0: 13, 1: 9, 2: 10, 3: 8, 4: 10}                  # (9 + 1 + 0 + 4) / 10 over the four colours of class 0
    two = {0: 2, 1: 2, 2: 2, 3: 2}                           # too few reads to count
    got = reads.pooled([one, two], "00001", least=40)
    assert got == dict(chi2=pytest.approx(1.4), dof=3, reads=40)


def test_pooled_takes_any_grouping_of_the_colours():
    # colours 0..2 against colour 3 is not tested when the groups separate them
    got = reads.pooled([{0: 10, 1: 10, 2: 10, 3: 70}], ["0R", "0R", "0R", "0L", "1L"], least=1)
    assert got == dict(chi2=pytest.approx(0.0), dof=2, reads=30)


def test_refined_groups_split_a_class_by_letter():
    assert reads.refined_groups("RRRRLL") == ["0R", "2R", "0R", "2R", "0L", "1L"]


def test_joint_chi_square_at_home():
    f3 = Counter({(0, a, b, c, d): 100 for a in (0, 1) for b in (0, 1) for c in (0, 1) for d in (0, 1)})
    f3[(0, 0, 0, 0, 0)] = 132
    f3[(0, 1, 1, 1, 1)] = 68
    f3[(1, 0, 0, 0, 0)] = 5                                  # another heading, too few reads to count
    got = reads.joint_pooled(f3, "00", least=10)
    assert got == dict(chi2=pytest.approx(2 * 32 ** 2 / 100), dof=15, reads=1600)


def test_joint_chi_square_keeps_classes_apart():
    # with colour 2 alone in its class, the cells holding it are given, and only the others are tested
    f3 = Counter({(0, a, b, 2, 2): 50 for a in (0, 1) for b in (0, 1)})
    got = reads.joint_pooled(f3, "001", least=1)
    assert got == dict(chi2=pytest.approx(0.0), dof=3, reads=200)


def test_balance_between_the_letters_of_a_class():
    # class 0 of RRRLL: colours 0, 1, 2 turn right and should take 3/4 of its reads, colour 3 turns left
    got = reads.balance([{0: 13, 1: 9, 2: 10, 3: 8, 4: 10}], "RRRLL", least=40)
    assert got == dict(chi2=pytest.approx(2 ** 2 / 30 + 2 ** 2 / 10), dof=1, reads=40)


def test_balance_skips_a_class_with_one_letter():
    got = reads.balance([{0: 30, 1: 10, 2: 20, 3: 20}], "RRRR" + "LL", least=1)       # {1,3}: both R; {0,2,4}: R, R, L
    assert got == dict(chi2=pytest.approx((50 - 100 / 3) ** 2 / (100 / 3) + (0 - 50 / 3) ** 2 / (50 / 3)), dof=1, reads=50)


def test_letter_gap_is_the_mean_distance_of_the_left_turning_share_from_its_expected_value():
    one = {0: 13, 1: 9, 2: 10, 3: 8, 4: 10}          # 8 of 40 reads turn left, 1/4 expected
    two = {0: 30, 1: 30, 2: 30, 3: 30}               # 30 of 120, as expected
    assert reads.letter_gap([one], "RRRLL", least=40) == pytest.approx(0.05)
    assert reads.letter_gap([one, two], "RRRLL", least=40) == pytest.approx(0.05 * 40 / 160)
    assert reads.letter_gap([one], "RRRLL", least=41) is None


def test_home_colourings_counts_what_is_seen_against_what_the_classes_seen_allow():
    # heading 0: classes (0,0,1,1) allow 2 * 2 colourings and two are seen; heading 1: classes (1,1,1,1) allow one
    f3 = Counter({(0, 0, 0, 2, 2): 5, (0, 1, 0, 2, 2): 7, (1, 2, 2, 2, 2): 3})
    assert reads.home_colourings(f3, "001") == dict(patterns=2, seen=3, allowed=5, reads=15)
