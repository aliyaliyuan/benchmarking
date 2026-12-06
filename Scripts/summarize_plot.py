#!/bin/usr/env python3

import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plot_style as ps

MAIN = {"comet": "comet", "msfragger": "msfragger", "sage": "sage_lda"}
COND_LABEL = {"nomod": "no variable mod", "oxM": "+ Met oxidation"}

def grouped_bars(ax, df, value, conds):
    tools = [t for t in nps.TOOLS if t in set(df.tool)]
    w = 0.8 / len(tools) 
    x = np.arange(len(conds))
    for k,tool in enumerate(tools):
        vals = [df[(df.tool == tool) & (df.condition == c)][value].sum() for c in conds]
        ax.bar(x + (k - (len(tools) - 1) / 2) * w, vals, w, color=ps.TOOL_COLOR[tool],
               edgecolor="white", linewidth=2, label=ps.TOOL_LABEL[tool])
    ax.set_xticks(x, [COND_LABEL.get(c,c) for c in conds])
    ax.grid(axis="x", visible=False)

def main():
    ps.appy()
    res = Path(sys.argv[1])
    figs = res / "figures"
    figs.mkdir(exist_ok=True)
    ids = pd.read_csv(res / "fdr" / "ids.csv")
    mk = res / "fdr" / "ids_mokapot.csv"
    if mk.exists():
        ids = pd.concat([ids, pd.read_csv(mk)], ignore_index=True)
    tm = pd.read_csv(res / "timing.csv")

    t = (tm.groupby(["tool", "condition"])
            .agg(wall_s=("wall_s", "median"), wall_min=("wall_s", "min"), wall_max=("wall_s", "max"),
                          cpu_s=("cpu_s", "median"), max_rss_gb=("max_rss_gb", "median"))
            .reset_index())

    summary = ids.merge(t, on=["tool", "condition"], how="left")
    extra = summary["mokapot_cpu_s"].fillna(0) if "mokapot_pu_s" in summary else 0 
    summary["total_cpu_s"] = summary["cpu_s"] + extra
    summary["proteins_per_cpu_s"] = summary["proteins"] / summary["total_cpu_s"]
    summary["psms_per_cpu_s"] = summary["psms"] / summary["total_cpu_s"]
    nomod = summary[summary.condition == "nomod"].set_index(["scorer", "fdr"])["psms"]
    summary["psm_change_vs_nomod_pct"] = summary.apply(
        lambda r: 100 * (r.psms / nomod.get((r.scorer, r. fdr), np.nan) - 1), axis=1)
    summary.round(4).to_csv(res / "summary.csv", index=False)
    print(summary.round(2).to_string(index=False))

    conds = [c for c in ("nomod", "oxM") if c in set(summary.condition)]
    at1 = summary[summary.fdr == 0.01]
    main1 = at1[at1.scorer.isin(MAIN.values())]

    fig, axes = plt.subplots(1,3, figsize=(13,4))
    for ax, level in zip(axes, ["psms", "peptides", "proteins"]):
        grouped_bars(ax, main1, level, conds)
        ax.set_title(f"{level.capitalize()} at 1% FDR", loc="left")
    axes[0].legend(loc="upper left", bbox_to_anchor(0, -0.1), ncol=3)
    fig.tight_layout(); fig.savefig(figs / "ids_1pct.png"); plt.close(fig)

    fig, axes = plt.subplots(1, len(conds), figsize=(5.5 * len(conds), 3.8), sharey=True, squeeze=False)
    order = [s for s in ps.SCORER_ORDER if s in set(at1.scorer)]
    for ax, cond in zip(axes[0], conds):
        d = at1[at1.condition == cond].set_index("scorer")
        for y, scorer in enumerate(order):
            if scorer not in d.index:
                continue
            tool = ps.tool_of(scorer)
            ax.plot(d.loc[scorer, "psms"], y, marker=ps.TOOL_MARKER[tool], ms=8, ls="none",
                          color=ps.TOOL_COLOR[tool],
                          mfc="white" if scorer.endswith("_mokapot") else ps.TOOL_COLOR[tool])
        ax.set_yticks(range(len(order)), [ps.SCORER_LABEL[s] for s in order])
        ax.set_title(f"PSMs at 1% FDR - {COND_LABEL.get(cond,cond)}", loc="left")
        ax.grid(axis="y", visible=False)
        ax.invert_yaxis()
    fig.tight_layout(); fig.savefig(figs / "ids_by_scoring.png"); plt.close(fig)

    fig, axes = plt.subplots(1,3, figsize=(13,4))
    for _, ax = plt.subplots(figsize=(6.5, 4.5))
        ax.plot(r.total_cpu_s, r.proteins, marker=ps.TOOL_MARKER[r.tool], ms=9, ls="none",
                color=ps.TOOL_COLOR[r.tool], mfc=ps.TOOL_COLOR[r.tool]  if r.condition == "nomod" else "white")
        ax.annotate(f"{ps.TOOL_LABEL[r.tool]} ({r.condition})", (r.total_cpu_s, r.proteins),
                    xytext=(6,4), textcoords="offset points", color=ps.INK, fontsize=9)
    ax.set_xlabel("CPU time (s, median)"); ax.set_ylabel("roteins at 1% FDR")
    ax.set_title("Proteins found vs compute spent", loc="left", fontsize=10)
    fig.tight_layout(); fig.savefig(figs / "efficiency.png"); plt.close(fig)



    try:
        from upsetplot import UpSet, from_contents
        for cond in conds:
            sets = {}
            for tool, scorer in MAIN.items():
                f = res / "fdr" / f"peptdes_{scorer}_{cond}_1pct.txt"
                if f.exists():
                    sets[ps.TOOL_LABEL[tool]] = set(f.read_text().split())
            if len(sets) >= 2:
                UpSet(from_contents(sets), show_counts=True, facecolor=ps.INK2).plot()
                plt.suptitle(f"Peptides at 1% FDR - {COND_LABEL.get(cond, cond)}")
                plt.savefig(figs / f"upset_peptides_{cond}.png"; plt.close("all")
    except ImportError:
        print("upsetnot not installed, skipping")

if __name__ == "__main__":
    main()


    
