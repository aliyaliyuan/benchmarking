#!/usr/bin/env bash

source "$(dirname "$0")/config.sh"

conda create -y -n bench -c conda-forge -c bioconda \
  python=3.11 comet-ms sage-proteomics thermorawfileparser openjdk=17 time \
  pandas numpy matplotlib seaborn
conda run -n bench pip install pridepy upsetplot mokapot

# taking note of versions for documentation

mkdir -p "$PROJECT_DIR/results"
{
  echo "date: $(date -Iseconds)"
  echo "host: $(hostname) cpus: $(nproc) mem: $(free -g | awk '/Mem/{print $2}')G"
  echo "comet: $(conda run -n bench comet 2>&1 | grep -m1 -i version || true)"
  echo "sage: $(conda run -n bench sage --version 2>&1 || true)"
  echo "msfragger: $(basename "$MSFRAGGER_JAR")"
  echo "java: $(conda run -n bench java --version 2>&1 | head -1)"
  echo "thermorawfileparse: $(conda run -n bench thermorawfileparse --version 2>&1 | head -1 || true)"
} | tee "$PROJECT_DIR/results/requirements.txt
