import math

import numpy as np
import pytest

from antlib import read_dump, run
from reference import periodic_onset, simulate


def H(*ps):
    return -sum(p * math.log2(p) for p in ps if p > 0)


# ---- hand-simulated fixtures (worked out on paper, see reference.py for the convention)

def test_langton_after_4_steps_is_back_at_origin_facing_up():
    r = run("RL", 4, lg=10)
    assert (r["x"], r["y"], r["dir"]) == (0, 0, 0)
    assert r["nret"] == 1 and r["lastret"] == 4
    assert r["visited"] == 4


def test_langton_after_10_steps_by_hand():
    r = run("RL", 10, lg=10)
    assert (r["x"], r["y"], r["dir"]) == (-1, 1, 2)
    assert r["visited"] == 7
    assert r["nret"] == 2 and r["lastret"] == 8
    assert r["steps"] == 10


def test_entropy_statistics_on_hand_worked_grid():
    # After 10 steps of RL the 7 visited cells hold six 1s and one 0.
    # Exactly one (left, up) context -- (unvisited, 1) -- occurs twice with
    # different outcomes; every other context is unique.
    r = run("RL", 10, lg=10)
    assert r["h1"] == pytest.approx(H(1 / 7, 6 / 7), abs=1e-4)
    assert r["hc"] == pytest.approx(2 / 7, abs=1e-4)


# ---- agreement with the slow reference implementation

@pytest.mark.parametrize("rule,steps", [
    ("RL", 12345),
    ("RLR", 5000),
    ("RRLL", 7777),
    ("RLLLLLRRL", 20000),
    ("RRLLLRLLLRRR", 30000),
])
def test_final_grid_and_pose_match_reference(rule, steps, tmp_path):
    ref = simulate(rule, steps)
    path = tmp_path / "g.bin"
    r = run(rule, steps, lg=11, dump=path, maxdim=1 << 20)
    assert (r["x"], r["y"], r["dir"]) == (ref["x"], ref["y"], ref["dir"])
    arr = read_dump(path)
    d = r["dump"]
    assert d["stride"] == 1
    got = {(d["x0"] + int(j), d["y0"] + int(i)): int(arr[i, j]) - 1
           for i, j in zip(*np.nonzero(arr))}
    assert got == ref["grid"]
    assert r["visited"] == len(ref["grid"])


def test_origin_returns_match_reference():
    ref = simulate("RRLL", 20000)
    r = run("RRLL", 20000, lg=11)
    assert r["nret"] == len(ref["origin_arrivals"])
    assert r["lastret"] == ref["origin_arrivals"][-1]


# ---- highway detection

def test_langton_highway_has_period_104_and_moves_two_cells_diagonally():
    r = run("RL", 500_000, lg=12)
    assert r["highway"] is True
    assert r["period"] == 104
    assert (abs(r["dx"]), abs(r["dy"])) == (2, 2)
    assert r["escaped"] is True
    assert r["steps"] < 500_000


def test_langton_highway_onset_matches_reference():
    ref = simulate("RL", 14000)
    want = periodic_onset(ref["seq"], 104)
    assert 9900 < want < 10100          # the literature's "about 10,000 steps"
    r = run("RL", 500_000, lg=12)
    assert r["onset"] == want


def test_budget_ending_just_after_onset_does_not_confirm_a_highway():
    r = run("RL", 11_000, lg=12)
    assert r["highway"] is False
    assert r["steps"] == 11_000
    assert r["escaped"] is False


def test_symmetric_ant_is_not_flagged_as_highway():
    r = run("RRLL", 2_000_000, lg=12)
    assert r["highway"] is False


def test_square_filling_ant_is_not_flagged_as_highway():
    # mirror image of Wikipedia's LRRRRRLLR, which fills a growing square
    r = run("RLLLLLRRL", 3_000_000, lg=12)
    assert r["highway"] is False


# ---- thumbnails

def test_strided_dump_is_a_point_sample_of_the_full_dump(tmp_path):
    full, small = tmp_path / "full.bin", tmp_path / "small.bin"
    rf = run("RLR", 200_000, lg=11, dump=full, maxdim=1 << 20)
    rs = run("RLR", 200_000, lg=11, dump=small, maxdim=64)
    a, b = read_dump(full), read_dump(small)
    k = rs["dump"]["stride"]
    assert k > 1
    assert max(b.shape) <= 64
    assert (rs["dump"]["x0"], rs["dump"]["y0"]) == (rf["dump"]["x0"], rf["dump"]["y0"])
    assert np.array_equal(b, a[::k, ::k])


# ---- how much of its rule string an ant has actually consulted

@pytest.mark.parametrize("rule,steps,depth,wrapped", [
    ("RL", 4, 1, False),       # four cells, each visited once: only rule[0] read
    ("RL", 5, 2, True),        # origin read a second time -> its colour wraps
    ("RRRRL", 16, 4, False),   # four laps of a 2x2 block
    ("RRRRL", 17, 5, True),    # fifth visit to the origin reads the final L
    ("RRRRL", 100, 5, True),
    ("RRRRLL", 17, 5, False),  # same walk, longer rule: five letters read, no wrap yet
])
def test_depth_counts_rule_letters_consulted(rule, steps, depth, wrapped):
    r = run(rule, steps, lg=10)
    assert r["depth"] == depth
    assert r["wrapped"] is wrapped
