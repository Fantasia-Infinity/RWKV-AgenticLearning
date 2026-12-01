"""Summarize G1m-1.5B DAPO-100 / SAO-100 eval JSONs and compare with old G1l runs."""
from __future__ import annotations
import glob, json, statistics
from pathlib import Path

R = Path("/scratch-shared/szhang2/rwkv-agentic/results")
STEPS = [25, 50, 75, 100]
OLD_DAPO = {25: 30.50, 50: 40.38, 75: 38.88, 100: 40.75}
OLD_SAO = {25: 27.75, 50: 43.50, 75: 28.62, 100: 28.12}


def avg4(files):
    f = sorted(glob.glob(str(R / files)))
    if not f:
        return None, None
    d = json.load(open(f[-1]))
    rec = d.get("records", [])
    val = statistics.mean(sum(r["correct"]) / len(r["correct"]) for r in rec) * 100
    pass4 = sum(1 for r in rec if any(r["correct"])) / len(rec) * 100
    return val, pass4


def main():
    rows = []
    for name, pattern, old in [
        ("DAPO-100", "g1m-dapo100-{s}-*.json", OLD_DAPO),
        ("SAO-100", "g1m-sao100-{s}-*.json", OLD_SAO),
    ]:
        for s in STEPS:
            val, p4 = avg4(pattern.format(s=s))
            rows.append((name, s, val, p4, old[s]))
    print(f"{'run':10s} {'step':>4s} {'G1m avg@4':>10s} {'G1m pass@4':>11s} {'G1l avg@4':>10s} {'Δpp':>7s}")
    for name, s, val, p4, old in rows:
        v = "—" if val is None else f"{val:.2f}"
        p = "—" if p4 is None else f"{p4:.2f}"
        d = "—" if val is None else f"{val-old:+.2f}"
        print(f"{name:10s} {s:4d} {v:>10s} {p:>11s} {old:10.2f} {d:>7s}")
    for label, pat in [("G1m base", "g1m-base-avg4-*.json"), ("G1m math-SFT", "g1m-sft-avg4-*.json")]:
        val, p4 = avg4(pat)
        if val is not None:
            print(f"{label}: avg@4={val:.2f} pass@4={p4:.2f}")
    print("old G1l: base 21.0 / 50.0; math-SFT 17.5 (avg@4) / greedy 40.5")


if __name__ == "__main__":
    main()
