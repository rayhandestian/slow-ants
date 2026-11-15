import sys, time, numpy as np
import graphs, gwlib
rule = sys.argv[1]; steps = float(sys.argv[2])
g = graphs.square(256); dist = gwlib.bfs(g)
R = gwlib.run(g, rule, steps, instr=True)
n = R.n; s = gwlib.s_of(rule)
A = R.E / 4.0
x = g.vert; w = g.vert[g.opp]
# check dart equality within a vertex (laps)
dev = np.abs(R.Kd - A[x])
m = (dist[x] >= 2) & (A[x] > 1e5)
print('max |K(d)-A(v)| over bulk darts: %.1f ; rel max %.2e' % (dev[m].max(), (dev[m] / A[x][m]).max()))
# bulk edges, oriented with x the busier side
sel = (dist[x] >= 2) & (dist[w] >= 2) & (A[w] > 3e4) & (A[x] >= A[w])
d = np.nonzero(sel)[0]; do = g.opp[d]
rho = A[x[d]] / A[w[d]]
M = (R.K[d] + R.K[do])            # per-phase total = cycles
frac = R.K[d] / M                 # fraction of knocks at phase c made from the busier side
order = np.argsort(rho)
print('edges', len(d), 'rho range', rho.min(), rho.max())
bins = np.quantile(rho, np.linspace(0, 1, 9))
print(' rho(mean)   ' + ' '.join('ph%-6d' % c for c in range(n)) + '   MFfree  same-pair-frac')
for i in range(8):
    b = (rho >= bins[i]) & (rho <= bins[i + 1])
    Kb = R.K[d][b].sum(0); Mb = M[b].sum(0)
    r = A[x[d]][b].sum() / A[w[d]][b].sum()
    # MF: free fraction from x: f_x/(f_x+f_w) with f_x = (A_x - A_w/s) etc
    fx = (r - 1 / s); fw = (1 - r / s)
    # same-direction pairs: phase a+1 knock from same dart as previous knock
    last = n - 1
    same = (R.SM[d][b][:, last].sum() + R.SM[do][b][:, last].sum()) / Mb[last]
    print(' %8.4f   ' % r + ' '.join('%.5f' % v for v in Kb / Mb) + '   %.5f  %.5f' % (fx / (fx + fw), same))
