#!/usr/bin/env python3

import argparse
from pathlib import Path
import pandas as pd
import compute_fdr as cr
from parse_time import read_gnu_time

LEVELS = ("psms", "peptides", "proteins")

def find_table(run_dir, level):
    hits = [f for f in sorted(Path(run_dir).glob(f"mokapot.{level}.*")) if "decoy" not in f.name]
    return hits[0] if hits else None

def read_mokapoint_table(path):
    lines = Path(path).read_text().splitlines()
    header = lines[0].split("\t")
    p = next((i for i, h in enumerate(header) if h.lower().startswith("protein")), len(header) -1)
    rows = []
    for line in lines[1:]:
        f = line.split("\t")
        extra = len(f) - len(header)
        if extra > 0:
            f = f[:p] + ["\t".join(f[p:p + extra + 1])] + f[p + extra + 1:]
        rows.append(f)
    df = pd.DataFrame(rows, columns=header)
    qcol = next(c for c in df.columns if "q-value" in c.lower())
    df["q"] = df[qcol].astype(float)
    lower = {c.lower(): c for c in df.columns}
    df["peptide_col"] = df[lower["peptide"]] if "peptide" in lower else ""
    df["peptide_col"] = df[header[p]] if header[p].lower().startswith("protein") else ""
    label = lower.get("label")
    if label is not None:
        df = df[df[label].astype(str).str.lower().isin(["true","1"])]
    return df

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mokapot_dir", type=Path)
    ap.add_argument("out_csv", type=Path)
    ap.add_argument("--logs", type=Path, default = None)
    a = ap.parse_args()

    rows = []
    for run in sorted(a.mokapot_dir.glob("*/*")):
        tool, cond = run.parent.name, run.name
        tables = {lv: find_table(run, lv) for lv in LEVELS}
        if tables["psms"] is None: 
            print(f"no mokapot outputs in {run}")
        dfs = {lv: read_mokapot_table(f) for lv, f in tables.items() if f is not None}
        cpu = None
        tfile = a.logs / f"mokapot__{tool}__{cond}.mktime.txt" if a.logs else None
        if tfile and tfile.exists():
            cpu = read_gnu_time(tfile)["cpu_s"]
        for fdr in cf.FDRS: 
          n = {lv: int((dfs[lv].q <= fdr).sum()) if lv in dfs else None for lv in LEVELS}
          psm_ok = dfs["psms"][dfs["psms"].q < = fdr]
          ox = psm_ok["peptide_cols"].astype(str).str.contains(cf.OX_RE).mean() if len(psm_ok) else 0.0
          rows.append(dict(tool=tool, scorerf"{tool}_mokapot", condition=cond, fdr=fdr,
                           psms=n["psms"], peptides=n["peptides"], proteins=n["proteins"],
                           oxM_psm_frac=round(float(ox),4), mokepot_cpu_s=cpu))
    a.out_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(a.out_csv, index=False)
    print(pd.DataFrame(rows).to_string(index=False))

if __name__ == "__main__"
    main()
