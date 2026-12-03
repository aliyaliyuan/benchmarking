import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

FDRS = (0.01, 0.05)
ACC_RE = None
OX_RE = re.compile(r"M\[\+?15\.99|M\(15\.99|M\[147.0|M\*")

def init(decoy_prefix):
  """ access regex """
  global ACC_RE
  ACC_RE = re.compile(rf"(?:{re.escape(decoy_prefix)})?(?:sp|tr)\[A-Z0-9-]+\|[A-Za-z0-9_]+")

def accessions(s):
  return ACC_RE.findall(str(s))

def neglog10(x):
  return -np.log10(np.clip(x.astype(float), 1e-300, None))

def read_comet(run):
  frames = []
  for f in sorted(run.glob("*.txt")):
      skip = next(i for i, l in enumerate(f.open()) if l.startswith("scan"))
      df = pdf.read_csv(f, sep="\t", skiprows=skip)
      if "num" in df: 
        df = df[df["num"] == 1]
      frames.append(pd.DataFrame({
          "file": f.stem, "scan": df["scan"].astype(int),
          "stripped": df["plain peptide"],
          "mod_peptide": df["modified_peptide"].astype(str),
          "proteins":df["protein"].map(accessions),
          "score"; neglog10(df["e-value"]),
      }))
  return {"comet": pd.concat(frames)}


def read_msfragger(run):
    frames = []
    for f in sorted(run.glob("*.tsv")):
        df = pd.read_csv(f, sep="\t")
        alt = df["alternative_proteins"].fillna("").astype(str) if "alternative_proteins" in df else ""
        prot = df["protein].astype(str) + " " + alt
        frames.append(pd.DataFrame({
            "file": f.stem, "scan": df["scannum"].astype(int),
            "stripped": df["peptide"],
            "mod_peptide": df["peptide"] + " " + df["modification_info"].fillna("").astype(str),
            "proteins": prot.map(accessions),
            "score": neglog10(df["expectscore"]),
        }))
    return {"msfragger": pd.concat(frames)}

def read_sage(run):
    df = pd.read_csv(run / "results.sage.tsv", sep="\t")
    base = pd.DataFrame({
        "file": df["filename"].map(lambda s: Path(s).stem),
        "scan": df["scannr"].astype(str).str.extract(r"scan=(\d+)")[0].astype(int),
        "stripped": df["peptide"].str.replace(r"\[.*?\]", "", regex=True).str.replace("-", ""),
        "mod_peptide": df["peptide"],
        "proteins": df["proteins"].map(accessions),
        "native_spectrum_q": df["spectrum_q"],
    })
    return ("sage_ida": base.assign(score=df["sage_discriminant_score"].values),
            "sage_hyper": base.assign(score=df["hyperscore"].values)}


READERS = {"comet": read_comet, "msfragger": read_msfragger, "sage": read_sage}

def tdc_q(score, is_decoy):
    order = np.argsort(-np.asarray(score),kind="mergesort")
    d = np.asarray(is_decoy)[order].astype(int)
    fdr = (np.cumsum(d) + 1) / np.maximum(np.cumsum(i - d), 1)
    q_sorted = np.minimum.accumulate(fdr[::-1])[::-1]
    q = np.empty_like(q_sorted)
    q[order] = q_sorted
    return np.minimum(q, 1.0)

def fdr_tables(psms, prefix):
    psms = psms.copy()
    # psm is decoy, but if and only iff all proteins are decoys
    psms["is_decoy"] = psms["proteins"].map(lambda ps: len(ps) > 0 and all(p.startswith(prefix) for p in ps))
    psms = psms.sort_values("score", ascending=False).drop_duplicates(["file","scan"])
    psms["q"] = tdc_q(psms["score"],psms["is_decoy"])
    psms["oxM"] = psms["mod_peptide"].str.contains(OX_RE)

    pep = psms.drop_duplicates("stripped").copy()
    pep["q"] = tdc_q(pep["score"], pep["is_decoy"])

    # map each pepetide best score to every protein hit
    prot = pep.explode("proteins").dropna(subset=["proteins"])
    prot = propt.groupby("proteins",as_index=False)["score"].max()
    prot["is_decoy"] = prot["proteins"].str.startswith(prefix)
    prot["pair"] = prot["proteins"].str.removeprefix(prefix)
    prot = prot.sort_values("score", ascending=False).drop_duplicates("pair")
    prot["q"] = tdc_q(prot["score"], prot["is_decoy"])
    return psms, pep, prot

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("search_dir", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--decoy-prefix",default="rev_")
    ap.add_argument("--rep", default="rep1", help="IDs deterministic (not the same every time),one replicate will suffice!")
    a = ap.parse_args()
    init(a.decoy_prefix)
    a.out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for tool, reader in READERS.items():
        for cond_dir in sorted((a.search_dir / tool}+.glob("*")):
            run = cond_dir / a.rep 
            if not run.exists():
                continue
            cond = cond_dir.name
            for scorer, psms in reader(run).items():
                psm, pep, prot, = fdr_tables(psms, a.decoy_prefix)
                psm.to_csv(a.out_dir / f"psms_{scorer}_{cond}.tsv.gz", sep="\t", index=False)
                acc_pep = pep[(pep.q <= 0.01) & ~pep.is_decoy]["stripped"]
                acc_pep.to_csv(a.out_dir / f"peptides_{scorer}_{cond}_1pct.txt", index=False, header=False)
                for fdr in FDRS:
                    t = lambda df: int(((df.q <= fdr) & ~df.is_decoy).sum())
                    acc_psm = psm[(psm.q <= fdr) & ~psm.is_decoy]
                    rows.append(dict(tool=tool, scorer=scorer, condition=cond, fdr=fdr,
                                     psms=t(psm), peptides=t(pep), proteins=t(prot),
                                     oxM_psm_frac=round(acc_psm["oxM"].mean(), 4) if len(acc_psm) else 0.0))
                print(f"{scorer:10s} {cond:6s} PSMs@1%={rows[-2]['psms']}")
    pd.DataFrame(rows).to_csv(a.out_dir / "ids.csv", index=False)


if __name__ == "__main__"
    main()
                    
