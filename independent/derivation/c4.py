import sys, time, numpy as np
import graphs, gwlib, ising
def nsew(s, lst): return [lst[1], lst[3], lst[0], lst[2]]
t00 = time.time()
# 1. precise lattice runs (deterministic) against the Ising dispersion relations
jobs = [('Z2 planar', graphs.square(256), 'RRRLL', 2e9, ising.kappa_sq),
        ('Z2 order NSEW', graphs.square(256, perm=nsew), 'RRRLL', 2e9, ising.kappa_sq),
        ('Z2 planar b=4', graphs.square(256), 'RRRRRLRLRRLL', 1e9, ising.kappa_sq),
        ('tri planar', graphs.triangular(256), 'RRRRRLL', 2e9, ising.kappa_tri),
        ('tri planar', graphs.triangular(256), 'RRRRRRRLLLL', 2e9, ising.kappa_tri),
        ('hex planar', graphs.hexagonal(256), 'RLL', 2e9, ising.kappa_hex),
        ('hex planar', graphs.hexagonal(256), 'RRRLLLL', 2e9, ising.kappa_hex)]
for name, g, rule, steps, f in jobs:
    g.name = name.replace(' ', '_'); dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
    R = gwlib.run(g, rule, steps); s = gwlib.s_of(rule)
    k = gwlib.kappa_bulk(R, dist, 3)
    A = R.E / d; A0 = A[g.vert[g.home]]; nn = A[dist == 1].mean() / A0
    print('%-14s %-12s s=%-4g steps=%.0e kappa(r>=3)=%.6f +- %.6f  Ising %.6f  diff %+.1e | tree %.5f | A(nn)/A(0)=%.6f' % (
        name, rule, s, steps, k[0], k[1], f(s), k[0] - f(s), s + (d - 1) / s, nn))
    sys.stdout.flush()
print('elapsed %.0fs' % (time.time() - t00))
