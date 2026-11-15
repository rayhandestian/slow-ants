"""Exact checks, on a planar graph small enough to enumerate, of what two conserved parities count.

When both letters occur an even number of times a cell carries two parities. Cells that are L-odd
form a set H_L of edges of the graph G of corners; cells that are R-odd form a set H_R of edges of
the dual graph G* (the other corners). The claim checked here: the number of ways to colour the
cells so that H_L has odd vertices {a, b} and H_R has odd faces {f, g} is a correlation function of
two coupled Ising models (an Ashkin-Teller model) on G, and for rules whose runs are all even it is
one of the four-state Potts model with e^K - 1 = 2 * (number of L's) / (number of R's).
"""
from fractions import Fraction as F
from itertools import product

import pytest

from slow import colour_parities, parity_classes

# K4 drawn with vertex 3 inside the triangle 0, 1, 2. Faces: 0 = (0,1,3), 1 = (1,2,3), 2 = (0,2,3), 3 = outside.
EDGES = [(0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3)]
DUAL = [(0, 3), (1, 3), (2, 3), (0, 2), (0, 1), (1, 2)]          # the two faces either side of each edge


def odd_ends(pairs, chosen):
    """Vertices (of whichever graph `pairs` describes) that meet an odd number of the chosen edges."""
    deg = {}
    for e in chosen:
        for v in pairs[e]:
            deg[v] = deg.get(v, 0) ^ 1
    return frozenset(v for v, d in deg.items() if d)


def count_colourings(parities):
    """{(odd vertices of H_L, odd faces of H_R): number of colourings of the six cells}."""
    out = {}
    for colours in product(range(len(parities)), repeat=len(EDGES)):
        hl = [e for e, c in enumerate(colours) if parities[c][0]]
        hr = [e for e, c in enumerate(colours) if parities[c][1]]
        key = (odd_ends(EDGES, hl), odd_ends(DUAL, hr))
        out[key] = out.get(key, 0) + 1
    return out


def spin_sum(weights, a=None, b=None, cut=()):
    """Sum over two spins (sigma, S) per vertex of S_a * S_b * prod over edges of W(sigma sigma', S S'),
    with sigma's coupling reversed on the edges in `cut`. weights = (n00, nL, nR, nLR)."""
    n00, nL, nR, nLR = weights
    total = 0
    for sigma in product((1, -1), repeat=4):
        for S in product((1, -1), repeat=4):
            w = 1 if a is None else S[a] * S[b]
            for e, (u, v) in enumerate(EDGES):
                agree = sigma[u] * sigma[v] * (-1 if e in cut else 1)
                ss = S[u] * S[v]
                w *= (n00 + nL * ss) if agree == 1 else (nR + nLR * ss)
            total += w
    return total


def weights_of(rule):
    p = parity_classes(rule)
    assert p["keep"] == "LR"
    return p["n00"], p["nL"], p["nR"], p["nLR"]


def test_colour_parities_by_hand():
    assert colour_parities("RRRRLL") == [(0, 0), (0, 1), (0, 0), (0, 1), (0, 0), (1, 0)]
    assert colour_parities("RRRLL") == [(0, 0), (0, 0), (0, 0), (0, 0), (1, 0)]            # only L is conserved


def test_the_dual_really_is_the_dual():
    # every face of the drawing is a triangle, and K4 is its own dual
    for f in range(4):
        around = [EDGES[e] for e in range(6) if f in DUAL[e]]
        assert len(around) == 3 and len({v for pair in around for v in pair}) == 3
    assert sorted(tuple(sorted(d)) for d in DUAL) == sorted(EDGES)


@pytest.mark.parametrize("rule", ["RRLL", "RRRRLL", "RRLLLL", "RRRRRLRL", "RRRLLRLL", "RRRRRRLL"])
def test_colourings_with_both_sets_closed_equal_the_spin_sum(rule):
    counts = count_colourings(colour_parities(rule))
    assert F(spin_sum(weights_of(rule)), 2 ** 5) == counts[(frozenset(), frozenset())]


@pytest.mark.parametrize("rule", ["RRRRLL", "RRRRRLRL"])
def test_colourings_with_a_walker_equal_a_correlation_function(rule):
    # H_L runs from vertex a to vertex b, H_R from face f to face g; the faces are joined by one dual edge
    counts = count_colourings(colour_parities(rule))
    w = weights_of(rule)
    for a, b in [(0, 1), (0, 3), (1, 2)]:
        for f, g in [(0, 3), (1, 2), (0, 1)]:
            cut = (DUAL.index((f, g)),)
            assert F(spin_sum(w, a, b, cut), 2 ** 5) == counts[(frozenset((a, b)), frozenset((f, g)))]
        assert F(spin_sum(w, a, b), 2 ** 5) == counts[(frozenset((a, b)), frozenset())]


def test_class_weights_reproduce_a_twelve_colour_rule_without_enumerating_its_colourings():
    # RRRRRLRLRRLL has 12^6 colourings; enumerate the four classes per cell instead, weighted by size
    n00, nL, nR, nLR = w = weights_of("RRRRRLRLRRLL")
    size = {(0, 0): n00, (1, 0): nL, (0, 1): nR, (1, 1): nLR}
    closed = 0
    for classes in product(size, repeat=6):
        hl = [e for e, k in enumerate(classes) if k[0]]
        hr = [e for e, k in enumerate(classes) if k[1]]
        if not odd_ends(EDGES, hl) and not odd_ends(DUAL, hr):
            mult = 1
            for k in classes:
                mult *= size[k]
            closed += mult
    assert F(spin_sum(w), 2 ** 5) == closed


@pytest.mark.parametrize("rule", ["RRLL", "RRRRLL", "RRLLLL", "RRRRRRLL", "RRRRLLLL", "RRLLRRLLLL"])
def test_all_even_rules_count_the_four_state_potts_model(rule):
    n00, nL, nR, nLR = weights_of(rule)
    assert nLR == 0 and n00 == nL + nR
    v = F(2 * nL, nR)
    assert v == F(2 * rule.count("L"), rule.count("R"))
    potts = F(0)
    for colouring in product(range(4), repeat=4):
        w = F(1)
        for u, x in EDGES:
            if colouring[u] == colouring[x]:
                w *= 1 + v
        potts += w
    assert spin_sum((n00, nL, nR, nLR)) == nR ** 6 * potts


def test_potts_couplings_seen_from_the_two_letters_are_dual():
    # swapping the roles of L and R swaps the graph with its dual; (e^K - 1)(e^K* - 1) = 4 is Potts duality
    for rule in ["RRRRLL", "RRRRRRLL", "RRRRRRLLLL"]:
        v = F(2 * rule.count("L"), rule.count("R"))
        v_dual = F(2 * rule.count("R"), rule.count("L"))
        assert v * v_dual == 4
