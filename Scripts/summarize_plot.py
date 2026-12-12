#!/usr/bin/env python3
"""Merge IDs + timing into summary.csv and draws figures"""
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import plot_style as ps

# The maiin scorer for each tool
# (For Sage this is its built-in LDA, not the raw hyperscore)
MAIN = {"comet": "comet", "msfragger": "msfragger", "sage": "sage_lda"}
# Conditions for default/nomod and oxidation
COND_LABEL = {"nomod": "no variable mod", "oxM": "+ Met oxidation"}


def grouped_bars(ax, df, value, conds):
    """one group of bars per condition, one bar per tool"""
    tools = [t for t in ps.TOOLS if t in set(df.tool)]
    w = 0.8 / max(len(tools), 1)
    x = np.arange(len(conds))
    for k, tool in enumerate(tools):
        vals = [df[(df.tool == tool) & (df.condition == c)][value].sum() for c in conds]
        ax.bar(x + (k - (len(tools) - 1) / 2) * w, vals, w, color=ps.TOOL_COLOR[tool],
               edgecolor="white", linewidth=2, label=ps.TOOL_LABEL[tool])
    ax.set_xticks(x, [COND_LABEL.get(c, c) for c in conds])
    ax.grid(axis="x", visible=False)


def main():
    ps.apply()
    res = Path(sys.argv[1])
    figs = res / "figures"
    figs.mkdir(exist_ok=True)
    ids = pd.read_csv(res / "fdr" / "ids.csv")
    # Add the mokapot rows
    mk = res / "fdr" / "ids_mokapot.csv"
    if mk.exists() and mk.stat().st_size > 1:
        ids = pd.concat([ids, pd.read_csv(mk)], ignore_index=True)
    tm = pd.read_csv(res / "timing.csv")

    # median of 3 runs
    t = (tm.groupby(["tool", "condition"])
           .agg(wall_s=("wall_s", "median"), wall_min=("wall_s", "min"), wall_max=("wall_s", "max"),
                cpu_s=("cpu_s", "median"), max_rss_gb=("max_rss_gb", "median"))
           .reset_index())

    # timings
    summary = ids.merge(t, on=["tool", "condition"], how="left")
    # mokapot results
    extra = summary["mokapot_cpu_s"].fillna(0) if "mokapot_cpu_s" in summary else 0
    summary["total_cpu_s"] = summary["cpu_s"] + extra
    # Efficiency: identifications per CPU-second
    summary["proteins_per_cpu_s"] = summary["proteins"] / summary["total_cpu_s"]
    summary["psms_per_cpu_s"] = summary["psms"] / summary["total_cpu_s"]
    # How much allowing oxidation changed the PSM count, for the same scorer and
    # FDR level: 100 * (PSMs in this condition / PSMs in nomod - 1)
    nomod = summary[summary.condition == "nomod"].set_index(["scorer", "fdr"])["psms"]
    summary["psm_change_vs_nomod_pct"] = summary.apply(
        lambda r: 100 * (r.psms / nomod.get((r.scorer, r.fdr), np.nan) - 1), axis=1)
    summary.round(4).to_csv(res / "summary.csv", index=False)
    print(summary.round(2).to_string(index=False))

    conds = [c for c in ("nomod", "oxM") if c in set(summary.condition)]
    # Rows at 1% FDR
    at1 = summary[summary.fdr == 0.01]
    main1 = at1[at1.scorer.isin(MAIN.values())]

    # 1. IDs at 1% FDR per tool and condition
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    for ax, level in zip(axes, ["psms", "peptides", "proteins"]):
        grouped_bars(ax, main1, level, conds)
        ax.set_title(f"{ {'psms': 'PSMs'}.get(level, level.capitalize())} at 1% FDR", loc="left")
    axes[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3)
    fig.tight_layout(); fig.savefig(figs / "ids_1pct.png"); plt.close(fig)

    # 2. PSMs by scoring method (tool vs mokapot rescore)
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
        ax.set_title(f"PSMs at 1% FDR - {COND_LABEL.get(cond, cond)}", loc="left")
        ax.grid(axis="y", visible=False)
        ax.invert_yaxis()
    fig.tight_layout(); fig.savefig(figs / "ids_by_scoring.png"); plt.close(fig)

    # 3. Peptide overlap between tools upset plot
    for cond in conds:
        sets = {}
        for tool, scorer in MAIN.items():
            f = res / "fdr" / f"peptides_{scorer}_{cond}_1pct.txt"
            if f.exists():
                sets[ps.TOOL_LABEL[tool]] = set(f.read_text().split())
        if len(sets) >= 2 and any(sets.values()):
            fig = upset(sets, f"Peptides at 1% FDR - {COND_LABEL.get(cond, cond)}")
            fig.savefig(figs / f"upset_peptides_{cond}.png"); plt.close(fig)


def upset(sets, title):
    """UpSet plot for peptide identifications by tool"""

    names = list(sets)
    counts = Counter(tuple(n for n in names if p in sets[n]) for p in set().union(*sets.values()))
    combos = sorted(counts, key=lambda c: -counts[c])
    fig, (top, bot) = plt.subplots(2, 1, figsize=(1.0 + 0.7 * len(combos), 4.8), sharex=True,
                                   gridspec_kw=dict(height_ratios=[3, 0.4 * len(names) + 0.4], hspace=0.05))
    x = np.arange(len(combos))
    bars = top.bar(x, [counts[c] for c in combos], 0.6, color=ps.INK2)
    top.bar_label(bars, fontsize=8, color=ps.INK)
    top.set_ylabel("peptides"); top.set_title(title, loc="left"); top.grid(axis="x", visible=False)
    for y, n in enumerate(names):
        on = [n in c for c in combos]
        bot.scatter(x, [y] * len(x), s=60, c=[ps.INK if o else ps.GRID for o in on], zorder=3)
    for i, c in enumerate(combos):
        ys = [names.index(n) for n in c]
        bot.plot([i, i], [min(ys), max(ys)], color=ps.INK, lw=2, zorder=2)
    bot.set_yticks(range(len(names)), names); bot.set_ylim(len(names) - 0.5, -0.5)
    bot.set_xticks([]); bot.grid(False)
    for side in ("left", "bottom"):
        bot.spines[side].set_visible(False)
    return fig


if __name__ == "__main__":
    main()
