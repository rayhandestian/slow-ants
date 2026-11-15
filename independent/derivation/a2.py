import sys, time, numpy as np
import graphs, gwlib
steps = float(sys.argv[1])
which = sys.argv[2]
rules = sys.argv[3:]
def rev_odd(s, lst): return lst if s == 0 else lst[::-1]
def nsew(s, lst): return [lst[1], lst[3], lst[0], lst[2]]
mk = dict(tri=lambda: graphs.triangular(256), hex=lambda: graphs.hexagonal(256), sq=lambda: graphs.square(256),
          sqnsew=lambda: graphs.square(256, perm=nsew),
          sqrev=lambda: graphs.lattice([(1, 1), (1, -1)], [(0, 0), (0.5, 0.5)], 128, 1.0, name='Z2rev', perm=rev_odd),
          hexrev=lambda: graphs.hexagonal(256, perm=rev_odd))
g = mk[which](); g.name = which
dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
par = dist % 2
for rule in rules:
    t = time.time(); R = gwlib.run(g, rule, steps); t1 = time.time() - t
    s = gwlib.s_of(rule)
    k2 = gwlib.kappa_bulk(R, dist, 2)
    out = []
    for p in (0, 1):
        m = (dist >= 2) & (par == p) & (R.E > 0)
        out.append(R.S[m].sum() / R.E[m].sum())
    rad = dist[R.E > 0].max()
    print('%-7s %-14s s=%.4f k=%.5f+-%.5f  k_even=%.5f k_odd=%.5f sqrt(prod)=%.5f | tree=%.5f | rad %d %.1fs' % (
        which, rule, s, k2[0], k2[1], out[0], out[1], np.sqrt(out[0] * out[1]), s + (d - 1) / s, rad, t1))
    sys.stdout.flush()
