import sys, time, numpy as np
import graphs, gwlib
g = graphs.square(256); dist = gwlib.bfs(g)
for rule, steps in (('RRRLL', 1e9), ('RRRRRLRL', 1e9), ('RRRRRLL',1e9)):
    t = time.time(); R = gwlib.run(g, rule, steps); t1 = time.time() - t
    s = gwlib.s_of(rule); f = gwlib.forms(s)
    for rmin in (1, 2, 3, 4):
        k, err, nv = gwlib.kappa_bulk(R, dist, rmin)
        print('%-10s s=%.3f rmin=%d kappa=%.6f +- %.6f  law=%.6f tree=%.6f  (nv=%d, %.1fs)' % (rule, s, rmin, k, err, f['law'], f['tree'], nv, t1))
