import sys, numpy as np
import graphs, gwlib
which, rule, steps = sys.argv[1], sys.argv[2], float(sys.argv[3])
def nsew(s, lst): return [lst[1], lst[3], lst[0], lst[2]]
mk = dict(sq=lambda: graphs.square(256), sqnsew=lambda: graphs.square(256, perm=nsew), tri=lambda: graphs.triangular(256), hex=lambda: graphs.hexagonal(256))
g = mk[which](); g.name = which; dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
R = gwlib.runh(g, rule, steps); s = gwlib.s_of(rule); n = R.n
A = R.E / d
kb = gwlib.kappa_bulk(R, dist, 2)
print(which, rule, 's=%g' % s, 'kappa=%.5f+-%.5f' % kb[:2])
m = (dist >= 2) & (R.E > 0)
At = A[m].sum()
# first-open entries into w = sum over darts d with vert[opp d]=w of K[d, o1]
Xin = np.bincount(g.vert[g.opp], R.K[:, R.o1], g.nv)
Xout = np.bincount(g.vert, R.K[:, R.o1], g.nv)
X2in = np.bincount(g.vert[g.opp], R.K[:, R.o2], g.nv)
print('first-open entries per lap  X_in/A = %.6f   (Z2 law would give 1+4/(s^2-1)^2 = %.6f)' % (Xin[m].sum() / At, 1 + 4 / (s * s - 1) ** 2))
print('first-open exits per lap    X_out/A = %.6f ; second-open entries per lap %.6f ; check d = s*Xout/A + Xin/A : %.6f' % (
    Xout[m].sum() / At, X2in[m].sum() / At, (s * Xout[m].sum() + Xin[m].sum()) / At))
H = R.HS[m].sum(0)          # [etype][hb][len][xtype]
lens = np.arange(1, 9)
print('sojourn classes (per lap of the vertex): count/A , mean length ; split by exit type')
for et in (0, 1):
    for hb in range(4):
        c = H[et, hb]; tot = c.sum()
        if tot == 0: continue
        ml = (c.sum(1) * lens).sum() / tot
        print('  entry=%s hb=%d : rate %.6f  mean len %.4f  knocks/A %.6f | exit first-open %.6f second-open %.6f | len hist %s' % (
            'first ' if et == 0 else 'second', hb, tot / At, ml, (c.sum(1) * lens).sum() / At, c[:, 0].sum() / At, c[:, 1].sum() / At,
            ' '.join('%.5f' % (x / At) for x in c.sum(1))))
# same-direction pairs: second-open knocks made by the same dart as the previous knock
S = R.SM[:, R.o2]; Sv = np.bincount(g.vert, S, g.nv)
print('same-direction second-opens by w per lap: %.6f ; as fraction of gate cycles %.6f' % (Sv[m].sum() / At, Sv[m].sum() / X2in[m].sum()))
