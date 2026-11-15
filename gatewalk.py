"""The gate walk on an arbitrary small graph, in exact arithmetic.

A graph is {vertex: [(edge id, other endpoint), ...]} with each list in the vertex's cyclic order.
A pattern is a string of C (closed: the walker stays) and O (open: the walker crosses), indexed by an
edge's counter mod len(pattern). A state is (vertex, index of the edge faced, tuple of counters).

For an ant, the vertices are every other grid corner, the edges are the cells, C = R and O = L.
"""
from fractions import Fraction
from itertools import product

K4 = {
    0: [(0, 1), (1, 2), (2, 3)],
    1: [(0, 0), (3, 2), (4, 3)],
    2: [(1, 0), (3, 1), (5, 3)],
    3: [(2, 0), (4, 1), (5, 2)],
}


def n_edges(g):
    return 1 + max(e for nbrs in g.values() for e, _ in nbrs)


def step(g, pattern, state):
    """Knock the edge faced; stay or cross according to the pattern; face the next edge in cyclic order."""
    v, i, counters = state
    e, w = g[v][i]
    c = counters[e]
    after = counters[:e] + ((c + 1) % len(pattern),) + counters[e + 1:]
    if pattern[c] == "C":
        return v, (i + 1) % len(g[v]), after
    j = next(k for k, (f, _) in enumerate(g[w]) if f == e)
    return w, (j + 1) % len(g[w]), after


def states(g, n):
    m = n_edges(g)
    for v in g:
        for i in range(len(g[v])):
            for counters in product(range(n), repeat=m):
                yield v, i, counters


def half_open(pattern, counters):
    """Edges that have been opened an odd number of times in their current cycle."""
    return frozenset(e for e, c in enumerate(counters) if pattern[:c].count("O") % 2)


def boundary(g, edges):
    """Vertices meeting an odd number of the given edges."""
    return {v for v, nbrs in g.items() if sum(1 for e, _ in nbrs if e in edges) % 2}


def ising_correlation(g, t, a, b):
    """<sigma_a sigma_b> for the Ising model on g with tanh K = t, by summing over all spin settings."""
    t = Fraction(t)
    edges = {e: (v, w) for v, nbrs in g.items() for e, w in nbrs}
    verts = sorted(g)
    num = den = Fraction(0)
    for spins in product((1, -1), repeat=len(verts)):
        sigma = dict(zip(verts, spins))
        weight = Fraction(1)
        for v, w in edges.values():
            weight *= 1 + t * sigma[v] * sigma[w]
        den += weight
        num += weight * sigma[a] * sigma[b]
    return num / den


def random_walk_inflow(g, t, home, p_half_open=1, p_shut=None):
    """For the randomised walk, the total probability flowing into each state (vertex, edge index, H)
    when every state carries weight t^|H|. Stationarity means the inflow equals the weight.

    A gate in H (half-open) opens with probability p_half_open; a gate outside H opens with
    probability p_shut, which defaults to t * p_half_open, the value that makes t^|H| stationary.
    The defaults are the simplest case: a half-open gate always opens, a shut one with probability t."""
    t = Fraction(t)
    p1 = Fraction(p_half_open)
    p0 = t * p1 if p_shut is None else Fraction(p_shut)
    m = n_edges(g)
    inflow = {}
    all_states = []
    for bits in product((0, 1), repeat=m):
        H = frozenset(e for e in range(m) if bits[e])
        odd = boundary(g, H)
        for v in g:
            if odd == ({home, v} if v != home else set()):
                for i in range(len(g[v])):
                    all_states.append((v, i, H))
                    inflow[(v, i, H)] = Fraction(0)
    for v, i, H in all_states:
        weight = t ** len(H)
        e, w = g[v][i]
        j = (next(k for k, (f, _) in enumerate(g[w]) if f == e) + 1) % len(g[w])
        stay = (v, (i + 1) % len(g[v]), H)
        if e in H:
            inflow[stay] += weight * (1 - p1)
            inflow[(w, j, H - {e})] += weight * p1
        else:
            inflow[stay] += weight * (1 - p0)
            inflow[(w, j, H | {e})] += weight * p0
    return inflow


def corner_lattice(r, parity=0, clockwise=True):
    """The ant's grid as a graph for the gate walk: cells (x, y) with -r <= x, y < r are the edges,
    and the vertices are the grid corners (i, j) with (i + j) % 2 == parity, corner (i, j) being the
    top-left corner of cell (i, j) (y grows downwards, as in the simulator). Each cell joins its two
    corners of that parity. Edges at a corner are listed clockwise as seen on screen, or anticlockwise.

    Returns (graph, {cell: edge id}, [cell of each edge]). Corners on the rim have fewer than four
    edges, so a walk must stay inside."""
    cell_of_edge = [(x, y) for y in range(-r, r) for x in range(-r, r)]
    edge_of_cell = {c: e for e, c in enumerate(cell_of_edge)}
    g = {}
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            if (i + j) % 2 != parity:
                continue
            # the four cells round corner (i, j), clockwise on screen, with the far corner of each
            ring = [((i - 1, j - 1), (i - 1, j - 1)), ((i, j - 1), (i + 1, j - 1)),
                    ((i, j), (i + 1, j + 1)), ((i - 1, j), (i - 1, j + 1))]
            if not clockwise:
                ring.reverse()
            g[(i, j)] = [(edge_of_cell[cell], far) for cell, far in ring if cell in edge_of_cell]
    return g, edge_of_cell, cell_of_edge
