import numpy as np, graphs, gwlib, ising
# Ordered phase test: generic rule with s=2 < 1+sqrt2 on a 128x128 torus (the walker wraps around; finite graph).
g = graphs.square(128); dist = gwlib.bfs(g)
for rule in ('RLL', 'RRRLRL'):
    R = gwlib.run(g, rule, 1e9); s = gwlib.s_of(rule); t = 1 / s
    A = R.E / 4; A0 = A[g.vert[g.home]]
    K = np.arctanh(t); M2 = (1 - np.sinh(2 * K) ** -4) ** 0.25
    print('%s s=%g on 128^2 torus, 1e9 steps: A(0)=%.4e  A(r=1)/A(0)=%.5f (Onsager nn %.5f)  mean A(dist 20..40)/A(0)=%.5f, A(dist 60..120)/A(0)=%.5f (Yang M^2=%.5f); vertices visited %d' % (
        rule, s, A0, A[dist == 1].mean() / A0, ising.onsager_nn(t), A[(dist >= 20) & (dist <= 40)].mean() / A0, A[(dist >= 60) & (dist <= 120)].mean() / A0, M2, (R.E > 0).sum()))
