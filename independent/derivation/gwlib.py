"""Run the gate walk and analyse the output."""
import os, subprocess, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


class Res:
    pass


def run(g, pattern, steps, instr=False, tag=None):
    gpath = os.path.join(HERE, "tmp", (tag or g.name).replace("/", "_") + ".graph")
    os.makedirs(os.path.dirname(gpath), exist_ok=True)
    if not getattr(g, "_saved", None) == gpath:
        g.save(gpath); g._saved = gpath
    out = gpath + "." + pattern + ".out"
    r = subprocess.run([os.path.join(HERE, "gwx" if instr else "gw"), gpath, pattern, str(int(steps)), out],
                       check=True, capture_output=True, text=True)
    with open(out, "rb") as f:
        n, nt, dend, hit = np.frombuffer(f.read(16), np.int32)
        rec = np.dtype([("id", "<i4"), ("K", "<u8", (n,)), ("SM", "<u8", (n,)), ("RUN", "<u8", (16,))])
        a = np.frombuffer(f.read(rec.itemsize * nt), rec)
        cnt = np.frombuffer(f.read(g.nd), np.uint8)
    os.unlink(out)
    R = Res(); R.g = g; R.n = int(n); R.pattern = pattern; R.steps = steps; R.hit = int(hit)
    R.K = np.zeros((g.nd, n), np.float64); R.K[a["id"]] = a["K"]
    if instr:
        R.SM = np.zeros((g.nd, n), np.float64); R.SM[a["id"]] = a["SM"]
        R.RUN = np.zeros((g.nd, 16), np.float64); R.RUN[a["id"]] = a["RUN"]
    R.cnt = cnt
    R.Kd = R.K.sum(1)                                   # knocks per dart
    R.E = np.bincount(g.vert, R.Kd, g.nv)               # steps per vertex
    R.deg = np.bincount(g.vert, minlength=g.nv)
    R.S = np.bincount(g.vert, R.E[g.vert[g.opp]], g.nv)  # sum of E over neighbours
    return R


def bfs(g, src=None):
    src = g.vert[g.home] if src is None else src
    dist = -np.ones(g.nv, np.int64); dist[src] = 0
    # adjacency in CSR by dart order (darts of a vertex are contiguous in from_adj)
    order = np.argsort(g.vert, kind="stable"); start = np.searchsorted(g.vert[order], np.arange(g.nv + 1))
    q = collections.deque([src])
    while q:
        v = q.popleft()
        for d in order[start[v]:start[v + 1]]:
            w = g.vert[g.opp[d]]
            if dist[w] < 0: dist[w] = dist[v] + 1; q.append(w)
    return dist


def kappa_shells(R, dist, emin=1e4, rmax=40):
    """Per shell of graph distance: sum S / sum E over vertices with E>=emin (and all neighbours counted)."""
    out = []
    for r in range(1, rmax):
        m = (dist == r) & (R.E >= emin) & (R.g.flag == 0)
        if m.sum() == 0: break
        k = R.S[m] / R.E[m]
        out.append((r, int(m.sum()), R.S[m].sum() / R.E[m].sum(), float(np.median(k)), float(k.min()), float(k.max()), R.E[m].sum()))
    return out


def show(R, dist, emin=1e4, rmax=40, label=""):
    print("%s %s steps=%.1e hits=%d" % (label or R.g.name, R.pattern, R.steps, R.hit))
    for r, cntv, ks, kmed, kmin, kmax, es in kappa_shells(R, dist, emin, rmax):
        print("   r=%2d nv=%5d kappa(sum)=%.6f med=%.6f [%.5f,%.5f] sumE=%.3e" % (r, cntv, ks, kmed, kmin, kmax, es))


def s_of(pattern):
    """s for patterns: pair consecutive OPEN letters cyclically, choose the pairing with s>=1."""
    n = len(pattern); op = [i for i, ch in enumerate(pattern) if ch in "OL"]
    b = len(op)
    if b % 2: return None
    best = None
    for off in (0, 1):
        I = 0
        for k in range(0, b, 2):
            i, j = op[(k + off) % b], op[(k + 1 + off) % b]
            I += (j - i - 1) % n
        O = (n - b) - I
        s = (O + b / 2) / (I + b / 2)
        best = s if best is None else max(best, s)
    return best


