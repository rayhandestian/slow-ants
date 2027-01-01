"""Laws of the paired ant that follow from the turning of its loops (docs/attempt.md).

Most of these are theorems there; the tests check them on a slow reference ant and check the fast
program against the slow one.
"""
from fractions import Fraction

import pytest

import mirror
import turning

PAIRED = ["RRLL", "RRRRLL", "RRRRRRLL", "RRLLRRLLLL", "RRRRLLRRLL", "RRLLRR", "RRLLLL", "RRRRLLLL", "RRRRRRLLRRLL"]
STEPS = 30000


@pytest.fixture(scope="module")
def facts():
    return {rule: turning.lap_facts(rule, STEPS) for rule in PAIRED}


def test_delta_is_the_least_average_turn_of_a_cell_over_its_first_reads():
    assert turning.delta("RRRRLL") == Fraction(1, 3)
    assert turning.delta("RRRRRRLL") == Fraction(1, 2)
    assert turning.delta("RRRRRRLLRRLL") == Fraction(1, 3)
    assert turning.delta("RRRRLLRRLL") == Fraction(1, 5)
    assert turning.delta("RRRRRRLLLL") == Fraction(1, 5)


def test_delta_is_none_unless_every_prefix_has_more_of_the_first_letter():
    for rule in ["RRLL", "RRLLRR", "RRLLRRLLLL", "RRLLLL", "RRRRLLLL", "RRRRLLLLRR"]:
        assert turning.delta(rule) is None


def test_delta_wants_letters_in_pairs():
    with pytest.raises(ValueError):
        turning.delta("RRRLL")
    with pytest.raises(ValueError):
        turning.delta("RLLR")


def test_drift_and_the_most_a_cell_can_be_off_it():
    # RRRRLL: sums 1 2 3 4 3 2 against k/3
    assert turning.drift("RRRRLL") == Fraction(1, 3)
    assert turning.most_off("RRRRLL") == Fraction(4) - Fraction(4, 3)
    assert turning.drift("RRLL") == 0
    assert turning.most_off("RRLL") == 2
    assert turning.drift("RRLLLL") == Fraction(-1, 3)


@pytest.mark.parametrize("rule", PAIRED)
def test_a_lap_turns_four_right_angles_clockwise_if_it_comes_down_on_the_right_and_four_the_other_way_if_on_the_left(rule, facts):
    assert len(facts[rule]) > 100
    for lap in facts[rule]:
        assert lap["down"] % 2 == 1
        assert lap["turning"] == (4 if lap["down"] > 0 else -4)


@pytest.mark.parametrize("rule", PAIRED)
def test_a_lap_crosses_the_line_downward_once(rule, facts):
    assert all(lap["crossings"] == 1 for lap in facts[rule])


@pytest.mark.parametrize("rule", PAIRED)
def test_laps_come_in_pairs_that_come_down_through_the_same_side(rule, facts):
    laps = facts[rule]
    for first, second in zip(laps[0::2], laps[1::2]):
        assert first["down"] == second["down"]


@pytest.mark.parametrize("rule", PAIRED)
def test_the_three_cell_pattern_never_occurs_at_a_return(rule, facts):
    assert all(lap["z"] == 0 for lap in facts[rule])


def test_the_three_cell_pattern_is_not_always_even_for_an_ant_whose_letters_are_not_in_pairs():
    assert any(lap["z"] for lap in turning.lap_facts("RRRLL", STEPS))


@pytest.mark.parametrize("rule", ["RRRRLL", "RRRRRRLL", "RRRRLLRRLL", "RRRRRRLLRRLL"])
def test_net_laps_are_at_least_delta_times_a_quarter_of_the_steps_at_every_return(rule, facts):
    d, steps, net = turning.delta(rule), 0, 0
    for lap in facts[rule]:
        steps += lap["length"]
        net += 1 if lap["down"] > 0 else -1
        assert 4 * net >= d * steps


@pytest.mark.parametrize("rule", PAIRED)
def test_net_laps_are_the_drift_times_a_quarter_of_the_steps_up_to_the_cells_visited(rule, facts):
    steps, net, seen = 0, 0, set()
    for lap in facts[rule]:
        steps += lap["length"]
        net += 1 if lap["down"] > 0 else -1
        seen |= lap["cells"]
        assert abs(4 * net - turning.drift(rule) * steps) <= turning.most_off(rule) * len(seen)


