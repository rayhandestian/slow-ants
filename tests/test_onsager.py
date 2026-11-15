import math

import pytest

from onsager import critical_s, kappa_square, nn_correlation, row_factor


def test_nearest_neighbour_correlation_tends_to_tanh_K_at_high_temperature():
    assert nn_correlation(0.001) == pytest.approx(0.001, rel=1e-5)


def test_nearest_neighbour_correlation_at_the_critical_point_is_one_over_root_two():
    # Onsager: the critical energy per bond of the square-lattice Ising model is sqrt(2)/2
    assert nn_correlation(math.sqrt(2) - 1) == pytest.approx(1 / math.sqrt(2), abs=1e-9)


def test_mass_shell_constant_is_four_at_criticality_and_matches_hand_values():
    assert kappa_square(critical_s()) == pytest.approx(4.0)
    assert kappa_square(4) == pytest.approx(289 / 60)
    assert kappa_square(6) == pytest.approx(1369 / 210)


def test_row_factor_is_one_at_criticality_and_15_over_8_at_s_4():
    assert row_factor(critical_s()) == pytest.approx(1.0)
    assert row_factor(4) == pytest.approx(15 / 8)
    # lambda + 1/lambda = kappa / 2
    assert row_factor(6) + 1 / row_factor(6) == pytest.approx(kappa_square(6) / 2)
