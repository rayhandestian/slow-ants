"""The ant in a closed box with a frozen exterior (closed.c, closed.py; docs/attempt.md)."""
import itertools
import random
from fractions import Fraction

import pytest

import closed

TINY = [("RRLL", (0, 1, 0)), ("RRLL", (-1, 2, 0)), ("RRLL", (0, 1, -1)), ("RRRRLL", (0, 1, 0)), ("RRRRLL", (0, 1, -1)),
        ("RRLLLL", (0, 1, -1)), ("RRLLRR", (-1, 2, 0))]


def colourings(rule, box):
    return itertools.product(range(len(rule)), repeat=len(closed.cells(box)))


def test_cells_of_a_box_are_its_upper_half_row_by_row():
    assert closed.cells((0, 1, 0)) == [(0, 0), (1, 0)]
    assert closed.cells((-1, 2, -1)) == [(-1, -1), (0, -1), (1, -1), (2, -1), (-1, 0), (0, 0), (1, 0), (2, 0)]


def test_a_box_must_hold_the_two_cells_above_home():
    with pytest.raises(ValueError):
        closed.cells((1, 2, 0))
    with pytest.raises(ValueError):
        closed.cells((0, 1, 1))


@pytest.mark.parametrize("rule,box", TINY)
def test_the_parity_rule_says_exactly_when_labels_exist(rule, box):
    """The definition: labels 0/1 on strands such that a box cell is odd exactly when its two strands differ.
    The rule: an even number of odd left-turning box cells round every corner of home's kind that touches the
    box, and an even number of odd right-turning cells round every other corner whose four cells are in the box."""
    for colours in colourings(rule, box):
        assert closed.allowed(rule, box, colours) == (closed.labels(rule, box, colours) is not None)


def test_the_parity_rule_on_random_colourings_of_a_larger_box():
    rng = random.Random(1)
    for rule, box in [("RRRRLL", (-1, 2, -1)), ("RRLL", (-2, 3, -2)), ("RRLLRRLLLL", (-1, 2, -1))]:
        hits = misses = 0
        for _ in range(1500):
            odd = [rng.random() < 0.12 for _ in closed.cells(box)]
            colours = [rng.choice([c for c in range(len(rule)) if c % 2 == o]) for o in odd]
            a = closed.allowed(rule, box, colours)
            hits += a
            misses += not a
            assert a == (closed.labels(rule, box, colours) is not None)
        assert hits > 10 and misses > 10


@pytest.mark.parametrize("rule,box", TINY)
def test_a_loop_from_an_allowed_colouring_ends_at_home_with_an_allowed_mirror_symmetric_colouring(rule, box):
    for colours in colourings(rule, box):
        if closed.allowed(rule, box, colours):
            after = closed.loop(rule, box, colours)
            assert after["symmetric"] and closed.allowed(rule, box, after["colours"])


@pytest.mark.parametrize("rule,box", TINY)
def test_the_loop_map_is_one_to_one_on_the_allowed_colourings(rule, box):
    allowed = [c for c in colourings(rule, box) if closed.allowed(rule, box, c)]
    images = {tuple(closed.loop(rule, box, c)["colours"]) for c in allowed}
    assert images == set(allowed)


@pytest.mark.parametrize("rule,box", TINY + [("RRRRLL", (-1, 4, 0))])
def test_line_differences_are_the_differences_of_the_labels_on_the_line(rule, box):
    rng = random.Random(2)
    tried = 0
    for _ in range(3000):
        colours = [rng.randrange(len(rule)) for _ in closed.cells(box)]
        lab = closed.labels(rule, box, colours)
        if lab is None:
            continue
        tried += 1
        line = closed.line_labels(rule, box, colours, lab)
        assert closed.line_differences(rule, box, colours) == [line[i] ^ line[i + 1] for i in range(len(line) - 1)]
    assert tried > 20


