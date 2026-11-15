"""Helpers for browsing census results as contact sheets."""
import json
import math
import os

from antlib import read_dump
from render import grid, sheet
from slow import all_runs_even

THR = [16.0 * 2 ** (k / 4) for k in range(64)]


def load(tier):
    return [json.loads(l) for l in open(f"data/{tier}.jsonl")]


def radius_at(r, t):
    """All-time max radius (roughly) reached by time t."""
    k = sum(1 for x in r["tcross"] if x <= t)
    return THR[k - 1] if k else 12.0


def highway_steps(r, lengths=1.6):
    """Enough steps to show the blob plus a stretch of highway `lengths` blob-radii long."""
    R = radius_at(r, r["onset"])
    per = math.ceil(lengths * R / max(abs(r["dx"]), abs(r["dy"])))
    return r["onset"] + max(per, 12) * r["period"]


def highway_item(r, lengths=1.6):
    arr, _ = grid(r["rule"], highway_steps(r, lengths), lg=13, maxdim=600)
    return (f"{r['rule']}\np={r['period']} d=({r['dx']},{r['dy']})", arr)


def thumb_item(r, extra=""):
    arr = read_dump(f"data/thumbs/{r['rule']}.bin")
    return (f"{r['rule']}\n{extra}", arr)


def trail_item(r, span=220, win=180):
    """Close-up of the highway's repeating weave, cut from the middle of a fresh stretch."""
    dmax = max(abs(r["dx"]), abs(r["dy"]))
    K = math.ceil(span / dmax)
    arr, res = grid(r["rule"], r["onset"] + K * r["period"], lg=13)
    cx = res["x"] - (K // 2) * r["dx"] - res["dump"]["x0"]
    cy = res["y"] - (K // 2) * r["dy"] - res["dump"]["y0"]
    h = win // 2
    y0, x0 = max(cy - h, 0), max(cx - h, 0)
    return (f"{r['rule']}\np={r['period']} d=({r['dx']},{r['dy']})", arr[y0:cy + h, x0:cx + h])


cyc_even = all_runs_even


def key(r):
    """Rules sharing this key walk identically: the letters the ant actually read."""
    return r["rule"] if r["wrapped"] else r["rule"][:max(r["depth"], 1)]


def final():
    out = {}
    for tier in ("A", "B", "C", "X"):
        if os.path.exists(f"data/{tier}.jsonl"):
            for r in load(tier):
                out[r["rule"]] = r
    return out


def hcn(r):
    return r["hc"] / math.log2(r["n"])
