"""Does the row factor depend on where in its cycle a rule starts? About a minute. Writes data/rotations.json.

Rotating a rule leaves its cyclic word, its conserved parities and its gate ratio unchanged, so the
conjecture assigns every rotation the same statistics. A rotation is the same ant started on a grid
whose cells are all in some other colour. Two words far above the threshold s = 1 + sqrt2 and two
close to it (the two that an earlier estimator had reported as missing the formula).
"""
import json
import subprocess
import sys

from slow import gate_ratio, measure

WORDS = ["RRRRRLL", "RRRRRLLLL", "RRRLLLLLLRL", "RRRRRLLLLRRLLLR"]


def main(steps=3 * 10**8):
    out = []
    for word in WORDS:
        s = gate_ratio(word)
        pred = float((s - 1 / s) / 2)
        errs = []
        print(f"{word}: s = {s}, (s - 1/s)/2 = {pred:.4f}")
        for k in range(len(word)):
            rot = word[k:] + word[:k]
            assert gate_ratio(rot) == s
            row = dict(word=word, rule=rot, s=str(s), predicted=pred, steps=steps)
            try:
                m = measure(rot, steps)
                row.update(m)
                errs.append(100 * (m["rows"] / pred - 1))
                print(f"   {rot:16s} rows {m['rows']:.4f} ({errs[-1]:+.2f}%)  columns {m['cols']:.4f} ({100 * (m['cols'] / pred - 1):+.2f}%)"
                      f"  rows, far window {m['rows_far']:.4f} ({100 * (m['rows_far'] / pred - 1):+.2f}%)  box {m['box'][0]}x{m['box'][1]}", flush=True)
            except subprocess.CalledProcessError:       # not a slow ant from this start
                row.update(rows=None, cols=None)
                print(f"   {rot:16s} left the 2048-cell grid", flush=True)
            out.append(row)
        print(f"   row factor against (s - 1/s)/2 over {len(errs)} rotations: {min(errs):+.2f}% to {max(errs):+.2f}%")
    if steps == 3 * 10**8:                              # only the standard run is stored
        json.dump(out, open("data/rotations.json", "w"), indent=1)


if __name__ == "__main__":
    main(*(int(float(a)) for a in sys.argv[1:2]))
