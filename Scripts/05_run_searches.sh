#!/usr/bin/env bash
# Runs every tool x condition x replicate, timed with GNU time -v



source "$(dirname "$0")/config.sh"
mkdir -p "$LOGS" "$SEARCH_DIR"

# gather mzml files
shopt -s nullglob
MZML=("$DATA_MZML"/*.mzML)
shopt -u nullglob
(( ${#MZML[@]} > 0 )) || { echo "no mzML files in $DATA_MZML" >&2; exit 1; }

# CPU pinning: if taskset exists (Linux), PIN becomes "taskset -c 0-7" and is put
# in front of every command
PIN=()
command -v taskset >/dev/null && PIN=(taskset -c "0-$((THREADS - 1))")

# keep run outputs separate
FAILED=()
stage_inputs() { mkdir -p "$1"; for f in "${MZML[@]}"; do ln -sf "$f" "$1/"; done; }

# Runs COMMAND under GNU time (and taskset)
timed() {
  local label=$1; shift
  echo "[$(date +%T)] start $label"
  if "$GNU_TIME" -v -o "$LOGS/$label.time.txt" "${PIN[@]}" "$@" > "$LOGS/$label.log" 2>&1; then
    echo "[$(date +%T)] done $label"
  else
    echo "[$(date +%T)] FAILED $label (see $LOGS/$label.log)" >&2
    return 1
  fi
}

for rep in $(seq 1 "$REPLICATES"); do
  for cond in "${CONDITIONS[@]}"; do
    for tool in "${TOOLS[@]}"; do
      out="$SEARCH_DIR/$tool/$cond/rep$rep"
      # label such as "sage__oxM__rep2" parse_time.py splits it on "__" later.
      label="${tool}__${cond}__rep${rep}"
      [[ -e "$out/.done" ]] && { echo "skip $label"; continue; }
      stage_inputs "$out"
      # Uses the matched parameter file for each tool
      case $tool in
        comet)
          # Comet: -P<file> gives the params file, it writes <name>.txt (tab-
          # separated PSMs) and <name>.pin (Percolator input) beside each mzML
          cmd=(comet -P"$PARAM_DIR/comet_$cond.params" "$out"/*.mzML) ;;
        sage)
          # Sage: JSON config, -o sets the output folder, --write-pin also writes
          # a Percolator input file for mokapot. Main output is results.sage.tsv
          cmd=(sage "$PARAM_DIR/sage_$cond.json" -o "$out" --write-pin "$out"/*.mzML) ;;
        msfragger)
          # remove cached index so every replicate pays the same indexing cost
          rm -f "$(dirname "$TARGET_DECOY_FASTA")"/*.pepindex
          # MSFragger: Java program; -Xmx sets the maximum heap (32 GB). Writes
          # <name>.tsv and <name>.pin beside each mzML (output_format = tsv_pin).
          cmd=(java -Xmx"$JAVA_MEM" -jar "$MSFRAGGER_JAR" "$PARAM_DIR/msfragger_$cond.params" "$out"/*.mzML) ;;
        *) echo "unknown tool $tool" >&2; exit 1 ;;
      esac
      if timed "$label" "${cmd[@]}"; then
        touch "$out/.done"
      else
        FAILED+=("$label")
      fi
    done
  done
done

# Report any failures at the end (and exit non-zero so run_all.sh stops).
if (( ${#FAILED[@]} )); then
  echo "Oops! try again. The run(s) failed: ${FAILED[*]}" >&2
  exit 1
fi
