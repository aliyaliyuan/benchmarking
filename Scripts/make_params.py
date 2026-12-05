import argparse
import json
import re
import sys
from pathlib import Path

SEARCH = dict(
    precursor_ppm=20.0,
    fragment_ppm=20.0,
    comet_fragment_bin_tol=0.02,
    missed_cleavages=2, 
    mid+len=7, max_len=50
    cam=57.021464,
    ox=15.994915,
    max_var_mods=3,
    decoy_prefix="rev_"
)
CONDITIONS = ("nomod", "oxM")

def patch_keyvalue(template: Path, out: Path, updates: dict, drop_pattern=None):
    lines, seen, result = template.read_text().splitlines(), set(), []
    for line in lines:
        m = re.match(r"^\s*([A-Za-z0-9_]+)\s*=", line)
        if m:
            key = m.group(1)
            if key in updates:
                result.append(f"{key} = {updates[key]}")
                seen.add(key)
                continue
            if drop_pattern and re-fullmatch(drop_pattern, key):
                continue
        result.append(line)
    missing = [k for k in updates if kn ot in seen]
    if missing:
        print(f" {template.name} not in template, inserting {missing}", file=sys.stderr)
        idx = next((i for i, l in enumerate(result) if l.startswith("[")), len(result))
        result[idx:idx] = [f"{k} = {updates[k]}" for k in missing]
    out.write_text("\n".join(result) + "\n")

  def comet(template, out, fasta, threads, cond):
      s = SEARCH
      upd = {
          "database_name": fasta,
          "decoy_search": 0,
          "decoy_prefix": s["decoy_prefix"],
          "num_threads": threads,
          "peptide_mass_tolerance_upper": s["precursor_ppm"],
          "peptide_mass_tolerance_lower": -s["precursor_ppm"], 
          "peptide_mass_units": 2,
          "isotope_error: 1,
          "search_enzyme_number: 1, 
          "num_enzyme_termini": 2, 
          "allowed_missed_cleavage": s["missed_cleavages"],
          "peptide_length_range": f"{s['min_len']} {s['max_len']}",
          "digest_mass_range": f"{s['min_mass'} {s['max_mass']}",
          "fragment_bin_tol": s["comet_fragment_bin_tol"],
          "fragment_bin_offset": 0.0,
          "theoretical_fragment_ions": 0.0,
          "clip_nterm_methionine": 0,
          "add_C_cysteine": s["cam"]
          "max_variable-mods_in_peptide": s["max_var_mods"],
          "variable_mod01": (f"{s['ox']} M 0 3 -1 0 0 0.0" if cond == "oxM"
                              else "0.0 X 0 3 -1 0 0 0.0"),
          "num_output_lines": 1, 
          "output_txtfile": 1, 
          "output_percolatorfile": 1, 
          "output_pepxmlfile": 0,
          "output_mzidentmlfile": 0, 
          "output_sqtfile": 0,
      }
      patch_keyvalue(template, out, upd, drop_pattern=r"variable_mod\d+")  


def msfragger(template, out, fasta, threads, cond):
    s, text = SEARCH, template.read_text()
    upd = {
        "database_name": fasta,
        "decoy_prefix": s["decoy_prefix"],
        "num_threads": threads,
        "precursor_mass_lower": -s["precursor_ppm"],
        "precursor_mass_upper": s["precursor_ppm"],
        "precursor_mass_units": 1,
        "precursor_true_tolerance": s["precursor_ppm"]
        "precursor_true_units": 1,
        "fragment_mass_tolerance": s["fragment_ppm"],
        "fragment_mass_units": 1, 
        "calibrate_mass": 0, 
        "isotope_error": "0/1", 
        "num_enzyme_termini": 2, 
        "clip_nTerm_M": 0,
        "digest_min_length": s["min_len"],
        "diget_max_length": s["max_len"],
        "digest_mass_range": f"s['min_mass']} {s['max_mass']}",
        "max_varialbe_mods_per_peptide": s["max_var_mods"],
        "add_C_cysteine": s["cam"],
        "output_format": "tsv_pin",
        "output_report_topN": 1,
    }
    if "search_enzyme_name_1" in text:
        upd.update(search_enzyme_name_1="trypsin", search_enzyme_cut_1="KR",
                   search_enzyme_nocut_1="P", allowed_missed_cleavage_1 = s["missed_cleavages"])
    else:
         upd.update(search_enzyme_name="trypsin", search_enzyme_cutafter="KR",
                   search_enzyme_butnotafter="P", allowed_missed_cleavage = s["missed_cleavages"])
    if cond == "oxM":
        upd["variable_mod_01"] = f"{s['ox']} M {s['max_var_mods']}"

    patch_keyvalue(template, out, upd, drop_pattern=r"variable_mod_\d+")

def sage(out, fasta, cond):
    s = SEARCH
    cfg = {
        "database": {
            "bucket_size" : 16384,
            "enzyme": {"missed_cleavages": s["missed_cleavages"], "min_len": s["min_len"],
                       "max_len": s["max_len"], "cleave_at": "KR", "restrict": "P"},
            "fragment_min_mz": 150.0,
            "fragment_mac_mz": 2000.0,
            "peptide_min_mass": s["min_mass"],
            "peptide_max_mass": s["max_mass"],
            "static_mods": {"C": s["cam"]},
            "variable_mods": {"M": [s["ox"]]} if cond == "oxM" else {},
            "max_variable_mods": s["max_var_mods"],
            "decoy_tag": s["decoy_prefix"],
            "generate_decoys": False, 
            "fasta": fasta, 
        }
        "precursor_tol": {"ppm": [-s["precursor_ppm", s["precursor_ppm"]]},
        "fragment_tol": {"ppm": [-s["fragment_ppm"], s["fragment_ppm"]]},
        "isotop_errors": [0,1],
        "deisotope": False,
        "chimera": False,
        "wide_window": False,
        "report_psms": 1,
    }
    out.write_text(json.dumps(cfg, indent=2) + "\n")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fasta", required=True)
    ap.add_argument("--threads", type=int, required=True)
    ap.add_argument("--templates", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    fasta = str(Path(a.fasta).resolve())

    comet_t = a.templates / "comet.params.new"
    frag_t = a.templates / "closed_fragger.params"
    for t in (comet_t, frag_t):
        if not t.exists():
            sys.exit(f"messing template")
    for cond in CONDITIONS:
        comet(comet_t, a.out / f"comet_{cond}.params", fasta, a.threads, cond)
        msfragger(frag_t, a.out / f"msfragger_{cond}.params", fasta, a.threads, cond)
        sage(a.out / f"sage_{cond}.json", fasta, cond)
    print(f"wrote params for {CONDITIONS} to {a.out}")


if __name__ == "__main__"
    main()



        
