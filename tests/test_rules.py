import pytest

from rules import mirror, primitive_rules


# (2^n-type Moebius count of primitive binary strings) / 2, worked out by hand
@pytest.mark.parametrize("n,count", [
    (2, 1), (3, 3), (4, 6), (5, 15), (6, 27), (7, 63),
    (8, 120), (9, 252), (10, 495), (11, 1023), (12, 2010),
])
def test_number_of_distinct_ants_per_length(n, count):
    assert len(primitive_rules(n)) == count


def test_langtons_ant_is_the_only_two_colour_ant():
    assert primitive_rules(2) == ["RL"]


def test_repeated_shorter_rules_are_excluded():
    # RLRL walks exactly like RL, so it is not a distinct ant
    assert "RLRL" not in primitive_rules(4)
    assert "RLLRLL" not in primitive_rules(6)


def test_single_turn_rules_are_excluded():
    assert "RRR" not in primitive_rules(3)


def test_only_one_of_each_mirror_pair_is_kept():
    rs = set(primitive_rules(6))
    assert all(mirror(r) not in rs for r in rs)


def test_mirror_swaps_turns():
    assert mirror("RLLR") == "LRRL"
