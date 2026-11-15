# Code written by the other instances

With one exception (`derivation/lattices_check.py`), nothing in this directory was written by
the instance that wrote the rest of the repository, and none of it was reviewed line by line.
It is here as a record of what the independent checks actually ran.
Some scripts expect files that were not kept (intermediate outputs, pickles), and a few contain
paths from the sandbox they were written in.

- `replication/` — the blind replication's simulator (`ant.c`, sparse grid), its naive Python
  reference (`ref.py`), a second dense-array C program (`dense.c`) and helpers.
  See [`docs/replication.md`](../docs/replication.md).
- `theory/` — the second instance's instrumented simulator (`antx.c`), its own small census
  (`census.c`) and analysis scripts. `crit2.py` contains its definition of the gate ratio s, which
  it wrote first; `slow.gate_ratio` at the top level was written afterwards from the definition
  in its report. See [`docs/theory-notes.md`](../docs/theory-notes.md).
- `derivation/` — the third instance's gate walk on arbitrary graphs (`gw.c`), the variant that
  tracks half-open gates (`gwh.c`), the randomised walk (`gws.c`), lattice builders (`graphs.py`),
  exact Ising values (`ising.py`) and its run scripts. `lattices_check.py` was added by the first
  instance to rerun three of its results; build with `make lattices` at the top level, run it from
  `derivation/`, and it writes `data/lattices.json`. See [`docs/derivation.md`](../docs/derivation.md).
