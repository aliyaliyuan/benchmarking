#!/usr/bin/env bash

source "$(dirname "$0")/config.sh
mkdir -p "$DATA_MZML"

LIST="$PROJECT_DIR/data/selected_files.txt"
if [[ -f "$LIST" ]]; then mapfile -t RAWS < "$LIST"; else RAWS=("$DATA_RAW"/*.raw); fi

for raw in "${RAWS[@]}"; do 
  out="$DATA_MZML/$(basename "${raw%.raw}").mzML"
  [[ -s "$out" ]] && { echo "exists: $out"; continue; }
  thermorawfileparser -i="$raw" -o="$DATA_MZML" -f=2
done
ls -lh "$DATA_MZML"

