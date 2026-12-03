#!/usr/bin/env bash

export MODE=entrap
S="$(dirname "$0")"
source "$S/config.sh"

bash "$S/04_make_params.sh"
bash "$S/05_run_searches.sh"
bash "$S/06_mokapot.sh"
python "$S/entrapment_fdp.py" "$SEARCH_DIR" "$RESULTS.entrapment" \
  --mokapot-dior "$MOKAPOT_DIR" \
  --human-fasta "$HUMAN_FASTA" --entrap-fasta "$ENTRAP_FASTA" \
  --entrap-tag "$ENTRAP_TAG" --decoy-prefix "$DECOY_PREFIX"
  
