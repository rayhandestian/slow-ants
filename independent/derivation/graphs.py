"""Graph builders for the gate walk: graphs with cyclic orders (rotation systems).

A graph is stored as arrays over darts: nxt (next dart at the same vertex in the cyclic order),
opp (the other end of the edge), vert (vertex of the dart), plus flag[v] (1 = boundary vertex).
"""
import math
import numpy as np


class G:
    def __init__(self, nxt, opp, vert, nv, home=0, flag=None, pos=None, name=""):
        self.nxt = np.asarray(nxt, np.int32); self.opp = np.asarray(opp, np.int32)
        self.vert = np.asarray(vert, np.int32); self.nv = nv; self.home = home
        self.flag = np.zeros(nv, np.int32) if flag is None else np.asarray(flag, np.int32)
        self.pos = pos; self.name = name
        self.nd = len(self.nxt)
        assert (self.opp[self.opp] == np.arange(self.nd)).all()
        assert (self.vert[self.nxt] == self.vert).all()

    def save(self, path):
        with open(path, "wb") as f:
            np.array([self.nd, self.nv, self.home], np.int32).tofile(f)
            self.nxt.tofile(f); self.opp.tofile(f); self.vert.tofile(f); self.flag.tofile(f)

    def faces(self, maxlen=64):
        """Histogram of face lengths (orbits of nxt[opp[.]]), capped."""
        phi = self.nxt[self.opp]
        seen = np.zeros(self.nd, bool); hist = {}
        for d in range(min(self.nd, 4000)):
            if seen[d]: continue
            k = 0; x = d
            while not seen[x] and k < maxlen:
                seen[x] = True; x = phi[x]; k += 1
            key = k if x == d else ">=%d" % maxlen
            hist[key] = hist.get(key, 0) + 1
        return hist


def from_adj(adj, home_vertex=0, flag=None, pos=None, name=""):
    """adj[v] = list of neighbours of v in cyclic order (simple graph)."""
    nv = len(adj)
    start = np.zeros(nv + 1, np.int64)
    for v in range(nv): start[v + 1] = start[v] + len(adj[v])
    nd = int(start[-1])
    nxt = np.zeros(nd, np.int32); opp = np.zeros(nd, np.int32); vert = np.zeros(nd, np.int32)
    index = {}
    for v in range(nv):
        for i, w in enumerate(adj[v]): index[(v, w)] = int(start[v]) + i
    for v in range(nv):
        k = len(adj[v])
        for i, w in enumerate(adj[v]):
            d = int(start[v]) + i
            nxt[d] = int(start[v]) + (i + 1) % k; vert[d] = v; opp[d] = index[(w, v)]
    return G(nxt, opp, vert, nv, home=int(start[home_vertex]), flag=flag, pos=pos, name=name)


