"""Exact checks, on a graph small enough to enumerate, of the proved steps in the Ising argument."""
from fractions import Fraction as F
from itertools import product

import pytest

from gatewalk import K4, boundary, half_open, ising_correlation, random_walk_inflow, states, step

PATTERNS = ["CCOO", "CCCOO", "OCOC", "COCCO"]      # C = closed (stay), O = open (cross)


def test_first_steps_on_k4_by_hand():
    # K4 with vertices 0..3; at vertex 0 the edges in cyclic order go to 1, 2, 3.
    # Pattern CCOO: an edge is shut for its first two knocks, then open for two.
    g = K4
    state = (0, 0, (0,) * 6)                       # at vertex 0, facing its first edge, all counters 0
    v, i, c = step(g, "CCOO", state)
    assert (v, i) == (0, 1) and sum(c) == 1         # shut: stay, face the next edge
    for _ in range(5):                              # knocks 2..6: second lap completes, edge to 1 has had 2 knocks
        v, i, c = step(g, "CCOO", (v, i, c))
    assert v == 0 and sum(c) == 6
    v, i, c = step(g, "CCOO", (v, i, c))            # third knock on the edge to 1: open, cross
    assert v == 1


@pytest.mark.parametrize("pattern", PATTERNS)
def test_one_step_is_a_bijection_on_states(pattern):
    all_states = list(states(K4, len(pattern)))
    images = {step(K4, pattern, s) for s in all_states}
    assert len(images) == len(all_states)


@pytest.mark.parametrize("pattern", PATTERNS)
def test_half_open_gates_form_a_path_from_home_to_the_walker(pattern):
    # start at home = 0 with all counters 0 and follow the walk
    s = (0, 0, (0,) * 6)
    for _ in range(3000):
        s = step(K4, pattern, s)
        odd = boundary(K4, half_open(pattern, s[2]))
        assert odd == ({0, s[0]} if s[0] != 0 else set())


@pytest.mark.parametrize("pattern", ["CCOO", "CCCOO", "COCCO"])
def test_uniform_measure_on_consistent_states_gives_the_ising_two_point_function(pattern):
    # count, for each walker vertex v, the counter settings whose half-open set has boundary {home, v}
    n = len(pattern)
    counts = {v: 0 for v in range(4)}
    for c in product(range(n), repeat=6):
        odd = boundary(K4, half_open(pattern, c))
        for v in range(4):
            if odd == ({0, v} if v else set()):
                counts[v] += 1
    n_odd = sum(1 for k in range(n) if pattern[:k].count("O") % 2)
    t = F(n_odd, n - n_odd)
    for v in (1, 2, 3):
        assert F(counts[v], counts[0]) == ising_correlation(K4, t, 0, v)


def test_ising_correlation_on_a_single_edge_is_tanh_K():
    one_edge = {0: [(0, 1)], 1: [(0, 0)]}
    assert ising_correlation(one_edge, F(1, 3), 0, 1) == F(1, 3)


def test_randomised_walk_leaves_t_to_the_size_of_H_stationary():
    # exact inflow into every state equals its weight t^|H|
    t = F(1, 3)
    for (v, i, H), inflow in random_walk_inflow(K4, t, home=0).items():
        assert inflow == t ** len(H)


# --- the ant is the gate walk on the lattice of corners ---------------------------------------

from gatewalk import corner_lattice                                     # noqa: E402
from reference import simulate                                          # noqa: E402

# (rule, steps); RRL builds its highway at once and would run off a 60-cell patch within 500 steps
ANT_RULES = [("RL", 1500), ("RRL", 400), ("RRRLL", 1500), ("RLLR", 1500), ("RRLRL", 1500), ("RRRRRLRL", 1500)]


def cells_visited(rule, steps):
    """The cell the reference ant stands on before each step."""
    seq = simulate(rule, steps)["seq"]                                  # (colour read, heading after turning)
    x = y = 0
    out = []
    for _, d in seq:
        out.append((x, y))
        x += (0, 1, 0, -1)[d]
        y += (-1, 0, 1, 0)[d]
    assert max(max(abs(a), abs(b)) for a, b in out) < 28, "the ant must stay inside the 60-cell patch"
    return out


@pytest.mark.parametrize("rule, steps", ANT_RULES)
def test_ant_is_the_gate_walk_with_L_open_clockwise_round_even_corners(rule, steps):
    r = 30
    g, edge_of_cell, cell_of_edge = corner_lattice(r, parity=0, clockwise=True)
    pattern = rule.replace("R", "C").replace("L", "O")
    home = (1, 1)                                                       # the corner an all-R ant would circle
    i = next(k for k, (e, _) in enumerate(g[home]) if e == edge_of_cell[(0, 0)])
    s = (home, i, (0,) * len(edge_of_cell))
    walked = []
    for _ in range(steps):
        walked.append(cell_of_edge[g[s[0]][s[1]][0]])
        s = step(g, pattern, s)
    assert walked == cells_visited(rule, steps)


@pytest.mark.parametrize("rule, steps", ANT_RULES)
def test_ant_is_the_gate_walk_with_R_open_anticlockwise_round_odd_corners(rule, steps):
    r = 30
    g, edge_of_cell, cell_of_edge = corner_lattice(r, parity=1, clockwise=False)
    pattern = rule.replace("L", "C").replace("R", "O")
    home = (0, 1)                                                       # the corner an all-L ant would circle
    i = next(k for k, (e, _) in enumerate(g[home]) if e == edge_of_cell[(0, 0)])
    s = (home, i, (0,) * len(edge_of_cell))
    walked = []
    for _ in range(steps):
        walked.append(cell_of_edge[g[s[0]][s[1]][0]])
        s = step(g, pattern, s)
    assert walked == cells_visited(rule, steps)


def test_gate_walk_counters_are_the_cell_colours():
    rule, steps = "RRRLL", 1500
    g, edge_of_cell, cell_of_edge = corner_lattice(30, parity=0, clockwise=True)
    home = (1, 1)
    i = next(k for k, (e, _) in enumerate(g[home]) if e == edge_of_cell[(0, 0)])
    s = (home, i, (0,) * len(edge_of_cell))
    for _ in range(steps):
        s = step(g, "CCCOO", s)
    grid = simulate(rule, steps)["grid"]
    assert {cell_of_edge[e]: c for e, c in enumerate(s[2]) if c} == {k: v for k, v in grid.items() if v}


# --- the randomised walk in general: a shut gate opens with probability p0, a half-open one with p1


@pytest.mark.parametrize("p0, p1", [(F(1, 3), F(1)), (F(1, 5), F(1, 2)), (F(2, 7), F(3, 4))])
def test_randomised_walk_is_stationary_whenever_p0_over_p1_is_t(p0, p1):
    t = p0 / p1
    for (v, i, H), inflow in random_walk_inflow(K4, t, home=0, p_half_open=p1).items():
        assert inflow == t ** len(H)


def test_randomised_walk_is_not_stationary_for_the_wrong_t():
    # guards against a check that passes for any weights
    inflow = random_walk_inflow(K4, F(1, 3), home=0, p_half_open=F(1, 2), p_shut=F(1, 4))
    assert any(x != F(1, 3) ** len(H) for (_, _, H), x in inflow.items())
