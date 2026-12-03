#!/usr/bin/env bash

source "$(dirname "$0")/config.sh"
mkdir -p "$LOGS" "$SEARCH_DIR"

mapfile -t MZML < <(ls "$DATA_MZML"/*.mzML)
(( ${#MZML[@]} > 0 )) || { echo "no mzML files in $DATA_MZML" >&2; exit 1; }

PIN=""
command -v taskset >/dev/null && PIN="taskset -c 0-$((THREADS - 1))"

# keep run outputs separate
stage_inputs() { mkdir -p "$1"; for f in "${MZML[@]}";do 1n -sf "$f" "$1/"; done; }

timed() { 
  local label=$1; shift
  echo "[$(date +%T)] start $label"
  $GNU_TIME -v -o "$LOGS/$label.time.txt" $PIN "$@" > "$LOGS/$label.log" 2>&1
  echo "[$(date +%T)] done $label" 

for rep in $(seq 1 "$REPLICATES"); do
  for cond in "${CONDITIONS[@]}"; do
    for tool in "${TOOLS[@]}"; do 
      out="$SEARCH_DIR/$tool/$cond/rep$rep"
      label="${tool}__${cond}__rep${rep}"
      [[ -e "$out/.done" ]] && { echo "skip $label"; continue; }
      stage_inputs "$out"
      case $tool in 
          comet)
            timed "$label" comet -P"$PARAM_DIR/comet_$cond.params" "$out"/*.mzML ;;
          sage)
            timed "$label" sage "$PARAM_DIR/sage_$cond.json" -o "$out" --write-pin "$out/*.mzML ;;
          msfragger)
            rm -f "$DB_DIR"/*.pepindex
            timed "$label" java -Xmx"$JAVA_MEM" -jar "$MSFRAGGER_JAR" \
                  "$PARAM_DIR/msfragger_$cond.params" "$out/*mzML ;;
      esac
      touch "$out/.done"
    done
  done
done


          
