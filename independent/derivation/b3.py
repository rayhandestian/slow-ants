import sys, numpy as np
import graphs, gwlib
which, steps = sys.argv[1], float(sys.argv[2]); rules = sys.argv[3:]
def nsew(s, lst): return [lst[1], lst[3], lst[0], lst[2]]
mk = dict(sq=lambda: graphs.square(256), sqnsew=lambda: graphs.square(256, perm=nsew), tri=lambda: graphs.triangular(256), hex=lambda: graphs.hexagonal(256))
g = mk[which](); g.name = which; dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
for rule in rules:
    R = gwlib.runh(g, rule, steps); s = gwlib.s_of(rule)
    A = R.E / d; m = (dist >= 2) & (R.E > 0); At = A[m].sum()
    U = (s * s - 1) ** 2
    H = R.HS[m].sum(0) / At * U          # in units of 1/(s^2-1)^2 per lap
    Xin = np.bincount(g.vert[g.opp], R.K[:, R.o1], g.nv)[m].sum() / At
    kb = gwlib.kappa_bulk(R, dist, 2)
    print('%s %s s=%g kappa=%.5f+-%.5f  (X_in/A-1)*(s^2-1)^2=%.4f  [A_total=%.3e]' % (which, rule, s, kb[0], kb[1], (Xin - 1) * U, At))
    print('   fresh deficit (1-rate)*U = %.4f' % (U - H[0, 0].sum()))
    for et, hb in ((0, 2), (1, 3), (0, 3), (1, 2), (0, 1), (1, 0)):
        c = H[et, hb]
        if c.sum() == 0: continue
        print('   entry=%s hb=%d : total %.4f | by len: %s | exit first-open %.4f second-open %.4f' % ('first ' if et == 0 else 'second', hb, c.sum(),
              ' '.join('%.4f' % x for x in c.sum(1)[:6]), c[:, 0].sum(), c[:, 1].sum()))
    S = R.SM[:, R.o2]; Sv = np.bincount(g.vert, S, g.nv)[m].sum() / At
    print('   same-direction second-opens per lap * U = %.4f ; per lap %.6f' % (Sv * U, Sv))
