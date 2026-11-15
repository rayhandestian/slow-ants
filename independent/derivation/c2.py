import sys, time, numpy as np
import graphs, gwlib, ising
# 1. theorem check on Z2: stochastic walk vs exact Ising (near home and bulk)
g = graphs.square(256); dist = gwlib.bfs(g); P = np.rint(g.pos).astype(int)
t0 = time.time(); R = gwlib.run_stoch(g, 0.25, 1e9, seed=7); print('stochastic Z2 t=1/4, 1e9 steps, %.1fs' % (time.time() - t0))
E0 = R.E[g.vert[g.home]]
def orb(x, y):
    ax, ay = np.abs(P[:, 0]), np.abs(P[:, 1]); m = ((ax == x) & (ay == y)) | ((ax == y) & (ay == x)); return R.E[m].mean() / E0
print('   A(1,0)/A(0) = %.6f (Ising %.6f)  A(1,1)/A(0) = %.6f (Ising %.6f)  A(2,0)/A(0) = %.6f (Ising %.6f)' % (
    orb(1, 0), ising.onsager_nn(.25), orb(1, 1), ising.diag11(.25), orb(2, 0), abs(ising.row_corr(.25, 2)[0])))
k = gwlib.kappa_bulk(R, dist, 2); print('   bulk kappa = %.5f +- %.5f (Ising dispersion %.5f)' % (k[0], k[1], ising.kappa_sq(4)))
