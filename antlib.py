"""Thin Python wrapper around the C simulator."""
import json
import pathlib
import subprocess

import numpy as np

BIN = pathlib.Path(__file__).parent / "ant"


def run(rule, steps, lg=12, dump=None, maxdim=2048):
    cmd = [str(BIN), rule, str(int(steps)), str(int(lg))]
    if dump is not None:
        cmd += [str(dump), str(int(maxdim))]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def read_dump(path):
    """Grid crop as uint8: 0 = never visited, 1 + colour otherwise."""
    with open(path, "rb") as f:
        w, h, _stride, _n = np.frombuffer(f.read(16), dtype=np.uint32)
        return np.frombuffer(f.read(), dtype=np.uint8).reshape(int(h), int(w))


def visits(rule, steps, lg=10):
    """Per-cell visit counts: (uint64 array, x0, y0), with array[0, 0] at (x0, y0) relative to the origin."""
    import os
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
        path = f.name
    try:
        subprocess.run([str(BIN.parent / "visits"), rule, str(int(steps)), str(int(lg)), path],
                       check=True, capture_output=True, text=True)
        with open(path, "rb") as f:
            w, h, x0, y0 = np.frombuffer(f.read(32), dtype=np.int64)
            return np.frombuffer(f.read(), dtype=np.uint64).reshape(int(h), int(w)).copy(), int(x0), int(y0)
    finally:
        os.unlink(path)


def resampled_visits(rule, steps, keep, seed=1, lg=10):
    """Visit counts for the resampled ant (see resample.c), in the format of visits().
    keep: 'L', 'R' or 'LR', the letters whose parity each cell remembers."""
    import os
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
        path = f.name
    try:
        subprocess.run([str(BIN.parent / "resample"), rule, str(int(steps)), str(int(lg)), path, keep, str(int(seed))],
                       check=True, capture_output=True, text=True)
        with open(path, "rb") as f:
            w, h, x0, y0 = np.frombuffer(f.read(32), dtype=np.int64)
            return np.frombuffer(f.read(), dtype=np.uint64).reshape(int(h), int(w)).copy(), int(x0), int(y0)
    finally:
        os.unlink(path)


def reach(rule, steps, lg=10):
    """First-arrival times: {'U'|'D'|'L'|'R': {distance: step count}}."""
    out = subprocess.run([str(BIN.parent / "reach"), rule, str(int(steps)), str(int(lg))],
                         check=True, capture_output=True, text=True).stdout
    res = {k: {} for k in "UDLR"}
    for line in out.splitlines():
        k, d, t = line.split()
        res[k][int(d)] = int(t)
    return {k: v for k, v in res.items() if v}
