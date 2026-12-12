#!/usr/bin/env bash
""" Runs pipeline"""


S="$(cd "$(dirname "$0")" && pwd)"
source "$S/config.sh"
set +e   

mkdir -p "$PROJECT_DIR/logs/pipeline"

FROM="${FROM:-01}"
for step in 01_download_data 02_convert_mzml 03_build_database 04_make_params \
            05_run_searches 06_mokapot 07_analyze; do

  [[ "${step%%_*}" < "$FROM" ]] && continue
  log="$PROJECT_DIR/logs/pipeline/$step.log"
  echo "[$(date '+%F %T')] START $step"

  bash "$S/$step.sh" > "$log" 2>&1
  rc=$?
  if (( rc != 0 )); then
    echo "[$(date '+%F %T')] FAILED $step (exit $rc) - see $log"
    tail -15 "$log"
    exit "$rc"
  fi
  echo "[$(date '+%F %T')] DONE  $step"
done
echo "[$(date '+%F %T')] PIPELINE COMPLETE - results in $RESULTS"
