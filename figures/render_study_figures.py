"""Render vector figures from pinned, completed receipts; no invented data."""
from pathlib import Path
import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

P = Path(__file__).resolve().parent
DATA = P.parent / "results"
OUTPUT = P
INK = "#172c40"
MUTED = "#4d6070"
TEAL = "#167a78"
ORANGE = "#bc5c2d"
GREY = "#a9bbc7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "pdf.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.labelcolor": INK,
                     "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED})
LABELS = ("Freehand", "ReAct-FC", "One-shot Qwen", "Silhouette", "Fixed cut")
ARMS = ("freehand", "react", "direct", "silhouette", "fixed_cut")


def write(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(OUTPUT / f"{name}.{ext}", bbox_inches="tight", pad_inches=.07, dpi=180)
    plt.close(fig)


def labels_and_results():
    result = json.loads((DATA / "comparative-summary.json").read_text())
    rows = result["packets"]
    assert len(rows) == 19 and all(len(row["arms"]) == 5 for row in rows)
    inputs = json.loads((DATA / "comparative-packet-inputs.json").read_text())
    assert {r["task"] for r in inputs} == {r["task"] for r in rows}
    n = sum(row["record_count"] for row in inputs)
    means = [result["summary"]["All"]["arm_totals"][arm]["score"]*100 for arm in ARMS]
    placed = [n - sum(row["arms"][arm]["unplaced"] for row in rows) for arm in ARMS]
    fig, axs = plt.subplots(1,2, figsize=(7.05,2.45), gridspec_kw={"wspace":.20})
    colors = [ORANGE, "#59788d", "#59788d", TEAL, "#8fa7b6"]
    y = list(range(len(LABELS)))
    for ax, values, title, fmt in zip(
            axs, (means, [100*v/n for v in placed]),
            ("A   Mean Structure Score", "B   Original files placed"),
            ([f"{v:.1f}" for v in means], [f"{v}/{n}" for v in placed]), strict=True):
        ax.barh(y, values, color=colors, height=.58, zorder=3)
        ax.set_xlim(0, 119)
        ax.set_xticks([0,25,50,75,100])
        ax.grid(axis="x", color="#dfe6eb", linewidth=.6)
        ax.set_yticks(y, LABELS if ax is axs[0] else [""]*len(y))
        ax.invert_yaxis()
        ax.tick_params(axis="y", length=0)
        ax.set_title(title, loc="left", fontweight="bold", pad=9)
        for i,(x,s) in enumerate(zip(values,fmt,strict=True)):
            ax.text(x+2, i, s, va="center", fontsize=8)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_color(GREY)
    axs[0].set_xlabel("Score out of 100")
    axs[1].set_xlabel("Coverage (%)")
    write(fig, "comparative-overview")


def experimental_flow():
    f, ax = plt.subplots(figsize=(7.0, 2.58))
    ax.set(xlim=(0,100), ylim=(0,52)); ax.axis("off")
    def box(x,y,w,h,title,lines,color):
        p=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.55,rounding_size=1.4",
                          facecolor="#f2f6f8",edgecolor=color,linewidth=.9)
        ax.add_patch(p)
        ax.text(x+2,y+h-4,title,fontweight="bold",fontsize=8,va="top")
        ax.text(x+2,y+h-8.7,lines,va="top",fontsize=7.1,linespacing=1.28)
    def arrow(x,y,a,b):
        ax.annotate("",xy=(a,b),xytext=(x,y),
                    arrowprops={"arrowstyle":"->","color":MUTED,"lw":.9})
    counts = json.loads((DATA / "comparative-packet-inputs.json").read_text())
    n = sum(row["record_count"] for row in counts)
    box(1,19,23,20,"Input packets",f"{len(counts)} source-disjoint\n{n} original files\nDesign and Recap",GREY)
    box(32,29,34,20,"Frozen Qwen checkpoint","Restricted Freehand\nReAct-FC\nOne-shot assignments",ORANGE)
    box(32,8,34,14,"No language model","Silhouette and fixed cut",TEAL)
    box(74,19,25,20,"Artifact checks","Byte integrity\nHow many files moved\nHierarchy agreement",GREY)
    for x,y,a,b in [(25,30,31,39),(25,28,31,15),(67,39,73,30),(67,15,73,28)]:
        arrow(x,y,a,b)
    ax.text(1,2,"Reference hierarchies are available only to the grader. Same ceilings do not imply equal work.",
            fontsize=7.1,color=MUTED)
    write(f, "experimental-design")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=DATA)
    parser.add_argument("--out-dir", type=Path, default=P)
    args = parser.parse_args()
    DATA, OUTPUT = args.results_dir, args.out_dir
    OUTPUT.mkdir(parents=True, exist_ok=True)
    experimental_flow()
    labels_and_results()
