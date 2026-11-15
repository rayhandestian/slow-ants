import sys, time, numpy as np
import graphs, gwlib, ising
t00 = time.time()
def summary(R, dist, d, rmin=2):
    k = gwlib.kappa_bulk(R, dist, rmin); A = R.E / d; A0 = A[R.g.vert[R.g.home]]
    return 'kappa=%.5f+-%.5f  A(r=1)/A(0)=%.5f A(r=2)/A(0)=%.5f rad=%d' % (k[0], k[1], A[dist == 1].mean() / A0, A[dist == 2].mean() / A0, dist[R.E > 0].max())
g = graphs.kagome(128); dist = gwlib.bfs(g)
Rd = gwlib.run(g, 'RRRLL', 1e9); print('kagome deterministic RRRLL s=4 : %s' % summary(Rd, dist, 4))
Rs = gwlib.run_stoch(g, 0.25, 1e9, seed=17); print('kagome stochastic t=1/4        : %s' % summary(Rs, dist, 4))
g = graphs.cubic(40); dist = gwlib.bfs(g)
for rule in ('RRRRRRRLLLL', 'RRRRRRRRRRRLLLLLL'):
    s = gwlib.s_of(rule)
    for steps in (3e7, 3e8):
        Rd = gwlib.run(g, rule, steps); print('Z3 deterministic %-18s s=%.4f steps=%.0e: visited vertices %d, radius %d' % (rule, s, steps, (Rd.E > 0).sum(), dist[Rd.E > 0].max()))
# mean H-degree of the walker's vertex at a first-open entry: prediction (s*kappa-d)/(s^2-1)
for name, g, rule, kap in (('tri', graphs.triangular(256), 'RRRRRLL', ising.kappa_tri), ('hex', graphs.hexagonal(256), 'RRRLRL', ising.kappa_hex)):
    g.name = name + 'H'; dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
    R = gwlib.runh(g, rule, 5e8); s = gwlib.s_of(rule)
    A = R.E / d; m = (dist >= 2) & (R.E > 0); At = A[m].sum()
    Xin = np.bincount(g.vert[g.opp], R.K[:, R.o1], g.nv)[m].sum() / At
    H = R.HS[m].sum(0) / At
    print('%s %s s=%g: first-open entries per lap %.6f ; Ising (s*kappa-d)/(s^2-1) = %.6f ; by hb: %s' % (
        name, rule, s, Xin, (s * kap(s) - d) / (s * s - 1), ' '.join('hb%d:%.6f' % (hb, H[0, hb].sum()) for hb in range(4))))
print('elapsed %.0fs' % (time.time() - t00))
