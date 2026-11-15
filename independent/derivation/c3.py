import sys, time, numpy as np
import graphs, gwlib, ising
def shells(R, dist, emin=3e4, rmax=6):
    return ' '.join('%d:%.4f' % (r, k) for r, c, k, *_ in gwlib.kappa_shells(R, dist, emin=emin, rmax=rmax))
def prof(R, dist, rmax=5):
    A = R.E / R.deg; A0 = A[R.g.vert[R.g.home]]
    return ' '.join('%.5f' % (A[(dist == r) & (R.g.flag == 0)].mean() / A0) for r in range(1, rmax + 1))
for (p, q, rad, rule, steps) in ((4, 5, 10, 'RRRRRLL', 1e9), (5, 4, 11, 'RRRLL', 1e9), (3, 7, 10, 'RRRRRLL', 1e9), (7, 3, 18, 'RRRRLRL', 1e9)):
    g = graphs.hyperbolic(p, q, rad); dist = gwlib.bfs(g); s = gwlib.s_of(rule)
    Rd = gwlib.run(g, rule, steps); Rs = gwlib.run_stoch(g, 1 / s, steps, seed=3)
    print('{%d,%d} s=%g  series s+(d-1)/s+2(d-2)/s^(l-1) = %.4f' % (p, q, s, s + (q - 1) / s + 2 * (q - 2) / s ** (p - 1)))
    print('   deterministic %-8s shell kappa: %s | mean A(r)/A(0): %s' % (rule, shells(Rd, dist), prof(Rd, dist)))
    print('   stochastic t=1/s       shell kappa: %s | mean A(r)/A(0): %s' % (shells(Rs, dist), prof(Rs, dist)))
    sys.stdout.flush()
# Z2 with the order reversed on one sublattice: stochastic vs deterministic
def rev_odd(s, lst): return lst if s == 0 else lst[::-1]
g = graphs.lattice([(1, 1), (1, -1)], [(0, 0), (0.5, 0.5)], 128, 1.0, name='Z2rev', perm=rev_odd); dist = gwlib.bfs(g)
Rs = gwlib.run_stoch(g, 0.25, 1e9, seed=5); k = gwlib.kappa_bulk(Rs, dist, 2)
print('Z2 rev-on-odd, stochastic t=1/4: bulk kappa %.5f +- %.5f (Ising %.5f); A(nn)/A(0) = %s (Ising %.5f)' % (k[0], k[1], ising.kappa_sq(4), prof(Rs, dist, 1), ising.onsager_nn(.25)))
Rd = gwlib.run(g, 'RRRLL', 1e9)
print('Z2 rev-on-odd, deterministic RRRLL: shell kappa %s ; A(nn)/A(0) = %s' % (shells(Rd, dist, rmax=8), prof(Rd, dist, 1)))
