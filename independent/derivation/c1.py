import sys, numpy as np
import graphs, gwlib, ising
steps = float(sys.argv[1]); rules = sys.argv[2:]
g = graphs.square(256); dist = gwlib.bfs(g)
P = np.rint(g.pos).astype(int)
def orbit_mean(R, x, y):
    ax, ay = np.abs(P[:, 0]), np.abs(P[:, 1])
    m = ((ax == x) & (ay == y)) | ((ax == y) & (ay == x))
    return R.E[m].mean(), R.E[m].std() / np.sqrt(m.sum()), int(m.sum())
for rule in rules:
    R = gwlib.run(g, rule, steps); s = gwlib.s_of(rule); t = 1 / s
    E0 = R.E[g.vert[g.home]]
    pred = {(1, 0): abs(ising.row_corr(t, 1)[0]), (2, 0): abs(ising.row_corr(t, 2)[0]), (3, 0): abs(ising.row_corr(t, 3)[0]),
            (4, 0): abs(ising.row_corr(t, 4)[0]), (1, 1): abs(ising.diag_corr(t, 1)), (2, 2): abs(ising.diag_corr(t, 2)), (3, 3): abs(ising.diag_corr(t, 3))}
    if s >= 4:
        c = ising.cylinder_corr(t, L=18, rmax=3, iters=120)
        for k in ((2, 1), (3, 1), (3, 2)): pred[k] = c[k]
    print('%s s=%g steps=%.0e  E(home)=%.4e' % (rule, s, steps, E0))
    for k in sorted(pred, key=lambda q: (q[0] + q[1], q)):
        m, se, cnt = orbit_mean(R, *k)
        print('   v=%s  walk A(v)/A(0) = %.6f (+-%.6f over %d sym. copies)   Ising <s0 sv> = %.6f   ratio-1 = %+.2e' % (k, m / E0, se / E0, cnt, pred[k], m / E0 / pred[k] - 1))
    kl = (1 + pred[(2, 0)] + 2 * pred[(1, 1)]) / pred[(1, 0)]
    m10 = orbit_mean(R, 1, 0)[0]; m20 = orbit_mean(R, 2, 0)[0]; m11 = orbit_mean(R, 1, 1)[0]
    print('   local kappa on ring 1: Ising %.6f  walk %.6f ; bulk %.6f ; Ising excess %.2e' % (kl, (E0 + m20 + 2 * m11) / m10, ising.kappa_sq(s), kl - ising.kappa_sq(s)))
    # home equation: sum of nbrs / E(home)
    print('   home: 4*A(1,0)/A(0) walk %.6f Ising %.6f' % (4 * m10 / E0, 4 * pred[(1, 0)]))
