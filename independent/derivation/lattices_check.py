"""Rerun three of the lattice results with this directory's code (under a minute).
Writes ../../data/lattices.json. Run it from this directory, after `make lattices` at the top level
(which is  gcc -O3 -o gw gw.c  &&  gcc -O3 -DINSTR -o gwx gw.c  here).
"""
import json

import graphs
import gwlib
import ising

CASES = [("hexagonal", graphs.hexagonal, "CCCCOCO", ising.kappa_hex, 3),
         ("triangular", graphs.triangular, "CCCCCOO", ising.kappa_tri, 6),
         ("square", graphs.square, "CCCOO", ising.kappa_sq, 4)]

out = []
for name, build, pattern, exact, degree in CASES:
    g = build(256)
    R = gwlib.run(g, pattern, 3e8)
    k, err, nv = gwlib.kappa_bulk(R, gwlib.bfs(g), rmin=3, emin=1e4)
    s = gwlib.s_of(pattern)
    out.append(dict(lattice=name, pattern=pattern, s=float(s), kappa=float(k), error=float(err), vertices=int(nv),
                    ising=float(exact(s)), tree=float(s + (degree - 1) / s), reached_boundary=bool(R.hit)))
    print(f"{name:10s} pattern {pattern} s = {s}: kappa = {k:.5f} +- {err:.5f} over {nv} vertices; "
          f"Ising mass shell {exact(s):.5f}; tree {s + (degree - 1) / s:.5f}; reached the boundary: {bool(R.hit)}")
json.dump(out, open("../../data/lattices.json", "w"), indent=1)
