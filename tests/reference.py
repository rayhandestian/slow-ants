"""Slow, obviously-correct reference ant. Test utility only.

Convention (shared with the C simulator):
  heading 0=up (y-1), 1=right (x+1), 2=down (y+1), 3=left (x-1)
  each step: read colour c under the ant, turn by rule[c] (R = clockwise),
  recolour the cell to (c+1) mod n, move one cell forward.
"""

DX = (0, 1, 0, -1)
DY = (-1, 0, 1, 0)


def simulate(rule, steps):
    n = len(rule)
    grid = {}
    x = y = 0
    d = 0
    seq = []
    origin_arrivals = []
    for t in range(1, steps + 1):
        c = grid.get((x, y), 0)
        d = (d + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        seq.append((c, d))
        x += DX[d]
        y += DY[d]
        if (x, y) == (0, 0):
            origin_arrivals.append(t)
    return {"grid": grid, "x": x, "y": y, "dir": d, "seq": seq,
            "origin_arrivals": origin_arrivals}


def periodic_onset(seq, p):
    """Smallest index i such that seq[j] == seq[j+p] for every j >= i."""
    i = len(seq) - p
    while i > 0 and seq[i - 1] == seq[i - 1 + p]:
        i -= 1
    return i
