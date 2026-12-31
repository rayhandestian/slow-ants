"""lean/Statements.lean states the theorems of docs/attempt.md for a proof assistant and proves none. This test
compiles it, if Lean 4 is to be had (on the PATH, or named in the environment variable LEAN), and compares the
short runs at its end with a slow ant written here."""
import os
import pathlib
import shutil
import subprocess

import pytest

LEAN = os.environ.get("LEAN") or shutil.which("lean")
FILE = pathlib.Path(__file__).parent.parent / "lean" / "Statements.lean"


def poses(rule, steps):
    """(x, y, heading) before each of the first `steps` steps, and after the last."""
    n, grid, x, y, h, out = len(rule), {}, 0, 0, 0, []
    for _ in range(steps + 1):
        out.append((x, y, h))
        c = grid.get((x, y), 0)
        h = (h + (1 if rule[c] == "R" else 3)) % 4
        grid[(x, y)] = (c + 1) % n
        x, y = x + (0, 1, 0, -1)[h], y + (-1, 0, 1, 0)[h]
    return out


def downs(rule, steps):
    p = poses(rule, steps)
    return [p[t][0] for t in range(steps) if p[t][1] == 0 and p[t + 1][1] == 1]


def in_pairs(rule, steps):
    d = downs(rule, steps)
    return all(d[2 * k] == d[2 * k + 1] for k in range(len(d) // 2))


def test_the_slow_ant_of_this_file_agrees_with_the_statements_in_words():
    assert downs("RRRRLL", 20) == [1, 1, 1, 1]
    assert in_pairs("RRRRLL", 400) and in_pairs("RRLLRR", 400) and in_pairs("RRLLRRLLLL", 400)
    assert not in_pairs("RRRLL", 400)


@pytest.mark.skipif(LEAN is None, reason="Lean 4 is not installed (set LEAN to its path)")
def test_the_lean_statements_compile_without_sorry_and_their_short_runs_agree_with_the_slow_ant():
    done = subprocess.run([LEAN, str(FILE)], capture_output=True, text=True, timeout=900)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "sorry" not in FILE.read_text().split("namespace SlowAnts")[1]
    lines = done.stdout.strip().splitlines()
    assert len(lines) == 4, done.stdout
    assert lines[0] == str(downs("RRRRLL", 60))
    assert lines[1] == "(true, true, true)"
    assert lines[2] == "false"
    p, d = poses("RRRRLL", 600), downs("RRRRLL", 600)
    net = sum(1 for x in d if x > 0) - sum(1 for x in d if x < 0)
    far = max(max(abs(x), abs(y)) for x, y, _ in p)
    home = sum(1 for q in p[:600] if q in ((0, 0, 0), (1, 0, 1), (1, 1, 2), (0, 1, 3)))
    assert lines[3] == f"({net}, {far}, {home})"
