# Independent brute-force period/onset finder on traces from the slow Python reference.
import numpy as np, sys
sys.path.insert(0, '/home/claude/replica')
from ref import simulate, DX, DY

def analyse(rule, T, pmax):
    _, _, _, _, _, tr = simulate(rule, T, True)
    a = np.array([c | (d << 4) for c, d in tr], dtype=np.uint8)
    for p in range(1, pmax + 1):
        mis = np.nonzero(a[:-p] != a[p:])[0]
        t0 = 0 if len(mis) == 0 else int(mis[-1]) + 1
        if T - t0 >= 50 * p:
            dx = sum(DX[d] for c, d in tr[T - p:]); dy = sum(DY[d] for c, d in tr[T - p:])
            return p, (min(abs(dx), abs(dy)), max(abs(dx), abs(dy))), t0
    return None

cases = [("RL", 30000, 300)] + [("R" * k + "L", 20000, 300) for k in range(2, 12)] + [
    ("RRLLLRR", 20000, 300), ("RRRLLLR", 40000, 600), ("RLRLRLRR", 20000, 300), ("RRLRRRLL", 30000, 500),
    ("RRRLLL", 10000, 200), ("RRLLRLR", 10000, 200), ("RRLRRLL", 10000, 200), ("RRRLLRLR", 20000, 300)]
for rule, T, pmax in cases:
    print(rule, T, analyse(rule, T, pmax))
