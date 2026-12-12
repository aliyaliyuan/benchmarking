## Quick start

```bash
bash Scripts/00_setup_env.sh         
conda activate bench  
bash Scripts/run_all.sh           
```

## Before you start

1. **Edit `Scripts/config.sh`.** Select thread count, tools, reference FASTA, etc 
2. **Install MSFragger by hand.** Can't download via conda. Download it and set `MSFRAGGER_JAR` in `config.sh`.
3. **List the raw files** to use in `data/selected_files.txt` (one name per line)

NOTE: All tools have GUIs, but using bash scripts was simpler for this project. The focus is on the tools, not GUI experience.

## Pipeline

| Step | Script | When | What it does |
|------|--------|------|--------------|
| 00 | `00_setup_env.sh` | Once, first | Creates conda env (Comet, Sage, ThermoRawFileParser, Java, GNU time, mokapot, pandas/matplotlib, …) and writes tool versions to `results/requirements.txt` |
| — | `smoke_test.sh` | After 00, before real data | Runs the whole pipeline end to end on one tiny spectrum file and one protein, writing only under `smoke/`, Confirms every tool and script connects |
| 01 | `01_download_data.sh` | Start of main run | Downloads the raw files listed in `data/selected_files.txt` from PRIDE and checks each file's size |
| 02 | `02_convert_mzml.sh` | After 01 |  `.raw` files to mzML with ThermoRawFileParser |
| 03 | `03_build_database.sh` | After 02 (or any time before 04) | Downloads human UniProt proteome and builds a target-decoy FASTA (reverse of expression) |
| 04 | `04_make_params.sh` | After 03 | Generates each tool's default parameter file and harmonizes |
| 05 | `05_run_searches.sh` | After 04 | Runs the main benchmark: every tool × condition (`nomod`, `oxM`) × 3 replicates, timed with GNU `time -v` and pinned to 8 cores |
| 06 | `06_mokapot.sh` | After 05 | Rescores each tool's `.pin` output with mokapot (replicate 1 only), so all tools are also compared under the same rescorer |
| 07 | `07_analyze.sh` | After 05 (and 06) | Generates figures |

### Running steps 01–07 

```bash
conda activate bench
bash Scripts/run_all.sh              
```

To make troubleshooting easier, each step writes a log. Every step skips work that's already done, so after a failure you can just re-run it. The searches take a long time, so run it in the background with nohup or tmux.


## Helper scripts 

| Script | Called by | Purpose |
|--------|-----------|---------|
| `config.sh` | every step | Shared settings |
| `make_decoys.py` | 03 | Concatenates target FASTAs and adds reversed-sequence decoys |
| `make_params.py` | 04 | Holds the shared search settings (`SEARCH`) and writes matched Comet/Sage/MSFragger params |
| `fix_msfragger_pin.py` | 06 | Makes MSFragger output compatible with mokapot (the other tools output already are) |
| `parse_time.py` | 07 | GNU reports into `results/timing.csv` |
| `compute_fdr.py` | 07 | Applies one target-decoy FDR to every tool's native output and writes `results/fdr/ids.csv`|
| `mokapot_ids.py` | 07 | Counts mokapot-accepted PSMs, peptides and proteins and writes `results/fdr/ids_mokapot.csv` |
| `summarize_plot.py` | 07 | Generates `summary.csv` and figures 1–3|
| `plot_style.py` | plotting scripts | Style for figures |

## Output

| File | Contents |
|------|----------|
| `results/requirements.txt` | Tool versions and host info (for Methods) |
| `results/timing.csv` | Wall time, CPU time and peak memory per run (Table 2) |
| `results/fdr/ids.csv` | Identifications at 1% / 5% FDR per tool × condition |
| `results/summary.csv` | Merged IDs and timing |
| `results/figures/` | Figs 1–4 |
| `results/scaling/` | Scaling points, medians and fitted exponents (step 09) |
