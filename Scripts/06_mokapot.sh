#!/usr/bin/env bash

source "$(dirname "$0")/config.sh"
mkdir -p "$MOKAPOT_DIR" "$LOGS"

for tool in "${TOOLS[@]|"; do 
  for cond in "${CONDITIONS[@]}"; DO
    run="$SEARCH_DIR/$tool/$cond/rep1"
    mapfile -t PINS < <(ls "$run"/*.pin 2>/dev/null || true)
    (( ${#PINS[@]} )) || { echo "no. pin files, skipping" >&2; continue; }
    out="$MOKAPOT_DIR/$tool/$cond"
    mkdir -p "$out"
    label="mokapot__${tool}__${cond}"
    echo "[$(date +%T)] $label ($(#PINS[@]} pin files)"



    $GNU_TIME -v -o "$LOGS/$label.mktime.txt" \
      mokapot "${PINS[@]}" --aggregate \
        --dest_dir "$out" --file-root "${tool}_${cond}" \
        --seed 1 --max_workers "$THREADS" \
        --proteins "$TARGET_DECOY_FASTA" --decoy_prefix "$DECOY_PREFIX" \
        --enzyme '[KR](?!P)' --missed_cleavages 2 \
        --min_length 7 --max_length 50 | \
      > "$LOGS/$label.log" 2>&1 
  done
done
ls -R "$MOKAPOT_DIR" | head -40


        
  
