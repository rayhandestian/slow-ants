"""Recompute the answers that were sealed before the blind replication and compare them with
data/prereg.json. The sealed file is never rewritten: its SHA-256 is quoted in docs/replication.md."""
import json
import subprocess

from look import final
from rules import primitive_rules


def main():
    R = final()

    def hw(rule):
        r = R[rule]
        return {"period": r["period"], "drift": sorted([abs(r["dx"]), abs(r["dy"])]), "onset": r["onset"]} if r["highway"] else None

    def box(rule, steps):
        b = json.loads(subprocess.run(["./ant", rule, str(steps), "12"], capture_output=True, text=True).stdout)["bbox"]
        return [b[2] - b[0] + 1, b[3] - b[1] + 1]

    q6 = sorted(r for n in range(2, 9) for r in primitive_rules(n) if R[r]["highway"] and R[r]["onset"] <= 10_000_000)
    pre = {
        "Q1_RL": hw("RL"), "Q2_RLRLLRLRLLRL": hw("RLRLLRLRLLRL"), "Q3_RLRLRLLRL": hw("RLRLRLLRL"),
        "Q4_RkL": {k: hw("R" * k + "L") for k in range(1, 12)},
        "Q5_RRRRRRLL_extent": {f"1e{e}": box("RRRRRRLL", 10 ** e) for e in range(2, 10)},
        "Q6_len<=8_onset<=1e7": q6, "Q6_count": len(q6), "Q6_details": {r: hw(r) for r in q6},
        "Q7_RRRRRRRRRLL_extent_2e8": box("RRRRRRRRRLL", 200_000_000), "Q8_RRLRLR": hw("RRLRLR"),
    }
    sealed = json.load(open("data/prereg.json"))
    recomputed = json.loads(json.dumps(pre))            # the same types as a file read back
    for key in sorted(set(sealed) | set(recomputed)):
        print(f"{key:28s} {'matches' if sealed.get(key) == recomputed.get(key) else 'DIFFERS'}")
    if sealed != recomputed:
        raise SystemExit("the stored census no longer gives the sealed answers")


if __name__ == "__main__":
    main()
