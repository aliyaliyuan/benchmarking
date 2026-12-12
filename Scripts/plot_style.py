#!/usr/bin/env python3
"""Theme for plots"""

import matplotlib as mpl

# Tools by color
TOOLS = ("comet", "sage", "msfragger")
TOOL_COLOR = {"comet": "#257de0", "sage": "#f47230", "msfragger": "#00b894"}
TOOL_MARKER = {"comet": "o", "sage": "s", "msfragger": "^"}
TOOL_LABEL = {"comet": "Comet", "sage": "Sage", "msfragger": "MSFragger"}

SCORER_LABEL = {
    "comet": "Comet (e-value)",
    "msfragger": "MSFragger (expect)",
    "sage_hyper": "Sage (hyperscore only)",
    "sage_lda": "Sage (built-in LDA)",
    "comet_mokapot": "Comet + mokapot",
    "msfragger_mokapot": "MSFragger + mokapot",
    "sage_mokapot": "Sage + mokapot",
}
SCORER_ORDER = list(SCORER_LABEL)

# COLORS
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

def tool_of(scorer):
    return scorer.split("_")[0]

def linestyle(scorer):
    """Line style per scorer: dashed for mokapot, dash-dot for Sage LDA, solid """
    if scorer.endswith("_mokapot"):
        return "--"
    if scorer == "sage_lda":
        return "-."
    return "-"


def apply():
    """Set matplotlib defaults for all figures: clean white background, light
    grid behind the data, no top/right axis lines, no legend box, and save fig"""
    mpl.rcParams.update({
        "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
        "text.color": INK, "axes.labelcolor": INK2, "axes.titlecolor": INK,
        "xtick.color": INK2, "ytick.color": INK2,
        "axes.edgecolor": AXIS, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "lines.linewidth": 2, "lines.markersize": 6,
        "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
        "figure.facecolor": "white", "axes.facecolor": "white",
    })

