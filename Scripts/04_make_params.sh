#!/usr/bin/env bash
# harmonize search parameterse for all 3 tools

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/config.sh"
mkdir -p "$TEMPLATE_DIR" "$PARAM_DIR"

# template commands write into the current folder
pushd "$TEMPLATE_DIR" >/dev/null

# Comet: write its default parameter file
[[ -f comet.params.new ]] || comet -p

# MSFragger: only if it is in the TOOLS list in config.sh
if [[ " ${TOOLS[*]} " == *" msfragger "* && ! -f closed_fragger.params ]]; then
  # "closed" = a normal search with a narrow precursor tolerance 
  java -jar "$MSFRAGGER_JAR" --config closed
  [[ -f closed_fragger.params ]] || { echo "MSFragger did not create closed_fragger.params" >&2; ls >&2; exit 1; }
fi

popd >/dev/null

# matched parameter files
python "$SCRIPT_DIR/make_params.py" \
  --fasta "$TARGET_DECOY_FASTA" --threads "$THREADS" \
  --templates "$TEMPLATE_DIR" --out "$PARAM_DIR"
