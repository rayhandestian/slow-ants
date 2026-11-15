from fractions import Fraction as F

import pytest

from slow import all_runs_even, even_row_fit, gate_ratio


# Each expected value is worked out by hand from the definition: pair up consecutive
# occurrences of the "open" letter cyclically as (out, back); with b open letters,
# I other letters enclosed inside pairs and O outside, s = (O + b/2) / (I + b/2),
# taking the best of the two pairings and of the two choices of open letter.
@pytest.mark.parametrize("rule,s", [
    ("RRRRRLL", F(6)),            # 5 closed + 1 opening knock from the near side, 1 return from the far side
    ("RRRRRLLLL", F(7, 2)),       # two out-and-back pairs: (5 + 2) / (0 + 2)
    ("RRRRRRLRL", F(7, 2)),       # the pair L R L encloses one R: (6 + 1) / (1 + 1)
    ("RRLLL", F(4)),              # R is the open letter here: (3 + 1) / (0 + 1)
    ("RRRLLRRRRLL", F(9, 2)),     # (7 + 2) / (0 + 2); the other pairing gives 2/9
    ("RLR", F(2)),                # the two R's are cyclic neighbours: (1 + 1) / (0 + 1)
    ("RRLL", F(3)),
    ("RRL", F(2)),                # R as the open letter: (1 + 1) / (0 + 1)
    ("RLRLR", F(3, 2)),           # L as the open letter, the pair encloses one R: (2 + 1) / (1 + 1)
    ("RLLRRR", F(5)),             # a rotation of RRRRLL: same cyclic word, same s
])
def test_gate_ratio_by_hand(rule, s):
    assert gate_ratio(rule) == s


@pytest.mark.parametrize("rule", ["RL", "RRRLLL", "RRRL", "RRRRRL"])     # both letter counts odd
def test_no_gate_ratio_when_neither_letter_occurs_an_even_number_of_times(rule):
    assert gate_ratio(rule) is None


def test_gate_ratio_is_the_same_for_mirror_images():
    assert gate_ratio("LLLLLRR") == gate_ratio("RRRRRLL")


@pytest.mark.parametrize("rule,even", [("RRRRLL", True), ("RLLRRR", True), ("RRRLL", False), ("RRRRRRLRL", False), ("RRLLRRLLLL", True)])
def test_all_runs_even_reads_the_rule_cyclically(rule, even):
    assert all_runs_even(rule) is even


def test_even_row_fit_matches_its_defining_quadratic():
    # lambda (lambda - 1) = (s - 3)(s + 1) / 4, so s = 5 gives lambda = (1 + sqrt(13)) / 2
    assert even_row_fit(5) == pytest.approx((1 + 13 ** 0.5) / 2)
    assert even_row_fit(3) == pytest.approx(1.0)        # RRLL: no geometric falloff at all


# --- the ratio for one choice of open letter ---------------------------------------------------

from slow import THRESHOLD, gate_ratio_of                                           # noqa: E402


def test_gate_ratio_of_each_letter_by_hand():
    # RRRRLL. L open: one pair, nothing inside, four R's outside: (4+1)/(0+1) = 5.
    assert gate_ratio_of("RRRRLL", "L") == F(5)
    # R open: pairs (R1,R2),(R3,R4) enclose nothing; the two L's are outside: (2+2)/(0+2) = 2.
    assert gate_ratio_of("RRRRLL", "R") == F(2)
    # RRL: two R's, cyclically adjacent pair with L outside: (1+1)/(0+1) = 2. One L: no pairing.
    assert gate_ratio_of("RRL", "R") == F(2)
    assert gate_ratio_of("RRL", "L") is None
    # RRLL is the same from both sides.
    assert gate_ratio_of("RRLL", "L") == gate_ratio_of("RRLL", "R") == F(3)


def test_gate_ratio_is_the_larger_of_the_two_letters():
    for rule in ["RRRRLL", "RRL", "RRLL", "RRRLLRLL", "RLRLR", "RRRRRLRL"]:
        both = [s for s in (gate_ratio_of(rule, "L"), gate_ratio_of(rule, "R")) if s is not None]
        assert gate_ratio(rule) == max(both)


def test_a_long_rule_with_an_odd_run_can_be_above_threshold_from_both_sides():
    # The mathematical referee's example, 24 letters. R's at 0, 2 and 13 to 22: with the pairs (R0, R2),
    # (R13, R14), ..., (R21, R22) one L is enclosed and eleven are outside: (11 + 6) / (1 + 6) = 17/7.
    # L's at 1, 3 to 12 and 23: with the pairs (L23, L1), (L3, L4), ..., (L11, L12) one R is enclosed
    # and eleven are outside: 17/7 again.
    rule = "RLRLLLLLLLLLLRRRRRRRRRRL"
    assert len(rule) == 24 and not all_runs_even(rule)
    assert gate_ratio_of(rule, "R") == gate_ratio_of(rule, "L") == F(17, 7)
    assert F(17, 7) > THRESHOLD


# --- conserved parities ---------------------------------------------------------------------------