@pytest.mark.parametrize("rule,box", TINY)
def test_from_a_colouring_whose_line_labels_agree_two_loops_come_down_through_the_same_side_and_the_labels_agree_again(rule, box):
    """After the first of the two loops the labels differ from the rest exactly on the two sides where it crossed the line."""
    sides = list(closed.line_range(box))
    for colours in colourings(rule, box):
        if closed.allowed(rule, box, colours) and not any(closed.line_differences(rule, box, colours)):
            one = closed.loop(rule, box, colours)
            two = closed.loop(rule, box, one["colours"])
            assert one["down"] == two["down"] and one["down"] in sides and one["down"] % 2 == 1
            assert not any(closed.line_differences(rule, box, two["colours"]))
            flipped = [int(i in (0, one["down"])) for i in sides]
            assert closed.line_differences(rule, box, one["colours"]) == [a ^ b for a, b in zip(flipped, flipped[1:])]


@pytest.mark.parametrize("rule,box", [("RRLL", (0, 1, 0)), ("RRLL", (-1, 2, 0)), ("RRLL", (0, 1, -1)), ("RRRRLL", (0, 1, -1)), ("RRLLRR", (-1, 2, 0))])
def test_the_program_finds_the_cycles_the_slow_ant_finds(rule, box):
    slow = closed.slow_census(rule, box)
    fast = closed.census(rule, box)
    assert fast["allowed"] == slow["allowed"] and fast["bad"] == 0
    assert fast["agreeing"] == slow["agreeing"]
    key = lambda c: (c["first"],)
    assert sorted(fast["cycles"], key=key) == sorted(slow["cycles"], key=key)


def test_the_program_follows_one_orbit():
    slow = closed.slow_census("RRRRLL", (0, 1, -1))
    blank = next(c for c in slow["cycles"] if c["blank"])
    out = closed.orbit("RRRRLL", (0, 1, -1), 10 ** 6)
    assert out["closed"] and out["asymmetric"] == 0
    assert [out[k] for k in closed.STATS] == [blank[k] for k in closed.STATS]
    assert not closed.orbit("RRRRLL", (-1, 2, -1), 100)["closed"]


def test_the_program_refuses_a_start_that_is_not_allowed():
    with pytest.raises(RuntimeError):
        closed.orbit("RRRRLL", (0, 1, 0), 10, start=5)


@pytest.mark.parametrize("box", [(0, 1, 0), (0, 1, -1), (-1, 2, 0)])
def test_the_tally_by_right_turning_cells_gives_the_count_for_any_rule_with_those_classes(box):
    tally = closed.tally(box)
    for rule in ["RRLL", "RRRRLL", "RRLLLL", "RRRRRRLL"]:
        a, b = rule.count("R") // 2, rule.count("L") // 2
        slow = closed.slow_census(rule, box)
        total = closed.count(tally, a, b)
        assert total["states"] == slow["allowed"]
        assert total["steps"] == sum(c["steps"] for c in slow["cycles"])
        assert total["home_share"] == Fraction(sum(c["loops"] + c["home_right"] + c["home_down"] + c["home_left"] for c in slow["cycles"]), sum(c["steps"] for c in slow["cycles"]))
        assert total["returns_share"] == Fraction(slow["allowed"], sum(c["steps"] for c in slow["cycles"]))
        assert closed.count(tally, a, b, "agreeing")["states"] == slow["agreeing"] == closed.count(tally, a, b, "after")["states"]


