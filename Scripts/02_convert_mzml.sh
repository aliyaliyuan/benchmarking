#!/usr/bin/env bash
# Converts raw to mzML

source "$(dirname "$0")/config.sh"
mkdir -p "$DATA_MZML"

# Builds the list of raw files to convert
LIST="$PROJECT_DIR/data/selected_files.txt"
RAWS=()
if [[ -f "$LIST" ]]; then
  while read -r name; do
    [[ -z "$name" || "$name" == \#* ]] && continue
    RAWS+=("$DATA_RAW/$(basename "$name")")
  done < "$LIST"
else
  RAWS=("$DATA_RAW"/*.raw)
fi

for raw in "${RAWS[@]}"; do

  [[ -f "$raw" ]] || { echo "missing: $raw" >&2; exit 1; }

  out="$DATA_MZML/$(basename "${raw%.raw}").mzML"

  [[ -s "$out" ]] && { echo "exists: $out"; continue; }
  thermorawfileparser -i="$raw" -o="$DATA_MZML" -f=2
done
# show files to verify they convert4ed
ls -lh "$DATA_MZML"
