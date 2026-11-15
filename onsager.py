"""Exact results for the square-lattice Ising model, written in terms of s = 1 / tanh K.

The conjecture in this repository is that a slow ant with gate ratio s spends time at each corner in
proportion to the Ising spin-spin correlation with its home corner at tanh K = 1/s.
"""
import math


def critical_s():
    """Onsager's critical point: tanh K_c = sqrt(2) - 1."""
    return 1 + math.sqrt(2)


def kappa_square(s):
    """Mass-shell constant 2 cosh(2K) coth(2K): far from the origin the two-point function G obeys
    (sum of G over the four neighbours) = kappa * G."""
    s = float(s)
    return (s * s + 1) ** 2 / (s * (s * s - 1))


def row_factor(s):
    """Factor by which row totals of the two-point function fall per row: 1 / sinh(2K) = (s - 1/s)/2."""
    s = float(s)
    return (s - 1 / s) / 2


def _K(k):
    """Complete elliptic integral of the first kind (modulus k), by the arithmetic-geometric mean."""
    a, b = 1.0, math.sqrt(1 - k * k)
    for _ in range(60):
        a, b = (a + b) / 2, math.sqrt(a * b)
    return math.pi / (2 * a)


def nn_correlation(t):
    """Nearest-neighbour correlation <sigma sigma'> at tanh K = t (Onsager's internal energy):
    coth(2K) * (1/2 + (2 tanh^2(2K) - 1) * K(k) / pi), with k = 2 sinh(2K) / cosh^2(2K)."""
    K = math.atanh(t)
    k = min(1.0, 2 * math.sinh(2 * K) / math.cosh(2 * K) ** 2)
    if k == 1.0:
        return 1 / math.tanh(2 * K) / 2          # the elliptic integral's coefficient vanishes at criticality
    return (0.5 + (2 * math.tanh(2 * K) ** 2 - 1) * _K(k) / math.pi) / math.tanh(2 * K)