@pytest.mark.parametrize("box", [(0, 1, -1), (-1, 2, 0), (-1, 2, -1), (-2, 3, 0)])
def test_the_loop_has_the_same_law_from_all_allowed_colourings_and_from_those_the_blank_board_can_reach(box):
    """Under the count over all allowed colourings and under the count over those whose line labels agree
    (or agree one loop later), the shares of home steps and of returns are the same fractions."""
    tally = closed.tally(box)
    for a, b in [(1, 1), (2, 1), (1, 2), (3, 1), (3, 2)]:
        every = closed.count(tally, a, b)
        for which in ("agreeing", "after", "reach"):
            part = closed.count(tally, a, b, which)
            assert part["home_share"] == every["home_share"] and part["returns_share"] == every["returns_share"]
        assert closed.count(tally, a, b, "reach")["states"] * 2 ** (len(closed.line_range(box)) // 2 - 1) == every["states"] * 2


@pytest.mark.parametrize("rule,box", [("RRLL", (-1, 2, 0)), ("RRRRLL", (-1, 2, 0)), ("RRLL", (-3, 4, 0)), ("RRRRLL", (-2, 3, 0)), ("RRLLRR", (-1, 2, 0)), ("RRLLLL", (-2, 3, 0))])
def test_in_a_strip_of_one_row_every_cycle_spends_the_same(rule, box):
    cycles = closed.census(rule, box)["cycles"]
    assert len(cycles) > 1
    assert len({tuple(c[k] for k in closed.STATS) for c in cycles}) == 1


def test_in_a_box_of_two_rows_cycles_differ_and_the_blank_one_is_not_the_average():
    out = closed.census("RRRRLL", (-1, 2, -1))
    assert out["allowed"] == 213400 and len(out["cycles"]) == 180
    kinds = {(c["loops"], c["steps"]) for c in out["cycles"]}
    assert kinds == {(7550, 61928), (390, 3240)}
    blank = next(c for c in out["cycles"] if c["blank"])
    assert (blank["loops"], blank["steps"]) == (7550, 61928)


def test_a_cycle_lies_in_the_agreeing_half_or_outside_it_and_inside_it_every_second_colouring_agrees():
    out = closed.census("RRRRLL", (-1, 2, -1))
    for c in out["cycles"]:
        assert c["agreeing"] in (0, c["loops"] // 2)
    assert sum(c["agreeing"] for c in out["cycles"]) == out["agreeing"]
    assert next(c for c in out["cycles"] if c["blank"])["agreeing"] > 0


def test_the_three_cell_pattern_shows_at_half_the_allowed_colourings_and_at_none_that_the_blank_board_can_reach():
    out = closed.census("RRRRLL", (-1, 4, 0))
    assert sum(c["pattern"] for c in out["cycles"]) * 2 == out["allowed"]
    assert all(c["pattern"] == 0 for c in out["cycles"] if c["agreeing"])


@pytest.mark.parametrize("rule,box", TINY)
def test_under_the_count_every_cell_is_read_equally_often_at_each_of_its_colours(rule, box):
    """Over all allowed states, and over those the blank board can reach, one loop from each."""
    n, where = len(rule), closed.cells(box)
    for reach in (False, True):
        reads = [[0] * n for _ in where]
        for colours in colourings(rule, box):
            if not closed.allowed(rule, box, colours):
                continue
            after = closed.loop(rule, box, colours)["colours"]
            if reach and any(closed.line_differences(rule, box, colours)) and any(closed.line_differences(rule, box, after)):
                continue
            for i, (b, a) in enumerate(zip(colours, after)):
                for k in range((a - b) % n):
                    reads[i][(b + k) % n] += 1
        for row in reads:
            assert len(set(row)) == 1 and row[0] > 0


@pytest.mark.parametrize("rule,box", TINY)
def test_under_the_count_the_turns_of_all_loops_add_up_as_the_letters_say(rule, box):
    """4 * (loops down on the right - loops down on the left) = (2 * share of R's - 1) * (steps in the box)
    + (steps outside it, which all turn right), summed over one loop from every allowed state."""
    total = Fraction(0)
    drift = Fraction(rule.count("R") - rule.count("L"), len(rule))
    for colours in colourings(rule, box):
        if closed.allowed(rule, box, colours):
            out = closed.loop(rule, box, colours)
            total += 4 * (1 if out["down"] > 0 else -1) - drift * (out["steps"] - out["outside"]) - out["outside"]
    assert total == 0


@pytest.mark.parametrize("box", [(0, 1, -1), (-1, 2, -1), (-2, 3, 0), (-2, 3, -1)])
def test_under_the_count_a_loop_is_no_longer_on_average_than_four_over_the_drift(box):
    tally = closed.tally(box)
    for a, b in [(2, 1), (3, 1), (3, 2), (5, 1), (5, 4)]:
        count = closed.count(tally, a, b)
        assert count["steps"] / count["states"] <= Fraction(4 * (a + b), a - b)
