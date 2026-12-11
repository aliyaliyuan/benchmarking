#!/usr/bin/env bash
# figures and whatnot

source "$(dirname "$0")/config.sh"
S="$SCRIPT_DIR"

python "$S/parse_time.py"     "$LOGS" "$RESULTS/timing.csv"
python "$S/compute_fdr.py"    "$SEARCH_DIR" "$RESULTS/fdr" --decoy-prefix "$DECOY_PREFIX"
# mokapot results are optional (e.g. the smoke test skips step 06).
if [[ -d "$MOKAPOT_DIR" ]]; then
  python "$S/mokapot_ids.py" "$MOKAPOT_DIR" "$RESULTS/fdr/ids_mokapot.csv" --logs "$LOGS"
fi
python "$S/summarize_plot.py" "$RESULTS"



