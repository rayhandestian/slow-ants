import sys, time, numpy as np
sys.path.insert(0, '/home/claude/ants')
import antlib, graphs, gwlib
g = graphs.square(256)
print('faces', g.faces())
dist = gwlib.bfs(g)
for rule, steps in (('RRRLL', 1e8), ('RRRRRLRL', 1e8)):
    t = time.time(); R = gwlib.run(g, rule, steps, instr=True); t1 = time.time() - t
    Ne = R.Kd + R.Kd[g.opp]; Ne = np.sort(Ne[np.arange(g.nd) < g.opp]); Ne = Ne[Ne > 0]
    arr, x0, y0 = antlib.visits(rule, steps, 10)
    v = np.sort(arr[arr > 0].astype(float))
    print(rule, 'time %.2fs' % t1, 'cells', len(Ne), len(v), 'identical multisets:', len(Ne) == len(v) and bool((Ne == v).all()))
    gwlib.show(R, dist, emin=3e3)