def kappa_bulk(R, dist, rmin=2, emin=0):
    """Bulk constant: sum S / sum E over non-flagged vertices at distance >= rmin, with a naive
    error bar from the scatter of per-vertex residuals (treated as independent)."""
    m = (dist >= rmin) & (R.E > emin) & (R.g.flag == 0)
    S, E = R.S[m], R.E[m]
    k = S.sum() / E.sum()
    err = np.sqrt(((S - k * E) ** 2).sum()) / E.sum()
    return k, err, int(m.sum())


def forms(s, d=4):
    u = s - 1 / s
    return dict(tree=s + (d - 1) / s, law=u + d / u)


def runh(g, pattern, steps, tag=None):
    gpath = os.path.join(HERE, "tmp", (tag or g.name).replace("/", "_") + ".graph")
    os.makedirs(os.path.dirname(gpath), exist_ok=True)
    if not getattr(g, "_saved", None) == gpath:
        g.save(gpath); g._saved = gpath
    out = gpath + "." + pattern + ".hout"
    subprocess.run([os.path.join(HERE, "gwh"), gpath, pattern, str(int(steps)), out], check=True)
    with open(out, "rb") as f:
        n, nv, o1, o2 = np.frombuffer(f.read(16), np.int32)
        K = np.frombuffer(f.read(8 * g.nd * n), np.uint64).reshape(g.nd, n).astype(float)
        SM = np.frombuffer(f.read(8 * g.nd * n), np.uint64).reshape(g.nd, n).astype(float)
        HS = np.frombuffer(f.read(4 * g.nv * 128), np.uint32).reshape(g.nv, 2, 4, 8, 2).astype(float)
        hfin = np.frombuffer(f.read(g.nv), np.int8)
    os.unlink(out)
    R = Res(); R.g = g; R.n = int(n); R.pattern = pattern; R.steps = steps; R.o1 = int(o1); R.o2 = int(o2)
    R.K = K; R.SM = SM; R.HS = HS; R.hfin = hfin; R.hit = 0
    R.Kd = K.sum(1); R.E = np.bincount(g.vert, R.Kd, g.nv); R.deg = np.bincount(g.vert, minlength=g.nv)
    R.S = np.bincount(g.vert, R.E[g.vert[g.opp]], g.nv)
    return R


def run_stoch(g, t, steps, seed=1, tag=None):
    gpath = os.path.join(HERE, "tmp", (tag or g.name).replace("/", "_") + ".graph")
    os.makedirs(os.path.dirname(gpath), exist_ok=True)
    if not getattr(g, "_saved", None) == gpath:
        g.save(gpath); g._saved = gpath
    out = gpath + ".stoch%d.out" % seed
    subprocess.run([os.path.join(HERE, "gws"), gpath, repr(float(t)), str(int(steps)), out, str(seed)], check=True)
    with open(out, "rb") as f:
        n, nt, dend, hit = np.frombuffer(f.read(16), np.int32)
        rec = np.dtype([("id", "<i4"), ("K", "<u8", (1,)), ("SM", "<u8", (1,)), ("RUN", "<u8", (16,))])
        a = np.frombuffer(f.read(rec.itemsize * nt), rec)
    os.unlink(out)
    R = Res(); R.g = g; R.n = 1; R.pattern = "stoch t=%g" % t; R.steps = steps; R.hit = int(hit)
    R.K = np.zeros((g.nd, 1)); R.K[a["id"]] = a["K"]
    R.Kd = R.K.sum(1); R.E = np.bincount(g.vert, R.Kd, g.nv); R.deg = np.bincount(g.vert, minlength=g.nv)
    R.S = np.bincount(g.vert, R.E[g.vert[g.opp]], g.nv)
    return R
