#!/usr/bin/env python3
"""Uniform target-decoy competition (TDC) FDR for every tool's native output,
so all tools are counted the same way at PSM, peptide and protein level.

Usage: compute_fdr.py results/search results/fdr --decoy-prefix rev_
Output: ids.csv, psms_<scorer>_<cond>.tsv.gz, peptides_<scorer>_<cond>_1pct.txt

"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

# FDR thresholds to report
FDRS = (0.01, 0.05)
# Regex for protein accessions
ACC_RE = None
# Recognises an oxidised methionine in a modified-peptide string in all tools (different names)
OX_RE = re.compile(r"M\[\+?15\.99|M\(15\.99|M\[147\.0|M\*")


def init(decoy_prefix):
    """Build the accession regex"""
    # UniProt FASTA headers look like  sp|P12345|NAME_HUMAN 
    global ACC_RE
    ACC_RE = re.compile(rf"(?:{re.escape(decoy_prefix)})?(?:sp|tr)\|[A-Z0-9-]+\|[A-Za-z0-9_]+")


def accessions(s):
    """Return every protein accession found"""

    return ACC_RE.findall(str(s))


def neglog10(x):
    """-log10 of an E-value, so that a larger number means a better match
    """
    return -np.log10(np.clip(x.astype(float), 1e-300, None))

def read_comet(run):
    """Comet writes one tab-separated <mzML name>.txt per input file."""
    frames = []
    for f in sorted(run.glob("*.txt")):
        # line (which begins with "scan"), find how many lines to skip
        with f.open() as fh:
            skip = next(i for i, l in enumerate(fh) if l.startswith("scan"))
        df = pd.read_csv(f, sep="\t", skiprows=skip)
        # "num" is the rank of the match for that spectrum; keep only the top hit.
        if "num" in df:
            df = df[df["num"] == 1]
        frames.append(pd.DataFrame({
            "file": f.stem, "scan": df["scan"].astype(int),
            "stripped": df["plain_peptide"],
            "mod_peptide": df["modified_peptide"].astype(str),
            "proteins": df["protein"].map(accessions),
            "score": neglog10(df["e-value"]),
        }))
    return {"comet": pd.concat(frames)}


def read_msfragger(run):
    """MSFragger writes one <mzML name>.tsv per input file (output_format tsv_pin)."""
    frames = []
    for f in sorted(run.glob("*.tsv")):
        df = pd.read_csv(f, sep="\t")

        if "proteins" in df:      
            prot = df["proteins"].fillna("").astype(str)
        else:                     
            alt = df["alternative_proteins"].fillna("").astype(str) if "alternative_proteins" in df else ""
            prot = df["protein"].astype(str) + " " + alt
        frames.append(pd.DataFrame({
            "file": f.stem, "scan": df["scannum"].astype(int),
            "stripped": df["peptide"],
            # joining plain seq and mods into modified peptide string.
            "mod_peptide": df["peptide"] + " " + df["modification_info"].fillna("").astype(str),
            "proteins": prot.map(accessions),
            "score": neglog10(df["expectscore"]),
        }))
    return {"msfragger": pd.concat(frames)}


def read_sage(run):
    """Sage writes a single results.sage.tsv covering all input files."""
    df = pd.read_csv(run / "results.sage.tsv", sep="\t")
    base = pd.DataFrame({
        "file": df["filename"].map(lambda s: Path(s).stem),
        # Sage reports the full mzML spectrum ID 
        "scan": df["scannr"].astype(str).str.extract(r"scan=(\d+)")[0].astype(int),
        # Sage's peptide string has mods in brackets like PEPM[+15.9949]K
        "stripped": df["peptide"].str.replace(r"\[.*?\]", "", regex=True).str.replace("-", ""),
        "mod_peptide": df["peptide"],
        "proteins": df["proteins"].map(accessions),
        # Sage's own q-value, kept only for reference (not used for counting)
        "native_spectrum_q": df["spectrum_q"],
    })
    # two scores  built-in LDA discriminant, and raw hyperscore
    return {"sage_lda": base.assign(score=df["sage_discriminant_score"].values),
            "sage_hyper": base.assign(score=df["hyperscore"].values)}


READERS = {"comet": read_comet, "msfragger": read_msfragger, "sage": read_sage}


def tdc_q(score, is_decoy):
    """q-values from target-decoy competition: FDR = (decoys + 1) / targets."""
    # 1. Sort from best to worst score. mergesort is a stable sort
    order = np.argsort(-np.asarray(score), kind="mergesort")
    d = np.asarray(is_decoy)[order].astype(int)
    #  Walking down the sorted list, the FDR if we cut just below each item is
    #    (decoys so far + 1) / (targets so far)
    fdr = (np.cumsum(d) + 1) / np.maximum(np.cumsum(1 - d), 1)
    # PSM's q-value is the LOWEST FDR of any cut-off that still includes it
    q_sorted = np.minimum.accumulate(fdr[::-1])[::-1]
    # sort q values, max = 1
    q = np.empty_like(q_sorted)
    q[order] = q_sorted
    return np.minimum(q, 1.0)


def fdr_tables(psms, prefix):
    """Compute q-values at PSM, peptide and protein level for one scorer/condition"""
    psms = psms.copy()
    # a PSM is a decoy if and only if all of its proteins are decoys
    psms["is_decoy"] = psms["proteins"].map(lambda ps: len(ps) > 0 and all(p.startswith(prefix) for p in ps))
    # keep only the single best match per spectrum.
    psms = psms.sort_values("score", ascending=False).drop_duplicates(["file", "scan"])
    psms["q"] = tdc_q(psms["score"], psms["is_decoy"])
    # Flag PSMs that carry an oxidised Met (used to report the oxM fraction).
    psms["oxM"] = psms["mod_peptide"].str.contains(OX_RE)

    # keeps best PSM for each plain sequence. q-values are recomputed on this list.
    pep = psms.drop_duplicates("stripped").copy()
    pep["q"] = tdc_q(pep["score"], pep["is_decoy"])

    # map each peptide's best score to every protein it hits
    # explode: a peptide shared by 3 proteins becomes 3 rows, one per protein.
    prot = pep.explode("proteins").dropna(subset=["proteins"])
    # Each protein's score = the highest score
    prot = prot.groupby("proteins", as_index=False)["score"].max()
    prot["is_decoy"] = prot["proteins"].str.startswith(prefix)
    # "pair" = the accession without rev_, so a target and its own decoy share it
    prot["pair"] = prot["proteins"].str.removeprefix(prefix)
    prot = prot.sort_values("score", ascending=False).drop_duplicates("pair")
    prot["q"] = tdc_q(prot["score"], prot["is_decoy"])
    return psms, pep, prot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("search_dir", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--decoy-prefix", default="rev_")
    ap.add_argument("--rep", default="rep1",
                    help="IDs are deterministic (same every replicate), so one replicate suffices")
    a = ap.parse_args()
    init(a.decoy_prefix)
    a.out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    # Loop over tools and over the condition folders 
    for tool, reader in READERS.items():
        for cond_dir in sorted((a.search_dir / tool).glob("*")):
            run = cond_dir / a.rep
            # Only analyse runs that finished 
            if not (run / ".done").exists():
                continue
            cond = cond_dir.name
            # Sage yields two scorers (sage_lda, sage_hyper), MSF and Comet only have 1
            for scorer, psms in reader(run).items():
                psm, pep, prot = fdr_tables(psms, a.decoy_prefix)
                psm.to_csv(a.out_dir / f"psms_{scorer}_{cond}.tsv.gz", sep="\t", index=False)
                # Accepted target peptides at 1% FDR 
                acc_pep = pep[(pep.q <= 0.01) & ~pep.is_decoy]["stripped"]
                acc_pep.to_csv(a.out_dir / f"peptides_{scorer}_{cond}_1pct.txt", index=False, header=False)
                for fdr in FDRS:
                    # number of TARGET rows with q <= fdr 
                    t = lambda df: int(((df.q <= fdr) & ~df.is_decoy).sum())
                    acc_psm = psm[(psm.q <= fdr) & ~psm.is_decoy]
                    rows.append(dict(tool=tool, scorer=scorer, condition=cond, fdr=fdr,
                                     psms=t(psm), peptides=t(pep), proteins=t(prot),
                                     oxM_psm_frac=round(acc_psm["oxM"].mean(), 4) if len(acc_psm) else 0.0))
                # Progress line: the 1% FDR PSM count just added
                print(f"{scorer:10s} {cond:6s} PSMs@1%={rows[-len(FDRS)]['psms']}")
    pd.DataFrame(rows).to_csv(a.out_dir / "ids.csv", index=False)


if __name__ == "__main__":
    main()
