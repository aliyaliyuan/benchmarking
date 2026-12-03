#!/usr/bin/env bash

source "$(dirname "$0")/config.sh
mkdir -p "$TEMPLATE_DIR" "$PARAM_DIR"

pushd "$TEMPLATE_DIR" >/dev/null
[[ -f comet.params.new ]] || comet -p
[[ -f closed_fragger.params ]] || java -jar "$MSFRAGGER_JAR" --config
popd >/dev/null

python "$(dirname "$0")/make_params.py \
  --fasta "$TARGET_DECOY_FASTA" --threads "$THREADS" \
  --templates "$TEMPLATE_DIR" --out "$PARAMS_DIR"

