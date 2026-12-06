#!/usr/bin/env bash

set -euo pipefail
REPO="$(cd "$(dirname "$0"/.." && pwd)"
export PROJECT_DIR="$REPO/smoke"
export DATA_MZML="$PROJECT_DIR/data/mzml" DBDIR="$PROJECT_DIR/db"
export TARGET_DECOY_FASTA="$DB_DIR/Q99536_td.fasta"
export REPLICATES=1
source "$REPO/scripts/config.sh"

mkdir -p "$DATA_MZML" "$DB_DIR" "$PROJECT_DIR/params"
[[ -f "$DATA_MZML/LQSRPAAPPAPGPGQLTLR.mzML" ]] || \
  wget -q -P "$DATA_MZML" https://raw.githubusercontent.com/lazear/sage/master/tests/LQSRPAAPPAPGPGQLTLR.mzML 
python "$REPO/scripts/make_decoys.py" "$REPO/Q99536.fasta" "$TARGET_DECOY_FASTA" --prefix "$DECOY_PREFIX"

bash "$REPO/scripts/04_make_params.sh"
bash "$REPO/scripts/05_run_searches.sh"
bash "$REPO/scripts/07_analyze.sh"

echo "test successful!"