def lattice(cell, sites, L, nbdist, order="ccw", name="", perm=None):
    """Planar periodic lattice on an L x L torus from a unit cell (2 basis vectors) and site positions
    (fractional coordinates). Neighbours = sites at Euclidean distance nbdist; cyclic order by angle.
    order: 'ccw', or a function (site_index, sorted_neighbour_list)->reordered list for non-planar orders."""
    a1, a2 = np.array(cell[0], float), np.array(cell[1], float)
    ns = len(sites)
    sp = [s[0] * a1 + s[1] * a2 for s in sites]
    # neighbour templates
    tmpl = []
    for s in range(ns):
        lst = []
        for di in range(-2, 3):
            for dj in range(-2, 3):
                for t in range(ns):
                    dv = sp[t] + di * a1 + dj * a2 - sp[s]
                    r = math.hypot(*dv)
                    if abs(r - nbdist) < 1e-6:
                        lst.append((math.atan2(dv[1], dv[0]) % (2 * math.pi), di, dj, t))
        lst.sort()
        if perm is not None: lst = perm(s, lst)
        tmpl.append(lst)
    vid = lambda i, j, s: ((i % L) * L + (j % L)) * ns + s
    adj = [None] * (L * L * ns); pos = np.zeros((L * L * ns, 2))
    for i in range(L):
        for j in range(L):
            for s in range(ns):
                v = vid(i, j, s)
                adj[v] = [vid(i + di, j + dj, t) for (_, di, dj, t) in tmpl[s]]
                # centred coordinates (unwrapped around the middle)
                ci, cj = (i + L // 2) % L - L // 2, (j + L // 2) % L - L // 2
                pos[v] = ci * a1 + cj * a2 + sp[s]
    g = from_adj(adj, 0, pos=pos, name=name)
    g.tmpl = tmpl
    return g


S3 = math.sqrt(3)
def square(L=256, **kw): return lattice([(1, 0), (0, 1)], [(0, 0)], L, 1.0, name="Z2", **kw)
def triangular(L=256, **kw): return lattice([(1, 0), (0.5, S3 / 2)], [(0, 0)], L, 1.0, name="tri", **kw)
def hexagonal(L=256, **kw): return lattice([(1, 0), (0.5, S3 / 2)], [(0, 0), (1 / 3, 1 / 3)], L, 1 / S3, name="hex", **kw)
def kagome(L=128, **kw): return lattice([(1, 0), (0.5, S3 / 2)], [(0.5, 0), (0, 0.5), (0.5, 0.5)], L, 0.5, name="kagome", **kw)
def sq_oct(L=128, **kw):
    # 4.8.8 truncated square tiling: square of side 1 centred in a cell of side 1+sqrt2, rotated 45 deg
    c = 1 + math.sqrt(2); h = (1 / math.sqrt(2)) / c
    return lattice([(c, 0), (0, c)], [(0.5 + h, 0.5), (0.5 - h, 0.5), (0.5, 0.5 + h), (0.5, 0.5 - h)], L, 1.0, name="4.8.8", **kw)
def snub_square(L=128, **kw):
    # 3.3.4.3.4 : degree 5, faces 3 and 4
    c = (1 + S3) / 2 * math.sqrt(2)  # cell side
    # standard construction: cell of side a = sqrt(2+sqrt3) ... use coordinates below
    a = math.sqrt(2 + S3)
    x = (S3 / 2) / (1 + S3) ; y = 0.5 / (1 + S3)
    # 4 sites per cell (p4g):
    s = 1 + S3
    pts = [(0.5 / s * 1 + 0, (S3 / 2) / s + 0.5), ]
    raise NotImplementedError
def elong_tri(L=128, **kw):
    # 3.3.3.4.4 : degree 5; rows of squares alternating with rows of triangles
    h = 1 + S3 / 2
    return lattice([(1, 0), (0.5, h)], [(0, 0), (0, 1 / h)], L, 1.0, name="3.3.3.4.4", **kw)


def tree(deg, depth, name=None):
    """Regular tree of degree deg truncated at depth (leaves of degree 1)."""
    adj = [[]]; par = [-1]; lev = [0]
    frontier = [0]
    for dpt in range(depth):
        new = []
        for v in frontier:
            k = deg if v == 0 else deg - 1
            for _ in range(k):
                w = len(adj); adj.append([v]); par.append(v); lev.append(dpt + 1)
                adj[v].append(w); new.append(w)
        frontier = new
    flag = np.zeros(len(adj), np.int32); flag[frontier] = 1
    g = from_adj(adj, 0, flag=flag, name=name or "tree%d" % deg)
    g.level = np.array(lev)
    return g


def hyperbolic(p, q, radius, maxv=600000):
    """{p,q} tiling (faces of length p, degree q) out to graph distance `radius` from a vertex.
    Missing neighbours on the boundary are replaced by leaves (degree-1 vertices, flagged)."""
    ch = math.cos(math.pi / p) / math.sin(math.pi / q)      # cosh(L/2)
    assert ch > 1 + 1e-9, "not hyperbolic"
    L = 2 * math.acosh(ch)
    thr = 1 + (math.cosh(L) - 1) / 2
    def rot(t): c, s = math.cos(t), math.sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    def boost(l): c, s = math.cosh(l), math.sinh(l); return np.array([[c, 0, s], [0, 1, 0], [s, 0, c]])
    step = [rot(2 * math.pi * k / q) @ boost(L) @ rot(math.pi) for k in range(q)]
    mats = [rot(0.1234567)]; lev = [0]
    grid = {}
    def keys(M):
        x, y, t = M[0, 2], M[1, 2], M[2, 2]
        r = math.acosh(max(t, 1.0)); ang = math.atan2(y, x)
        return int(round(r * 8)), int(math.floor(ang * (math.sinh(r) + 1) * 2))
    def find(M):
        x, y, t = M[0, 2], M[1, 2], M[2, 2]
        kr, ka = keys(M)
        for dr in (-1, 0, 1):
            for da in (-1, 0, 1):
                for v in grid.get((kr + dr, ka + da), ()):
                    Mv = mats[v]
                    d = -(x * Mv[0, 2] + y * Mv[1, 2]) + t * Mv[2, 2]   # cosh of distance
                    if d < thr: return v
        return -1
    grid.setdefault(keys(mats[0]), []).append(0)
    adj = [[-1] * q]
    frontier = [0]
    for dpt in range(radius):
        new = []
        for v in frontier:
            for k in range(q):
                if adj[v][k] >= 0: continue
                M = mats[v] @ step[k]
                w = find(M)
                if w < 0:
                    w = len(mats); mats.append(M); lev.append(dpt + 1)
                    grid.setdefault(keys(M), []).append(w)
                    adj.append([-1] * q); new.append(w)
                    assert len(mats) <= maxv, "too many vertices"
                Mw = mats[w]; back = -1
                for kk in range(q):
                    Mb = Mw @ step[kk]
                    d = -(Mb[0, 2] * mats[v][0, 2] + Mb[1, 2] * mats[v][1, 2]) + Mb[2, 2] * mats[v][2, 2]
                    if d < thr: back = kk; break
                assert back >= 0
                adj[v][k] = w; adj[w][back] = v
        frontier = new
    nint = len(adj); flag = [0] * nint
    for v in range(nint):
        for k in range(q):
            if adj[v][k] < 0:
                w = len(adj); adj.append([v]); flag.append(1); lev.append(lev[v] + 1); adj[v][k] = w
    g = from_adj(adj, 0, flag=np.array(flag, np.int32), name="{%d,%d}r%d" % (p, q, radius))
    g.level = np.array(lev); g.nint = nint
    return g


def from_darts(nv, slots, pairs, home_vertex=0, flag=None, name=""):
    """Multigraph builder. slots[v] = number of darts of v (cyclic order = slot order);
    pairs = list of ((v,i),(w,j)) joined darts (loops and multi-edges allowed)."""
    start = np.zeros(nv + 1, np.int64); start[1:] = np.cumsum(slots)
    nd = int(start[-1])
    nxt = np.zeros(nd, np.int32); opp = -np.ones(nd, np.int32); vert = np.zeros(nd, np.int32)
    for v in range(nv):
        k = slots[v]
        for i in range(k):
            d = int(start[v]) + i; nxt[d] = int(start[v]) + (i + 1) % k; vert[d] = v
    for (v, i), (w, j) in pairs:
        a, b = int(start[v]) + i, int(start[w]) + j
        assert opp[a] < 0 and opp[b] < 0
        opp[a] = b; opp[b] = a
    assert (opp >= 0).all(), "unpaired darts"
    return G(nxt, opp, vert, nv, home=int(start[home_vertex]), flag=flag, name=name)


def chain(L, up_slots, down_slots, deg, loops=(), name="chain"):
    """Periodic 1D chain of L vertices; vertex k joined to k+1 by len(down_slots) parallel edges:
    slot down_slots[i] of k <-> slot up_slots[i] of k+1. loops = list of (i,j) slot pairs joined at the same vertex."""
    pairs = []
    for k in range(L):
        for i, j in zip(down_slots, up_slots): pairs.append(((k, i), ((k + 1) % L, j)))
        for i, j in loops: pairs.append(((k, i), (k, j)))
    g = from_darts(L, [deg] * L, pairs, home_vertex=L // 2, name=name)
    return g


def chain_alt(L, name="chain21"):
    """Hex quotient: vertices A_k (even), B_k (odd); A_k=B_k double bond, B_k-A_{k+1} single; degree 3."""
    pairs = []
    n = 2 * L
    for k in range(L):
        A, B, A2 = 2 * k, 2 * k + 1, (2 * k + 2) % n
        pairs.append(((A, 1), (B, 1))); pairs.append(((A, 2), (B, 0)))   # double bond, planar digon
        pairs.append(((B, 2), (A2, 0)))
    return from_darts(n, [3] * n, pairs, home_vertex=L, name=name)


def cactus(m, c, depth, name=None):
    """Husimi tree: every vertex lies in c cycles of length m (degree 2c), cycles share only vertices.
    Cyclic order at a vertex: the two edges of each cycle are adjacent ('planar' cactus).
    Truncated at `depth` generations of cycles; unfinished vertices get leaves."""
    adj = [[]]          # adj[v] = list of neighbours in slot order (pairs of slots per cycle); may repeat? no (simple for m>=3)
    todo = [(0, c)]     # (vertex, number of cycles still to attach)
    lev = [0]
    for dpt in range(depth):
        nxt_todo = []
        for v, k in todo:
            for _ in range(k):
                ring = [v]
                for _ in range(m - 1):
                    w = len(adj); adj.append([]); lev.append(dpt + 1); ring.append(w)
                # add cycle edges; at v the two cycle edges occupy consecutive slots (out along ring[1], back from ring[-1])
                adj[v].append(ring[1]); adj[v].append(ring[-1])
                for i in range(1, m):
                    w = ring[i]
                    # at w: first the edge back toward ring[i-1], then forward to ring[i+1]
                    adj[w].append(ring[i - 1]); adj[w].append(ring[(i + 1) % m])
                    nxt_todo.append((w, c - 1))
        todo = nxt_todo
    nint = len(adj); flag = [0] * nint
    for v, k in todo:
        for _ in range(2 * k):
            w = len(adj); adj.append([v]); flag.append(1); lev.append(lev[v] + 1); adj[v].append(w)
    g = from_adj(adj, 0, flag=np.array(flag, np.int32), name=name or "cactus%d_%d" % (m, c))
    g.level = np.array(lev)
    return g


def cubic(L=48, order=None, name="Z3"):
    """Z^3 torus, degree 6; order = permutation of the 6 directions (+x,+y,+z,-x,-y,-z)."""
    dirs = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
    order = order or [0, 1, 2, 3, 4, 5]
    vid = lambda x, y, z: ((x % L) * L + (y % L)) * L + (z % L)
    adj = [None] * (L ** 3)
    for x in range(L):
        for y in range(L):
            for z in range(L):
                adj[vid(x, y, z)] = [vid(x + dirs[o][0], y + dirs[o][1], z + dirs[o][2]) for o in order]
    return from_adj(adj, vid(L // 2, L // 2, L // 2), name=name)
