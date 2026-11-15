import sys, time, numpy as np
import graphs, gwlib
steps = float(sys.argv[1]); which = sys.argv[2]; rules = sys.argv[3:]
mk = dict(
    ch2planar=lambda: graphs.chain(4000, [0, 3], [1, 2], 4, name='ch2planar'),      # order at k: a_{k-1}, a_k, b_k, b_{k-1}
    ch2uudd=lambda: graphs.chain(4000, [0, 1], [2, 3], 4, name='ch2uudd'),          # a_{k-1}, b_{k-1}, a_k, b_k
    ch2udud=lambda: graphs.chain(4000, [0, 2], [1, 3], 4, name='ch2udud'),          # a_{k-1}, a_k, b_{k-1}, b_k
    ch3=lambda: graphs.chain(4000, [0, 1, 2], [3, 4, 5], 6, name='ch3'),
    ch3alt=lambda: graphs.chain(4000, [0, 2, 4], [1, 3, 5], 6, name='ch3alt'),
    ch2loop=lambda: graphs.chain(4000, [0, 1], [3, 4], 6, loops=[(2, 5)], name='ch2loop'),  # tri quotient: up,up,right,down,down,left
    ch21=lambda: graphs.chain_alt(4000),
    cac4_2=lambda: graphs.cactus(4, 2, 7), cac3_2=lambda: graphs.cactus(3, 2, 9), cac3_3=lambda: graphs.cactus(3, 3, 6),
    cac4_3=lambda: graphs.cactus(4, 3, 5), cac5_2=lambda: graphs.cactus(5, 2, 6), cac6_2=lambda: graphs.cactus(6, 2, 5),
    Z3=lambda: graphs.cubic(40), Z3b=lambda: graphs.cubic(40, [0, 3, 1, 4, 2, 5], name='Z3b'),
    kagome=lambda: graphs.kagome(128), sqoct=lambda: graphs.sq_oct(128), elong=lambda: graphs.elong_tri(128),
)
if which.startswith('hyp'):
    p, q, r = map(int, which[3:].split('_')); g = graphs.hyperbolic(p, q, r)
else:
    g = mk[which]()
g.name = which
dist = gwlib.bfs(g); d = int(np.bincount(g.vert).max())
print(which, 'nv', g.nv, 'nd', g.nd, 'deg', d, 'faces', g.faces(), 'maxdist', dist.max())
for rule in rules:
    t = time.time(); R = gwlib.run(g, rule, steps); t1 = time.time() - t
    s = gwlib.s_of(rule)
    ks = [gwlib.kappa_bulk(R, dist, r) for r in (1, 2, 3)]
    rad = dist[R.E > 0].max()
    sh = gwlib.kappa_shells(R, dist, emin=1e4, rmax=8)
    print('%-9s %-12s s=%.3f k(r>=1)=%.5f k(r>=2)=%.5f+-%.5f k(r>=3)=%.5f | tree=%.5f | rad %d hits %d %.1fs' % (
        which, rule, s, ks[0][0], ks[1][0], ks[1][1], ks[2][0], s + (d - 1) / s, rad, R.hit, t1))
    print('      shells: ' + ' '.join('%d:%.5f' % (r, k) for r, c, k, *_ in sh))
    sys.stdout.flush()