@pytest.mark.parametrize("rule", ["RRRRLL", "RRRRRRLL", "RRRRLLRRLL"])
def test_reads_beyond_each_distance_shrink_by_theta(rule):
    out = turning.run(rule, [10**6], side=256)[-1]
    theta = 8 / (8 + turning.delta(rule))
    beyond = turning.beyond(out["reads_by_distance"])
    assert beyond[0] * 2 == out["steps"]
    for nearer, farther in zip(beyond, beyond[1:]):
        assert farther <= theta * nearer


@pytest.mark.parametrize("rule", PAIRED)
def test_the_program_counts_what_the_slow_ant_counts(rule, facts):
    laps = facts[rule]
    steps = sum(lap["length"] for lap in laps)
    out = turning.run(rule, [steps], side=256)[-1]
    assert out["steps"] == steps
    assert out["laps"] == len(laps)
    assert out["right"] == sum(1 for lap in laps if lap["down"] > 0)
    assert out["left"] == sum(1 for lap in laps if lap["down"] < 0)
    assert out["bad_turning"] == out["bad_pairs"] == out["bad_crossings"] == out["pattern"] == 0
    cells = set().union(*(lap["cells"] for lap in laps))
    assert out["cells"] == len(cells)
    by_distance = {}
    for lap in laps:
        for x, y, _ in lap["path"]:
            if y <= 0:
                r = max(x - 1, -x, -y)
                by_distance[r] = by_distance.get(r, 0) + 1
    assert out["reads_by_distance"] == [by_distance.get(r, 0) for r in range(max(by_distance) + 1)]
    assert out["radius"] == max(by_distance)
    rights = sum(1 for lap in laps for turn in lap["turns"] if turn == 1)
    assert out["right_turns"] == rights


def test_the_program_reports_at_the_first_return_at_or_after_each_checkpoint():
    rows = turning.run("RRRRLL", [1000, 5000], side=128)
    assert [row["checkpoint"] for row in rows] == [1000, 5000]
    assert 1000 <= rows[0]["steps"] < 1100 and 5000 <= rows[1]["steps"] < 5200


def test_the_program_sees_an_ant_whose_laps_break_the_laws():
    out = turning.run("RRRLL", [20000], side=256)[-1]
    assert out["bad_pairs"] > 0 or out["bad_turning"] > 0 or out["bad_crossings"] > 0 or out["pattern"] > 0


def distance(x, y):
    return max(x - 1, -x, -y)


@pytest.mark.parametrize("rule", PAIRED)
def test_a_loop_reads_no_cell_more_than_one_beyond_the_farthest_read_before(rule, facts):
    far = 0
    for lap in facts[rule]:
        new = max(distance(x, y) for x, y, _ in lap["path"] if y <= 0)
        assert new <= far + 1
        far = max(far, new)
    assert far >= 3


@pytest.mark.parametrize("rule", PAIRED)
def test_the_farthest_cell_read_is_no_farther_than_k_plus_the_reads_on_ring_k(rule, facts):
    far, ring = 0, {}
    for lap in facts[rule]:
        for x, y, _ in lap["path"]:
            if y <= 0:
                ring[distance(x, y)] = ring.get(distance(x, y), 0) + 1
        far = max(ring)
        assert all(far <= k + ring.get(k, 0) for k in range(far + 1))


def test_ring_inequality_is_checked_for_every_pair_of_rings():
    assert turning.rings_ok("RRRRLL", [100, 10, 1])
    assert not turning.rings_ok("RRRRLL", [1, 1000, 1])
    assert not turning.rings_ok("RRRRLL", [0, 0, 0, 500])


@pytest.mark.parametrize("rule", [rule for rule in PAIRED if turning.drift(rule) != 0])
def test_the_reads_between_two_rings_are_bounded_by_the_reads_on_the_two(rule):
    for row in turning.run(rule, [10 ** 4, 10 ** 5, 10 ** 6], side=512):
        assert turning.rings_ok(rule, row["reads_by_distance"])


def test_the_long_runs_of_turning_check_satisfy_the_ring_inequality_at_every_checkpoint():
    """Worked out from the data file after the run; the inequality was proved after the predictions were written."""
    import json
    import pathlib
    data = json.loads((pathlib.Path(__file__).parent.parent / "data" / "turning.json").read_text())
    rules = [rule for rule in data["rules"] if turning.drift(rule) != 0]
    assert len(rules) == 8
    for rule in rules:
        rows = data["rules"][rule]["rows"]
        assert len(rows) >= 4
        for row in rows:
            assert turning.rings_ok(rule, row["reads_by_distance"])


