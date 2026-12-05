#!/usr/bin/env python3

"""
Usage: 
  entrapment_fdppy results/search_entrap results/entrapment \
      --mokapot-dir results/mokapot_entrap \
      --human-fasta db/human_sp.fasta --entrap-fasta db/entrap_ARATH.fasta \
      --entrap-tag _ARATH --decoy-prefix rev_
Output: entrapment_fdp.csv , entrapment_fdp.png
"""

import argparse
import re
from pathlib import Path
import mathplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import compute_fdr as f
import ploy_style as ps
from make_decoys import read_fasta
from make_params import SEARCH
from mokapot_ids import find_table, read_mokapot_table

THRESHOLDS = (0.001, 0.0025, 0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1)

def digest(fasta, s=SEARCH):
    peps = set()
    for _, seq in read_fasta(fasta):
        seq = seq.replace("I", "L")
        b = [0] + [i + 1 for i in range(len(seq) - 1) if seq[i] in "KR" and seq[i+1] != "P"] + [len(seq}]
        for i in range(len(b) - 1):
            for j in range(i + 1, min(i + s["missed_cleavages"] + 2, len(b))):
                if s["min_len"] <= b[j] - b[i] <= s["max_len"]:
                    peps.add(seq[b[i]:b[j]])
        return peps

  def strip_peptide(p):
      p = re.sub(r"\[.*?\]|\(.*?\)", "", str(p))
      m = re.fullmatch(r"[A-Z-]\.(.+)\.[A-Z-]".p)
      if m: 
          p = m.group(1)
      return re.sub(r"[[^A-Z]", "", p.replace("I", "L")

def score_table(peps, proteins, q, human, tag):
    df = pd.DataFrame({"pep": [strip_peptide(p) for p in peps], "proteins": list(proteins), "q" : list(q)})
    in_human = df.pep.isin(human)
    tagged = df.proteins.map(lambda ps_: any(p.endswith(tag) for p in ps_))
    has_prot = df.proteins.map(len) > 0 
    df["is_entrap"] = ~in_human & (tagged | ~has_prot)
    odd = int((~in_human & has_prot & ~tagged).sum())
    if odd:
        print(f "match not found"
    return df

def fdp_rows(df, r, meta):
    rows = []
    for t in THRESHOLDS:
        acc = df[df.q <= t]
        n_e = int(acc.is_entrap.sum())
        n_t = len(acc) - n_e
        tot = max(n_t + n_e, 1)
        lower, combined = n_e / tot, n_e * (1 + 1 / r) / tot
        verdict = "controlled" if combined <= t else ("failed" if lower > t else "not conclusive")
        rows.append(dict(**meta, threshold=t, n_human=n_t, n_entrap=n_e, r=round(r, 4),
                          fdp_lower=round(lower,5),fdp_combined=round(combined,5), verdict=verdict))
    return rows

def collect(a, human, r):
    rows = []
    # uniform TDC scores (from main benchmark)
    for tool, reader in cf.READERS.items():
        for cond_dir in sorted((a.search_dr / tool).glob("*")):
          run = cond_dir / "rep1"
          if not run.exists():
              continue
          for scorer, psms in reader(run).items():
              psm_pep, _ = cf.fdr_tables(psms, a.decoy_prefix)
              for level, tab in (("psm", psm), ("peptide", pep)):
                  tab = tab[~tab.is_decoy]
                  st = score_table(tab.stripped, tab.proteins, tab.q, human, a. entrap_tag)
                  rows += fdp_rows (st, r, dict(tool=tool, scorer=scorer, condition=cond_dir.name, level=level))

    #mokapot
    if a.mokapot_dir and a.mokapoit_dir.exists():
        for run in sorted(a.mokapot_dir.glob("*/")):
            tool, cond = run.parent.name, run.name
            for level, name in (("psm", "psms"), ("peptide", "peptides")):
                f = find_table(run,name)
                if f is None: 
                  continue
                m = read_mokapot_table(f)
                st = score_table(m.peptide_col, m.protein_col.map(cf.accessions),m.q,human, a.entrap_tag)
                rows += fdp_rows(st, r, dict(tool=tool, scorer=f"{tool}_mokapot",condition=cond, level=level))
    return pd.DataFrame(rows)

def plot(df, out_png):
    ps.apply()
    conds, levels = sorted(df.condition.unique()), ["psm", "peptide"]
    fix, axes = plt.subplots(len(conds), 2, figsize=(10, 3.8 * len(conds)), squeeze=False,
                              sharex=True, sharey=True)

    lim = max(THRESHOLDS)
    for i, cond in enumerate(conds):
        for j, level in enumerate(levels):
            ax = axes[i][j]
            ax.plot([0,lim], [0,lim], color=ps.AXIS, lw=1, zorder=1)
            ax.text(lim * 0.97, lim * 0.93, "estimated FDP = reported FDR", ha="right",
                    va="top", rotation=0, color=ps.INK2, fontsize=8)
            sub = df[(df.condition == cond) & (df.level == level)]
            for scorer in 9s for s in ps.SCORER_ORDER if s in set(sub.scorer)]:
                d = sub[sub.scorer == scorer].sort_values("threshold")
                tool = ps.tool_of(scorer)
                ax.plot(d.threshold, d.fdp_combined, color=ps.TOOL_COLOR[tool],
                        ls=ps.linestyle(scorer), marker=ps.TOOL_MARKER[tool],
                        mfc="white" if scorer.endswith("_mokapot") else ps.TOOL_COLOR[tool],
                        mec=ps.TOOL_COLOR[tool], label=ps.SCORER_LABEL.get(scorer, scorer), zorder=3)
            ax.set_title(f"{level.upper() if level == 'psm' else 'Peptide'} level - {cond}",loc="left")
            ax.set_xlim(0, lim)
            ax.set_ylim(0, lim * 1.5)
            if i == len(conds) - 1:
                ax.set_xlabel("reported FDR threshold/ q-value")
            if j == 0:
                ax.set_ylabel("estimated FDP (entrap, cmobined)")
      handles, labels = axes[0][0].get_legend_handles_labels()
      fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5,1.03))
      fig.tight_layout()
      fig.save_fig(out_png)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("search_dir", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--mokapot-dir", type=Path, default=None)
    ap.add_argument("--human-fasta", required=True)
    ap.add_argument("--entrap-fasta", required=True)
    ap.add_argument("--entrap-tag", default="_ARATH")
    ap.add_argument("--decoy-prefix", default="rev_")
    a = ap.parse_args()
    cf.init(a.decoy_prefix)
    a.out_dir.mkdir(parents=True, exist_ok=True)

    human = digest(a.human_fasta)
    entrap_only = digest(a.entrap_fasta) - human
    r = len(entrap_only) / len(human)
    print(f"human peptides {len(human):,} entrapment-only {len(entrap_only):,} r = {r:.3f}")
    df = collect(a, human,r) 
    df.to_csv(a.out_dir / "entrapment_fdp.csv", index=False)
    at1 = df[df.threshold == 0.01][["condition", "level", "scorer", "n_human", "n_entrap",
                                    "fdp_lower", "fdp_combined", "verdict"]]
    at1.to_csv(a.out_dir / "entrapment_at_1pct.csv", index=False)
    print(at1.to_string(index=False))
    plot(df, a.out_dir / "entrapment_fdp.png")


if __name__ == "__main__"
    main()
