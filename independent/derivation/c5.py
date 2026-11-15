import sys, time, numpy as np
import graphs, gwlib, ising
t00 = time.time()
def summary(R, dist, d, rmin=2):
    k = gwlib.kappa_bulk(R, dist, rmin); A = R.E / d; A0 = A[R.g.vert[R.g.home]]
    return 'kappa=%.5f+-%.5f  A(r=1)/A(0)=%.5f A(r=2)/A(0)=%.5f rad=%d' % (k[0], k[1], A[dist == 1].mean() / A0, A[dist == 2].mean() / A0, dist[R.E > 0].max())
# (a) tri / hex nearest-neighbour reference from the stochastic walk (= Ising by the theorem)
for name, g, t in (('tri', graphs.triangular(256), 1 / 6), ('hex', graphs.hexagonal(256), 0.5)):
    g.name = name + 'S'; dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
    R = gwlib.run_stoch(g, t, 1e9, seed=11); print('%s stochastic t=%.4f : %s' % (name, t, summary(R, dist, d)))
# (b) Z^3
g = graphs.cubic(40); dist = gwlib.bfs(g)
for rule in ('RRRRRLL', 'RRRRRRRRRLRL'):
    s = gwlib.s_of(rule)
    Rd = gwlib.run(g, rule, 1e9); print('Z3 deterministic %-12s s=%g : %s' % (rule, s, summary(Rd, dist, 6)))
    Rs = gwlib.run_stoch(g, 1 / s, 1e9, seed=13); print('Z3 stochastic   t=1/%g          : %s' % (s, summary(Rs, dist, 6)))
for rule in ('RRRLL', 'RRRRRLRRLRL'):
    s = gwlib.s_of(rule)
    for steps in (1e7, 1e8):
        Rd = gwlib.run(g, rule, steps); print('Z3 deterministic %-12s s=%g steps=%.0e: visited vertices %d, radius %d' % (rule, s, steps, (Rd.E > 0).sum(), dist[Rd.E > 0].max()))
# (e) kagome
g = graphs.kagome(128); dist = gwlib.bfs(g)
Rd = gwlib.run(g, 'RRRLL', 1e9); print('kagome deterministic RRRLL s=4 : %s' % summary(Rd, dist, 4))
Rs = gwlib.run_stoch(g, 0.25, 1e9, seed=17); print('kagome stochastic t=1/4        : %s' % summary(Rs, dist, 4))
print('elapsed %.0fs' % (time.time() - t00))
