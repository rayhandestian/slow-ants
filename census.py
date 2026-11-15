"""Run one tier of the census.

  census.py TIER STEPS LOG2SIDE MAXN [PREV_TIER]

With PREV_TIER, only ants not yet confirmed as highways there are re-run
(and a thumbnail of each is dumped). Appends one JSON line per ant to
data/TIER.jsonl and skips ants already present, so it can be resumed.
"""
import json
import os
import sys
import time
from multiprocessing import Pool

from antlib import run
from rules import primitive_rules

OUT = "data"


def load(tier):
    path = f"{OUT}/{tier}.jsonl"
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def work(args):
    rule, steps, lg, thumb = args
    dump = f"{OUT}/thumbs/{rule}.bin" if thumb else None
    t0 = time.time()
    r = run(rule, steps, lg, dump, 384)
    r["secs"] = round(time.time() - t0, 2)
    r["budget"] = steps
    r["lg"] = lg
    return r


def main():
    tier, steps, lg, maxn = sys.argv[1], int(float(sys.argv[2])), int(sys.argv[3]), int(sys.argv[4])
    prev = sys.argv[5] if len(sys.argv) > 5 else None
    if prev:
        todo = [r["rule"] for r in load(prev) if not r["highway"] and r["n"] <= maxn]
    else:
        todo = [r for n in range(2, maxn + 1) for r in primitive_rules(n)]
    done = {r["rule"] for r in load(tier)}
    todo = [r for r in todo if r not in done]
    os.makedirs(f"{OUT}/thumbs", exist_ok=True)
    print(f"{tier}: {len(todo)} ants to run, {len(done)} already done", flush=True)
    with Pool(2) as pool, open(f"{OUT}/{tier}.jsonl", "a") as f:
        jobs = [(r, steps, lg, prev is not None) for r in todo]
        for i, r in enumerate(pool.imap_unordered(work, jobs), 1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 500 == 0:
                print(f"  {i}/{len(todo)}", flush=True)


if __name__ == "__main__":
    main()
