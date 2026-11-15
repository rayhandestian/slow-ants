"""The estimators of the factor by which visits fall per row, on profiles whose answer is known."""
import numpy as np
import pytest

from rules import cyclic_word
from slow import profiles, side_factors, window_factor


def geometric(peak, factor, rows):
    return peak * float(factor) ** -np.arange(rows)


def test_window_factor_is_exact_on_a_geometric_profile():
    assert window_factor(geometric(1e9, 1.875, 30)) == pytest.approx(1.875, rel=1e-12)
    assert window_factor(geometric(1e9, 1.15, 60), first=8, last=17) == pytest.approx(1.15, rel=1e-12)


def test_window_factor_ignores_a_fixed_number_of_stray_visits_far_out():
    # An ant that wandered early leaves about the same few thousand visits in every far row. They pass
    # an absolute floor of 10^4 once the run is long, and a median of successive ratios over all such
    # rows is pulled down by them. A weighted fit over rows 3 to 12 is not.
    lam = 1.1932
    clean = geometric(2e7, lam, 120)
    stray = np.where(np.arange(120) >= 25, 9000.0, 0.0)
    totals = clean + stray
    assert window_factor(totals) == pytest.approx(lam, rel=2e-4)
    far = totals[totals >= 1e4]
    old = np.median((far[:-1] / far[1:])[2:])                 # the estimator this replaces
    assert old < lam * 0.99


def test_window_factor_drops_rows_below_the_floor_and_needs_three_rows():
    steep = geometric(1e8, 6.5, 30)                           # rows 3, 4, 5 hold 3.6e5, 5.6e4, 8.6e3; row 6 is 1.3e3
    assert window_factor(steep, floor=5e3) == pytest.approx(6.5, rel=1e-9)
    assert np.isnan(window_factor(steep, floor=1e5))          # only one row left
    assert np.isnan(window_factor(np.array([5.0, 3.0, 1.0])))


def test_window_factor_weights_rows_by_their_counts():
    # two regimes: factor 2 over rows 3 to 6, factor 3 beyond; the busy near rows dominate
    totals = np.concatenate([1e9 * 2.0 ** -np.arange(7), 1e9 * 2.0 ** -6 * 3.0 ** -np.arange(1, 10)])
    assert 2.0 < window_factor(totals) < 2.2


def test_profiles_run_outward_from_the_busiest_row_and_column():
    arr = np.zeros((5, 7), dtype=np.uint64)
    arr[1, 2] = 100                                           # busiest row 1, busiest column 2
    arr[0, 2] = 30
    arr[3, 2] = 7
    arr[1, 5] = 4
    p = profiles(arr)
    assert list(p["up"]) == [104, 30]
    assert list(p["down"]) == [104, 0, 7, 0]
    assert list(p["left"]) == [137, 0, 0]
    assert list(p["right"]) == [137, 0, 0, 4, 0]


def test_side_factors_recover_a_known_geometric_profile():
    # synthetic visit counts: rows fall by exactly 3 per row upward and 2 per row downward,
    # columns by 5 to the left and 4 to the right, from a peak of 10^12
    ys, xs = np.mgrid[-9:10, -9:10]
    rows = np.where(ys <= 0, 3.0 ** ys, 2.0 ** -ys)          # y negative = up
    cols = np.where(xs <= 0, 5.0 ** xs, 4.0 ** -xs)
    arr = np.rint(1e12 * rows * cols).astype(np.uint64)
    f = side_factors(arr)
    assert f["up"] == pytest.approx(3, rel=1e-3)
    assert f["down"] == pytest.approx(2, rel=1e-3)
    assert f["left"] == pytest.approx(5, rel=1e-3)
    assert f["right"] == pytest.approx(4, rel=1e-3)


def test_cyclic_word_identifies_rotations_and_mirror_images():
    # RRRLL, its rotations, and the same with L and R exchanged are one ant from different uniform starts
    same = ["RRRLL", "RRLLR", "RLLRR", "LLRRR", "LRRRL", "LLLRR", "RLLLR", "RRLLL"]
    assert len({cyclic_word(r) for r in same}) == 1
    assert cyclic_word("RRRLL") != cyclic_word("RRLRL")
    assert cyclic_word("RL") == cyclic_word("LR")
