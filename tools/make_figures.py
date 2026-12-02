"""Generate the RL result figures from reports/data/2026-12-02-figure-data.json.

No GPU / no scratch dependency: the JSON snapshot is the source of truth.
Usage: python tools/make_figures.py [--out-dir reports/figures] [--only fig1,fig2]
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports/data/2026-12-02-figure-data.json"
C = {"g1l": "#0072B2", "g1m": "#E69F00", "eos": "#009E73", "peft": "#CC79A7",
     "gray": "#666666", "light": "#B0B0B0", "sky": "#56B4E9"}
MARK = {"DAPO": "o", "SAO": "s"}


def style():
    plt.rcParams.update({
        "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
        "legend.fontsize": 8, "xtick.labelsize": 9, "ytick.labelsize": 9,
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.dpi": 140, "savefig.dpi": 300, "savefig.bbox": "tight",
    })


def load():
    return json.loads(DATA.read_text())


def curve(ax, run, color, ls="-", marker=None, lw=2.0, alpha=1.0, label=None, annotate=True):
    marker = marker or MARK.get(run["algo"], "o")
    ax.plot(run["steps"], run["avg4"], color=color, ls=ls, marker=marker, ms=6,
            lw=lw, alpha=alpha, label=label or run["label"], clip_on=False)
    if annotate:
        for s, v in zip(run["steps"], run["avg4"]):
            ax.annotate(f"{v:.1f}", (s, v), textcoords="offset points", xytext=(0, 7),
                        ha="center", fontsize=7.2, color=color, alpha=alpha)


def refline(ax, y, text, color=C["gray"], ls=":", x=24):
    ax.axhline(y, color=color, ls=ls, lw=1.1, alpha=0.9, zorder=1)
    ax.text(x, y + 0.7, text, color=color, fontsize=8, va="bottom")


def finish(ax, title, ylim=(8, 46), xlim=(20, 106)):
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel("training step")
    ax.set_ylabel("GSM8K avg@4 (%)")
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.set_xticks([25, 50, 75, 100])
    ax.grid(axis="y", color="#E5E5E5", lw=0.7)
    ax.set_axisbelow(True)


def fig1(d, out):
    runs = d["runs"]; refs = d["references"]
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))
    ax = axes[0, 0]
    curve(ax, runs["g1l_dapo100"], C["g1l"], "-", label="DAPO-100")
    curve(ax, runs["g1l_sao100"], C["g1l"], "--", alpha=0.75, label="SAO-100")
    refline(ax, refs["g1l_base"]["avg4"], "base 21.0")
    refline(ax, refs["g1l_sft"]["avg4"], "SFT 17.5")
    finish(ax, "G1l-1.5B: 100-step DAPO vs SAO")
    ax.legend(loc="lower right", frameon=False)

    ax = axes[0, 1]
    curve(ax, runs["g1m_dapo100"], C["g1m"], "-", label="DAPO, EOS-less", annotate=False)
    curve(ax, runs["g1m_sao100"], C["g1m"], "--", alpha=0.8, label="SAO, EOS-less", annotate=False)
    curve(ax, runs["g1m_dapo100_eos"], C["eos"], "-", label="DAPO, EOS fixed", annotate=False)
    curve(ax, runs["g1m_sao100_eos"], C["eos"], "--", alpha=0.85, label="SAO, EOS fixed", annotate=False)
    refline(ax, refs["g1m_base"]["avg4"], "base 19.9", x=82)
    refline(ax, refs["g1m_sft_eos"]["avg4"], "EOS SFT 17.0")
    finish(ax, "G1m-1.5B: EOS-less vs EOS-fixed")
    ax.legend(loc="lower right", frameon=False, ncol=2)

    ax = axes[1, 0]
    curve(ax, runs["g1m_dapo100"], C["gray"], ":", lw=1.4, alpha=0.75, label="DAPO full (ref)", annotate=False)
    curve(ax, runs["g1m_sao100"], C["gray"], ":", lw=1.4, alpha=0.75, label="SAO full (ref)", annotate=False)
    curve(ax, runs["g1m_dapo_peft_lr1e5"], C["peft"], "-", lw=1.8, alpha=0.65, label="DAPO PEFT r16, lr1e-5 (collapse)")
    curve(ax, runs["g1m_dapo_peft_lr1e6"], C["peft"], "-", label="DAPO PEFT r16, lr1e-6")
    curve(ax, runs["g1m_sao_peft"], C["peft"], "--", alpha=0.85, label="SAO PEFT r16, lr1e-5")
    refline(ax, refs["g1m_sft_eos"]["avg4"], "EOS SFT 17.0")
    finish(ax, "G1m-1.5B: RL with NoRA r16 policy", ylim=(0, 46))
    ax.annotate("collapse at lr=1e-5", xy=(75, 1.12), xytext=(50, 6.0),
                fontsize=8, color=C["peft"], arrowprops=dict(arrowstyle="->", color=C["peft"], lw=1))
    ax.legend(loc="upper left", frameon=False, fontsize=7.2)

    ax = axes[1, 1]
    groups = [
        ("DAPO", [("g1l_dapo100", "G1l\nfull", C["g1l"]),
                  ("g1m_dapo100", "G1m\nfull", C["g1m"]),
                  ("g1m_dapo100_eos", "G1m\nEOS", C["eos"]),
                  ("g1m_dapo_peft_lr1e6", "G1m\nPEFT", C["peft"])]),
        ("SAO", [("g1l_sao100", "G1l\nfull", C["g1l"]),
                 ("g1m_sao100", "G1m\nfull", C["g1m"]),
                 ("g1m_sao100_eos", "G1m\nEOS", C["eos"]),
                 ("g1m_sao_peft", "G1m\nPEFT", C["peft"])]),
    ]
    xs, labels, colors = [], [], []
    x = 0
    for gi, (gname, items) in enumerate(groups):
        for key, lab, col in items:
            xs.append(x); labels.append(lab); colors.append(col)
            vals = runs[key]["avg4"]; mean = sum(vals)/len(vals)
            ax.bar(x, mean, width=0.72, color=col, alpha=0.35, edgecolor=col, lw=1.1)
            jitter = [-0.18, -0.06, 0.06, 0.18]
            ax.scatter([x + j for j in jitter], vals, s=16, color=col, zorder=3, edgecolor="white", lw=0.4)
            ax.plot([x - 0.28, x + 0.28], [mean, mean], color=col, lw=2.2)
            ax.text(x, mean + 1.2, f"{mean:.1f}", ha="center", fontsize=8.5, color=col, fontweight="bold")
            x += 1
        x += 0.5
    ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylim(0, 44); ax.set_ylabel("4-checkpoint mean avg@4 (%)")
    ax.set_title("Mean (bar) + actual checkpoint points", loc="left", fontweight="bold")
    ax.grid(axis="y", color="#E5E5E5", lw=0.7); ax.set_axisbelow(True)
    ax.text(1.5, 41, "DAPO", ha="center", fontsize=10, fontweight="bold")
    ax.text(6.5, 41, "SAO", ha="center", fontsize=10, fontweight="bold")

    fig.suptitle("RWKV-7 1.5B GSM8K RL: full-parameter vs EOS-fixed vs NoRA-PEFT", fontsize=13, fontweight="bold", y=1.01)
    fig.tight_layout()
    save(fig, out, "fig1-100step-main")


def fig2(d, out):
    e = d["eos"]; refs = d["references"]; runs = d["runs"]
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.8))
    ax = axes[0, 0]
    cats = ["math-SFT", "calc-SFT", "tool-SFT"]
    vals = [e["supervision_rate"]["math_sft"], e["supervision_rate"]["calc_sft"], e["supervision_rate"]["tool_sft"]]
    cols = ["#D55E00", C["g1l"], C["eos"]]
    bars = ax.bar(cats, vals, color=cols, alpha=0.8, width=0.6)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width()/2, v + 2, f"{v:.0f}%", ha="center", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 112); ax.set_ylabel("terminal-EOS supervision rate")
    ax.set_title("A. EOS supervision by SFT dataset", loc="left", fontweight="bold")
    ax.grid(axis="y", color="#E5E5E5"); ax.set_axisbelow(True)

    ax = axes[0, 1]
    names = ["old math-SFT\n(EOS-less)", "EOS-fixed\nmath-SFT"]
    vals = [refs["g1m_sft_old"]["avg4"], refs["g1m_sft_eos"]["avg4"]]
    bars = ax.bar(names, vals, color=[C["gray"], C["eos"]], alpha=0.8, width=0.55)
    for b, v, stop in zip(bars, vals, [e["stop_counts"]["old_sft"], e["stop_counts"]["eos_sft"]]):
        ax.text(b.get_x() + b.get_width()/2, v + 0.6, f"{v:.2f}%", ha="center", fontsize=10, fontweight="bold")
        ax.text(b.get_x() + b.get_width()/2, 2.0, f"stop {stop}", ha="center", fontsize=8, color="white")
    ax.set_ylim(0, 24); ax.set_ylabel("GSM8K avg@4 (%)")
    ax.set_title("B. SFT quality and stop behaviour", loc="left", fontweight="bold")
    ax.text(0.5, 20.5, "+1.38pp (p=0.24, ns)", ha="center", fontsize=9, color=C["gray"])
    ax.grid(axis="y", color="#E5E5E5"); ax.set_axisbelow(True)

    ax = axes[1, 0]
    algos = ["DAPO", "SAO"]
    old = [30.59, 23.09]; new = [20.47, 28.03]
    x = [0, 1]; w = 0.34
    ax.bar([i - w/2 for i in x], old, width=w, color=C["g1m"], alpha=0.75, label="EOS-less (old)")
    ax.bar([i + w/2 for i in x], new, width=w, color=C["eos"], alpha=0.85, label="EOS fixed")
    for i, (a, b) in enumerate(zip(old, new)):
        ax.text(i - w/2, a + 1, f"{a:.1f}", ha="center", fontsize=9, color=C["g1m"])
        ax.text(i + w/2, b + 1, f"{b:.1f}", ha="center", fontsize=9, color=C["eos"])
    ax.set_xticks(x); ax.set_xticklabels(algos); ax.set_ylim(0, 43)
    ax.set_ylabel("4-checkpoint mean avg@4 (%)")
    ax.set_title("C. EOS fix: DAPO −10.1pp, SAO +4.9pp", loc="left", fontweight="bold")
    ax.legend(handles=[Patch(color=C["g1m"], alpha=0.75, label="EOS-less (old)"),
                       Patch(color=C["eos"], alpha=0.85, label="EOS fixed")],
              frameon=False, fontsize=7, loc="upper right")
    ax.grid(axis="y", color="#E5E5E5"); ax.set_axisbelow(True)

    ax = axes[1, 1]
    steps = d["steps"]
    dapo = [runs["g1m_dapo100_eos"]["avg4"][i] - runs["g1m_dapo100"]["avg4"][i] for i in range(4)]
    sao = [runs["g1m_sao100_eos"]["avg4"][i] - runs["g1m_sao100"]["avg4"][i] for i in range(4)]
    ax.axhline(0, color="#999999", lw=1)
    ax.plot(steps, dapo, color=C["g1m"], marker="o", lw=1.8, label="DAPO (EOS − old)")
    ax.plot(steps, sao, color=C["eos"], marker="s", lw=1.8, label="SAO (EOS − old)")
    ax.set_xticks(steps); ax.set_xlabel("training step"); ax.set_ylabel("avg@4 difference (pp)")
    ax.set_ylim(-15, 17)
    ax.set_title("D. Per-checkpoint effect of EOS fix", loc="left", fontweight="bold")
    ax.legend(frameon=False, fontsize=8, loc="upper left"); ax.grid(axis="y", color="#E5E5E5"); ax.set_axisbelow(True)

    fig.suptitle("EOS supervision audit: data bug, tiny SFT effect, algorithm-dependent RL effect",
                 fontsize=12.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    save(fig, out, "fig2-eos-audit")


def fig3(d, out):
    x = d["dapo1000"]; refs = d["references"]
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 7.2), sharex=True)
    for ax, key, ylab, color in [(axes[0], "avg4", "GSM8K avg@4 (%)", C["g1l"]),
                                  (axes[1], "pass4", "GSM8K pass@4 (%)", C["sky"])]:
        ax.plot(x["steps"], x[key], color=color, marker="o", ms=5, lw=2, label=key)
        ax.axhline(refs["g1l_base"]["avg4"] if key == "avg4" else refs["g1l_base"]["pass4"],
                   color=C["gray"], ls=":", lw=1.2, label="base")
        ax.axhline(refs["g1l_sft"]["avg4"] if key == "avg4" else refs["g1l_sft"]["pass4"],
                   color=C["g1m"], ls=":", lw=1.2, label="SFT")
        ax.set_ylabel(ylab); ax.grid(axis="y", color="#E5E5E5"); ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=8, loc="lower right")
    axes[0].set_title("G1l-1.5B DAPO 1000 steps: real gain, noisy small-batch checkpoints", loc="left", fontweight="bold")
    axes[0].annotate(f"final {x['avg4'][-1]:.1f}%", xy=(x["steps"][-1], x["avg4"][-1]),
                     xytext=(-12, 8), textcoords="offset points", fontsize=8.5, color=C["g1l"])
    axes[0].plot([600, 1000], [x['last5_mean'], x['last5_mean']], color=C["gray"], ls="--", lw=1.2)
    axes[0].text(1005, x['last5_mean'], f"last-5 mean {x['last5_mean']:.1f}%", va="center", fontsize=8.5, color=C["gray"])
    axes[1].set_xlabel("training step")
    axes[1].set_xticks(x["steps"])
    fig.tight_layout()
    save(fig, out, "fig3-dapo1000")


def fig4(d, out):
    refs = d["references"]; runs = d["runs"]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.2))
    panels = [
        (axes[0], "G1l-1.5B checkpoint spread", ["g1l_dapo100", "g1l_sao100"],
         [("base 21.0", refs["g1l_base"]["avg4"]), ("SFT 17.5", refs["g1l_sft"]["avg4"])]),
        (axes[1], "G1m-1.5B checkpoint spread", ["g1m_dapo100", "g1m_sao100", "g1m_dapo100_eos", "g1m_sao100_eos",
                                                        "g1m_dapo_peft_lr1e6", "g1m_sao_peft"],
         [("base 19.9", refs["g1m_base"]["avg4"]), ("EOS SFT 17.0", refs["g1m_sft_eos"]["avg4"])]),
    ]
    for ax, title, keys, refs2 in panels:
        for i, key in enumerate(keys):
            run = runs[key]; vals = run["avg4"]; mean = sum(vals)/len(vals)
            if run["base"] == "G1l":
                col = C["g1l"]
            elif run["variant"].startswith("eos"):
                col = C["eos"]
            elif "peft" in run["variant"]:
                col = C["peft"]
            else:
                col = C["g1m"]
            y = i
            ax.plot([min(vals), max(vals)], [y, y], color=col, lw=1.0, alpha=0.55)
            ax.scatter(vals, [y]*len(vals), color=col, s=26, alpha=0.8, edgecolor="white", lw=0.5, zorder=3)
            ax.scatter([mean], [y], marker="D", color=col, s=45, edgecolor="black", lw=0.5, zorder=4)
            ax.text(mean, y + 0.22, f"{mean:.1f}", ha="center", fontsize=7.8, color=col)
        ref_handles = []
        for txt, xval in refs2:
            h = ax.axvline(xval, color=C["gray"], ls=":", lw=0.9, alpha=0.8, label=txt)
            ref_handles.append(h)
        ax.legend(handles=ref_handles, loc="lower left", frameon=False, fontsize=7, handlelength=1.6)
        ax.set_yticks(range(len(keys)))
        ax.set_yticklabels([runs[k]["label"].replace("G1m ","").replace("G1l ","") for k in keys], fontsize=8)
        ax.set_ylim(-0.6, len(keys) - 0.4)
        ax.invert_yaxis()
        ax.set_xlim(10, 46); ax.set_xlabel("GSM8K avg@4 (%)")
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(axis="x", color="#E5E5E5"); ax.set_axisbelow(True)
    fig.suptitle("Single seed, actual checkpoints: spread is large — read means, not one point",
                 fontsize=12.5, fontweight="bold", y=1.02)
    fig.tight_layout()
    save(fig, out, "fig4-checkpoint-spread")

def save(fig, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{name}.{ext}")
    plt.close(fig)
    print("wrote", out / f"{name}.png", out / f"{name}.pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(ROOT / "reports/figures"))
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    style(); d = load(); out = Path(args.out_dir)
    only = set(x.strip() for x in args.only.split(",") if x.strip())
    if not only or "fig1" in only: fig1(d, out)
    if not only or "fig2" in only: fig2(d, out)
    if not only or "fig3" in only: fig3(d, out)
    if not only or "fig4" in only: fig4(d, out)


if __name__ == "__main__":
    main()
