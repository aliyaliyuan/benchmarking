#!/usr/bin/env bash
# Rescores each tool's Percolator (.pin) output with mokapot, so all tools are also
# compared with the same semi-supervised rescoring
# Python implementation of Percolator
# Input:  .pin files ("Percolator input", one row per PSM with its features)
#          rep1 
# Output: results/mokapot/<tool>/<cond>/  - PSM, peptide and protein tables with
#         mokapot q-values; plus logs/mokapot__<tool>__<cond>.mktime.txt 


source "$(dirname "$0")/config.sh"
mkdir -p "$MOKAPOT_DIR" "$LOGS"
FAILED=()

for tool in "${TOOLS[@]}"; do
  for cond in "${CONDITIONS[@]}"; do
    run="$SEARCH_DIR/$tool/$cond/rep1"
    # All .pin files of this run 
    shopt -s nullglob
    PINS=("$run"/*.pin)
    shopt -u nullglob
    (( ${#PINS[@]} )) || { echo "no .pin files in $run, skipping" >&2; continue; }
    out="$MOKAPOT_DIR/$tool/$cond"
    mkdir -p "$out"
    if [[ $tool == msfragger ]]; then
      # MSFragger 4.x puts the charge inside the pin peptide string; clean copies for mokapot
      python "$SCRIPT_DIR/fix_msfragger_pin.py" "$out/pin_fixed" "${PINS[@]}"
      PINS=("$out/pin_fixed"/*.pin)
    fi
    label="mokapot__${tool}__${cond}"
    echo "[$(date +%T)] $label (${#PINS[@]} pin files)"

    # mokapot options ( based on mokapot docs)
    "$GNU_TIME" -v -o "$LOGS/$label.mktime.txt" \
      mokapot "${PINS[@]}" --aggregate \
        --dest_dir "$out" --file_root "${tool}_${cond}" \
        --seed 1 --max_workers "$THREADS" \
        --proteins "$TARGET_DECOY_FASTA" --decoy_prefix "$DECOY_PREFIX" \
        --enzyme '[KR](?!P)' --missed_cleavages 2 \
        --min_length 7 --max_length 50 \
      > "$LOGS/$label.log" 2>&1 \
      || { echo "FAILED $label (see $LOGS/$label.log)" >&2; FAILED+=("$label"); }
  done
done
# Checks if things were written
ls -R "$MOKAPOT_DIR" | head -40

if (( ${#FAILED[@]} )); then
  echo "Oops! try again.  mokapot run(s) failed: ${FAILED[*]}" >&2
  exit 1
fi
