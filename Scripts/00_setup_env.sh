#!/usr/bin/env bash
# Creates "bench" conda env with all tools, and record versions
# MSFragger is not on conda (license), you must download it and set MSFRAGGER_JAR in config.sh
# Pipeline versions: 
#   comet-ms             Comet search engine (bioconda)
#   sage-proteomics      Sage search engine (bioconda)
#   thermorawfileparser  converts Thermo .raw files to mzML (step 02)
#   openjdk=17           Java runtime needed to run MSFragger's .jar
#   time                 GNU time
#   pandas/numpy/matplotlib/seaborn  for the analysis and figure scripts
#   pridepy (pip)        PRIDE archive client (used by 01_download_data.sh ALL=1)
#   mokapot (pip)        semi-supervised rescorer 
#
# After installing, it writes every tool's version (plus host, CPU count and
# RAM) to results/requirements.txt, which is what the Methods section cites.
#
# Usage:   bash Scripts/00_setup_env.sh
# Then:    conda activate bench
# =============================================================================

source "$(dirname "$0")/config.sh"

#creates conda env
conda create -y -n bench -c conda-forge -c bioconda python=3.11 comet-ms sage-proteomics thermorawfileparser openjdk=17 time "pandas<3" "numpy<2" matplotlib seaborn  
  
# pridepy and mokapot are installed with pip inside the env 
conda run -n bench pip install pridepy mokapot

# taking note of versions for documentation
mkdir -p "$RESULTS"
{
  echo "date: $(date -Iseconds)"
  echo "host: $(hostname) cpus: $(nproc) mem: $(free -g | awk '/Mem/{print $2}')G"
  echo "comet: $(conda run -n bench comet 2>&1 | grep -m1 -i version || true)"
  echo "sage: $(conda run -n bench sage --version 2>&1 || true)"
  # MSFragger is not in the env, so its version is taken from the .jar file name
  echo "msfragger: $(basename "$MSFRAGGER_JAR")"
  echo "java: $(conda run -n bench java --version 2>&1 | head -1)"
  echo "thermorawfileparser: $(conda run -n bench thermorawfileparser --version 2>&1 | head -1 || true)"
  echo "mokapot: $(conda run -n bench pip show mokapot 2>/dev/null | awk '/^Version/{print $2}')"
} | tee "$RESULTS/requirements.txt"