from slow import parity_classes                                          # noqa: E402


def test_parity_classes_by_hand():
    # RRRLL: three R's, so only the parity of L's is conserved. Colour 4 (between the L's) is L-odd.
    assert parity_classes("RRRLL") == dict(keep="L", n00=4, nL=1, nR=0, nLR=0)
    # RLLLR: only R is conserved. Colours 1 to 4 have one parity and colour 0 the other; the rarer is called odd.
    assert parity_classes("RLLLR") == dict(keep="R", n00=4, nL=0, nR=1, nLR=0)
    # RLLR is RRLL started mid-run: the same split as RRLL once the rarer parity is called odd.
    assert parity_classes("RLLR") == parity_classes("RRLL") == dict(keep="LR", n00=2, nL=1, nR=1, nLR=0)
    # RRRRLL: both. R-odd: colours 1 and 3. L-odd: colour 5. Never both.
    assert parity_classes("RRRRLL") == dict(keep="LR", n00=3, nL=1, nR=2, nLR=0)
    # RRRRRLRL: both. L-odd: 6, 7. R-odd: 1, 3, 5, 6. So 6 is both, 7 is L only, 1 3 5 are R only.
    assert parity_classes("RRRRRLRL") == dict(keep="LR", n00=3, nL=1, nR=3, nLR=1)
    # RRRRRLRLRRLL: L-odd 6, 7, 11; R-odd 1, 3, 5, 6, 9.
    assert parity_classes("RRRRRLRLRRLL") == dict(keep="LR", n00=5, nL=2, nR=4, nLR=1)
    # RL: nothing is conserved.
    assert parity_classes("RL") == dict(keep="", n00=2, nL=0, nR=0, nLR=0)


def test_all_even_rules_have_exclusive_parities_and_n00_equal_to_the_other_two():
    from rules import primitive_rules
    for n in range(4, 13):
        for rule in primitive_rules(n):
            p = parity_classes(rule)
            if all_runs_even(rule):
                assert p["keep"] == "LR" and p["nLR"] == 0 and p["n00"] == p["nL"] + p["nR"]
                assert 2 * p["nL"] == rule.count("L") and 2 * p["nR"] == rule.count("R")
            elif p["keep"] == "LR":
                assert not (p["nLR"] == 0 and p["n00"] == p["nL"] + p["nR"])   # only all-even rules give Potts weights


def test_one_parity_classes_give_the_gate_ratio():
    # with one conserved letter, (colours with that parity even) / (odd) is the gate ratio
    for rule in ["RRRLL", "RRRRRLL", "RRRRRLLLL", "RLLLR", "RRRRRRLRL"]:
        p = parity_classes(rule)
        assert gate_ratio(rule) == F(p["n00"], p["nL"] + p["nR"])


from slow import parity_kind                                             # noqa: E402


def test_parity_kind_by_hand():
    assert parity_kind("RL") == "no parity"                              # one R, one L
    assert parity_kind("RRRLLL") == "no parity"                          # three of each
    assert parity_kind("RRRLL") == "one parity"
    assert parity_kind("RLLLR") == "one parity"
    assert parity_kind("RRRRRLRL") == "two parities, independent"        # classes 3, 1, 3, 1: 1 * 3 == 3 * 1
    assert parity_kind("RRRRRLRLRRLL") == "two parities, coupled"        # classes 5, 2, 4, 1: 2 * 4 != 5 * 1
    assert parity_kind("RRRRLL") == "two parities, all runs even"
    assert parity_kind("RLLR") == "two parities, all runs even"


def test_the_referees_long_rule_has_coupled_parities_with_self_dual_weights():
    p = parity_classes("RLRLLLLLLLLLLRRRRRRRRRRL")
    assert (p["n00"], p["nL"], p["nR"], p["nLR"]) == (11, 6, 6, 1)
    assert parity_kind("RLRLLLLLLLLLLRRRRRRRRRRL") == "two parities, coupled"
    # the three distinct weights of the symmetric Ashkin-Teller model, and the referee's self-duality condition
    w0, w1, w3 = p["n00"] + p["nL"], p["n00"] - p["nL"], p["nR"] + p["nLR"]
    assert (w0, w1, w3) == (17, 5, 7) and w0 == 2 * w1 + w3


def test_two_parity_weights_are_always_symmetric():
    # n00 + nLR = nL + nR = n/2, hence W(+,-) = n00 - nL equals W(-,-) = nR - nLR; and the weights
    # factorise (nL * nR == n00 * nLR) exactly when one letter's gate ratio is 1
    from rules import primitive_rules
    for n in range(4, 13):
        for rule in primitive_rules(n):
            p = parity_classes(rule)
            if p["keep"] == "LR":
                assert p["n00"] + p["nLR"] == p["nL"] + p["nR"] == n // 2
                assert p["n00"] - p["nL"] == p["nR"] - p["nLR"]
                independent = p["nL"] * p["nR"] == p["n00"] * p["nLR"]
                assert independent == (1 in (gate_ratio_of(rule, "L"), gate_ratio_of(rule, "R")))
