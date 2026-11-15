import sys, time, numpy as np
import graphs, gwlib
steps = float(sys.argv[1]) if len(sys.argv) > 1 else 3e8
def nsew(s, lst): return [lst[1], lst[3], lst[0], lst[2]]
def rev_odd(s, lst): return lst if s == 0 else lst[::-1]
G = {}
G['Z2 planar'] = graphs.square(256)
G['Z2 order NSEW'] = graphs.square(256, perm=nsew); G['Z2 order NSEW'].name = 'Z2nsew'
G['Z2 rev on odd'] = graphs.lattice([(1, 1), (1, -1)], [(0, 0), (0.5, 0.5)], 128, 1.0, name='Z2rev', perm=rev_odd)
G['hex planar'] = graphs.hexagonal(256)
G['hex rev on odd'] = graphs.hexagonal(256, perm=rev_odd); G['hex rev on odd'].name = 'hexrev'
G['tri planar'] = graphs.triangular(256)
G['tree3'] = graphs.tree(3, 17); G['tree4'] = graphs.tree(4, 11); G['tree5'] = graphs.tree(5, 9)
for k, g in G.items(): print(k, 'nd', g.nd, 'faces', g.faces())
rules = ['RRRLL', 'RRRRRLL', 'RRRRRLRL', 'RRRRLRL', 'RRLL']
for k, g in G.items():
    dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
    for rule in rules:
        t = time.time(); R = gwlib.run(g, rule, steps); t1 = time.time() - t
        s = gwlib.s_of(rule); f = gwlib.forms(s, d)
        kb = [gwlib.kappa_bulk(R, dist, rmin) for rmin in (1, 2, 3)]
        rad = dist[R.E > 0].max()
        print('%-15s %-9s s=%.2f  k(r>=1)=%.5f k(r>=2)=%.5f+-%.5f k(r>=3)=%.5f | tree=%.5f u+d/u=%.5f | rad %d hits %d %.1fs' % (
            k, rule, s, kb[0][0], kb[1][0], kb[1][1], kb[2][0], f['tree'], f['law'], rad, R.hit, t1))
    sys.stdout.flush()