@pytest.mark.parametrize("a", [4, 5, 8, 12])
def test_with_rare_lefts_the_reads_beyond_each_ring_shrink_by_three_over_a(a):
    rule = "R" * (2 * a) + "LL"
    for row in turning.run(rule, [10 ** 5, 10 ** 6, 10 ** 7], side=256):
        beyond = turning.beyond(row["reads_by_distance"])
        for nearer, farther in zip(beyond, beyond[1:]):
            assert a * farther <= 3 * nearer


@pytest.mark.parametrize("a", [2, 3, 5, 6])
def test_with_rare_lefts_the_share_of_time_at_home_is_one_less_twice_the_share_of_lefts_to_first_order(a):
    rule, steps = "R" * (2 * a) + "LL", 10 ** 7
    out = mirror.run(rule, [steps], side=256)[0]
    share, eps, eta = Fraction(out["home"], out["steps"]), Fraction(1, a + 1), Fraction(1, a * (a + 1))
    slack = Fraction(8 * out["cells"] + 40, out["steps"])        # the cells read so far, and one loop
    assert 1 - 2 * eps - Fraction(9, 2) * eta - slack <= share <= 1 - 2 * eps + Fraction(21, 2) * eta + slack


@pytest.mark.parametrize("rule", ["RRRRLL", "RRLLRRLLLL", "RRLL"])
@pytest.mark.parametrize("walled", [False, True])
def test_the_loops_of_the_randomised_ants_come_in_pairs_too(rule, walled):
    for seed in (1, 2):
        poses = mirror.redraw_walk(rule, 20000, seed, walled=walled)["poses"]
        down = [a[0] for a, b in zip(poses, poses[1:]) if a[1] == 0 and b[1] == 1]
        assert len(down) > 50
        assert all(first == second for first, second in zip(down[0::2], down[1::2]))


@pytest.mark.parametrize("rule", PAIRED)
def test_an_excursion_outside_a_box_turns_at_most_eight_right_angles_and_follows_a_read_on_the_edge(rule, facts):
    """Lemma 4: for every box, the stretches of an arc outside it; and no more stretches than reads on its edge."""
    most = 0
    for lap in facts[rule][:1500]:
        arc = [(distance(x, y), 1 if turn == 1 else -1) for (x, y, _), turn in zip(lap["path"], lap["turns"]) if y <= 0]
        for r in range(max(d for d, _ in arc)):
            runs, total, inside_before = [], None, 0
            for d, eps in arc:
                if d > r:
                    total = eps if total is None else total + eps
                elif total is not None:
                    runs.append(total)
                    total = None
            if total is not None:
                runs.append(total)
            assert all(abs(t) <= 8 for t in runs)
            assert len(runs) <= sum(1 for d, _ in arc if d == r)
            most = max([most] + [abs(t) for t in runs])
    assert most >= 2


@pytest.mark.parametrize("rule", PAIRED)
def test_the_net_turning_of_an_excursion_outside_a_box_is_one_to_four_right_angles(rule, facts):
    """The remark after Lemma 4: the turns of an excursion add up to 1, 2, 3 or 4, to the right or to the left."""
    seen = set()
    for lap in facts[rule][:1500]:
        arc = [(distance(x, y), 1 if turn == 1 else -1) for (x, y, _), turn in zip(lap["path"], lap["turns"]) if y <= 0]
        for r in range(max(d for d, _ in arc)):
            total = None
            for d, eps in arc + [(0, 0)]:
                if d > r:
                    total = eps if total is None else total + eps
                elif total is not None:
                    seen.add(abs(total))
                    total = None
    assert seen <= {1, 2, 3, 4}
    assert {1, 2} <= seen


def test_the_long_runs_of_turning_check_shrink_by_the_smaller_theta_of_the_remark_after_lemma_4():
    """With 4 in place of 8: reads beyond each ring are at most 4 / (4 + delta) of those beyond the ring before."""
    import json
    import pathlib
    data = json.loads((pathlib.Path(__file__).parent.parent / "data" / "turning.json").read_text())
    rules = [rule for rule in data["rules"] if turning.delta(rule) is not None]
    assert len(rules) == 5
    for rule in rules:
        theta = Fraction(4) / (4 + turning.delta(rule))
        for row in data["rules"][rule]["rows"]:
            a = turning.beyond(row["reads_by_distance"])
            assert all(far <= theta * near for near, far in zip(a, a[1:]))
