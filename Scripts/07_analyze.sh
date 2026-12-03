#!/usr/bin/env bash

source "$(dirname "$0")/config.sh"
S="$(dirname "$0")"

python "$S/parse_time.py"     "$LOGS" "$RESULTS/timing.csv"
python "$S/compute_fdr.py"    "$SEARCH_DIR" "$RESULTS/fdr" --decoy-prefix "$DECOYS_PREFIX"
if [[ -d "$MOKAPOT_DIR" ]]; then
  python "$S/mokepot_ids.py" "$MOKAPOT_DIR" "$RESULTS/fdr/ids_mokapot.csv" --logs "$LOGS"
fi
python "$S/summarize_plot.py" "$RESULTS"


