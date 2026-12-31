"""The count over mirror-symmetric states, computed without sampling (count_exact.py): the ant in a closed box
against the loop model and against the transfer matrix, exactly; the mirror redraw's loop chain; the strip."""
from fractions import Fraction

import pytest

import count_exact as ce
import mirror


def test_the_frozen_exterior_is_closed_and_the_loop_map_is_reversible():
    for frozen in "RL":
        box = ce.Box(0, 1, 1, frozen)
        assert box.max_frozen <= 3                         # an ant that steps out is back within three steps
        rule, n = "RRRRLL", 6
        images = set()
        for k in range(n ** 4):                            # every colouring of the four cells, symmetric or not
            g = [k // n ** i % n for i in range(4)]
            start = list(g)
            box.loop(rule, g)
            images.add(tuple(g))
            box.unloop(rule, g)
            assert g == start
        assert len(images) == n ** 4                       # the loop map is one-to-one


def test_the_closed_ant_is_the_reference_ant_while_it_stays_inside():
    rule = "RRRRLL"
    laps = mirror.laps(rule, 3000)
    cells = {(x, y) for lap in laps for x, y, _ in lap}
    box = ce.Box(min(x for x, _ in cells), max(x for x, _ in cells), max(max(1 - y, y) for _, y in cells))
    g = [0] * len(box.cells)
    for lap in laps:
        steps, home = box.loop(rule, g)
        assert steps == len(lap)
        assert home == sum((x, y, d) in ce.HOME_POSES for x, y, d in lap)
        assert g[:box.nb] == g[box.nb:] and box.certified(rule, g)
    assert g == [mirror.board(rule, sum(map(len, laps))).get(cell, 0) for cell in box.cells]


@pytest.mark.parametrize("rule, x0, x1, D, frozen", [
    ("RRRRLL", 0, 1, 1, "R"), ("RRRRLL", -1, 1, 1, "R"), ("RRRRLL", 0, 1, 2, "R"), ("RRRRLL", -1, 2, 1, "R"),
    ("RRRRLL", 0, 1, 2, "L"), ("RRRRLL", 0, 2, 2, "R"), ("RRRRRRLL", 0, 1, 2, "R"), ("RRLLRRLLLL", 0, 1, 2, "R"),
    ("RRLL", -1, 1, 2, "R")])
def test_the_ant_the_tilings_and_the_transfer_matrix_agree_exactly(rule, x0, x1, D, frozen):
    row = ce.check_box(rule, x0, x1, D, frozen)
    # the certified colourings: the blank sector of the conserved charges, closed under the loop map, a union of
    # class patterns; each tiling shown by a^R b^L 2^loops 2^(chords - 1) of them; the three sums equal
    assert row["all_equal"], row
    assert row["dynamic"] >= row["certified"]
    assert row["omega"] % 2 ** (row["chords"] - 1) == 0


def test_more_colourings_stay_symmetric_than_are_certified():
    row = ce.check_box("RRRRLL", 0, 1, 2, "R")
    assert (row["symmetric"], row["image_symmetric"], row["dynamic"], row["certified"]) == (1296, 1182, 818, 314)
    assert not row["dynamic_union_of_class_patterns"]
    assert (row["h"], row["r"]) == ("1/2", "157/1252")


def test_two_rules_with_the_same_share_of_R_give_the_same_h_and_r():
    for first, second, box in [("RRRRLLRRLL", "RRRRRRLLLL", (0, 1, 2, "R")), ("RRRRLL", "RRLLRR", (-1, 1, 1, "R")),
                               ("RRRRLL", "RRRRRRRRLLLL", (0, 1, 1, "R"))]:
        x, y = ce.check_box(first, *box), ce.check_box(second, *box)
        assert x["all_equal"] and y["all_equal"]
        assert (x["h"], x["r"]) == (y["h"], y["r"])
    # and r does not change when R and L change places, the frozen letter included: the board reflected in the
    # column of the start, x -> -x, which keeps the bottom side of the starting cell
    x, y = ce.check_box("RRRRLL", -1, 2, 1, "R"), ce.check_box("RRLLLL", -2, 1, 1, "L")
    assert x["r"] == y["r"] and x["h"] != y["h"]


def test_the_transfer_matrix_on_boxes_too_large_for_the_ant():
    for a, b, x0, x1, D, frozen in [(2, 1, -1, 2, 2, "R"), (2, 3, -2, 1, 2, "L"), (3, 2, 0, 1, 4, "R")]:
        box = ce.Box(x0, x1, D, frozen)
        tl, sp = ce.tilings(box, a, b), ce.SpinBox(box, a, b)
        tot, slow = sp.totals(), sp.totals_slow()
        for key in ("omega", "sum_steps", "sum_home"):
            assert tl[key] == tot[key] == slow[key]
    box = ce.Box(-1, 1, 1)
    assert ce.heights_brute(box, 2, 1) == {k: v for k, v in ce.SpinBox(box, 2, 1).totals().items() if k != "sides"}
    # floating point with normalised weights gives the same ratios
    h, r = ce.SpinBox(ce.Box(-1, 2, 2), 2, 1).h_r()
    hf, rf = ce.SpinBox(ce.Box(-1, 2, 2), 2, 1, exact=False).h_r()
    assert abs(hf - h) < 1e-13 and abs(rf - r) < 1e-13


@pytest.mark.parametrize("rule, x0, x1, D, frozen", [("RRRRLL", 0, 1, 1, "R"), ("RRRRLL", 0, 1, 2, "R"),
                                                     ("RRRRLL", -1, 1, 1, "L"), ("RRLLRRLLLL", 0, 1, 2, "R")])
def test_the_uniform_measure_is_stationary_for_the_mirror_redraw(rule, x0, x1, D, frozen):
    box = ce.Box(x0, x1, D, frozen)
    members = ce.brute(box, rule, collect=True)["members"]
    chain = ce.redraw_chain(box, rule, members)
    assert chain["stays"] and chain["stationary"]          # exact: every column of the matrix sums to 1
    assert chain["closed_classes"] == 1                    # and no other measure is stationary
    row, _ = ce.redraw_row(box, rule, members[0])
    assert sum(row.values()) == 1 and all(isinstance(p, Fraction) for p in row.values())
    # under the uniform measure a redrawn loop is as long, and passes home as often, as the ant's own loop
    br = ce.brute(box, rule)
    assert (chain["redraw_sum_steps"], chain["redraw_sum_home"]) == (str(br["sum_steps"]), str(br["sum_home"]))


def test_the_strip_is_the_limit_of_long_boxes():
    # the strip: heights on the line held at 0, one-point functions; the box: heights on the line free, two-point
    # functions, exact rationals. The box comes closer the longer it is.
    for a, b, top, D, near, nearer in [(2, 1, "R", 1, 1e-8, 1e-12), (2, 1, "R", 2, 2e-7, 1e-10), (2, 3, "L", 2, 5e-6, 1e-7)]:
        s = ce.strip(D, a / (a + b), top)
        h, r = ce.SpinBox(ce.Box(-14, 15, D, top), a, b).h_r()
        assert abs(float(h) - s["h"]) < near and abs(float(r) - s["r"]) < near
        h2, r2 = ce.SpinBox(ce.Box(-24, 25, D, top), a, b, exact=False).h_r()
        assert abs(h2 - s["h"]) < nearer and abs(r2 - s["r"]) < nearer
        assert abs(h2 - s["h"]) < abs(float(h) - s["h"])
    # R and L changing places: the same r
    assert abs(ce.strip(5, 3 / 5, "R")["r"] - ce.strip(5, 2 / 5, "L")["r"]) < 1e-14
    assert ce.strip(1, 2 / 3, "R")["r"] == pytest.approx(13 / 92, abs=1e-14)


def test_the_c_program_repeats_the_python_strip():
    if not ce.BIN.exists():
        pytest.skip("count_exact is not built: gcc -O3 -march=native -o count_exact count_exact.c -lm")
    for a, b, top, D in [(2, 1, "R", 1), (2, 1, "R", 6), (3, 2, "R", 7), (2, 3, "L", 6), (3, 1, "L", 5)]:
        c, py = ce.strip_c(D, a, b, top), ce.strip(D, a / (a + b), top)
        for key in ("h", "r", "pX", "pY", "steps", "home"):
            assert c[key] == pytest.approx(py[key], abs=1e-13), key


def test_extrapolation_of_a_geometric_sequence():
    xs = [0.25 + 3 * 0.6 ** D - 2 * 0.36 ** D for D in range(1, 25)]
    ex = ce.extrapolate(xs)
    assert abs(ex["twice"] - 0.25) < 1e-13 and abs(ex["ratio"] - 0.6) < 1e-4
    assert abs(ex["once"] - 0.25) > abs(ex["twice"] - 0.25)
    assert ex["raw_error"] == pytest.approx(xs[-1] - 0.25, rel=1e-3)
