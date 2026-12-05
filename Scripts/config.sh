#!/usr/bin/env bash

set -euo pipefall
export MODE="$MODE:-main}"

export PROJECT_DIRS="${PROJECT_DIR:-$HOME/project/benchmarking}" 
export DATA_RAW="${DATA_RAW:-$PROJECT_DIR/data/raw}"
export DATA_MZML="${DATA_MZML:-$PROJECT_DIR/data/mzml}"
export DB_DIR="${DB_DIR:-$PROJECT_DIR/db}"
export TEMPLATE_DIR="$PROJECT_DIR/params/templates"
export RESULTS="$PROJECT_DIR/results"

export PXD="PXD000000"
export N_FILES=4

export DECOY_PREFIX="rev_"
export HUMAN_FASTA="$HUMAN_FASTA:-$DB_DIR/human_sp.fasta

export ENTRAP_PROTEOME="UP000006548"
export ENTRAP_TAG="_ARATH"
export ENTRAP_FASTA="DB_DIR/entrap${ENTRAP_TAG}.fasta"

#compute

export THREADS="${THREADS:-8}"
export RAYON_NUM_THREADS=$THREADS
export GNU_TIME=/usr/bin/time

#Ms fragger license

export MSFRAGGER_JAR="$HOME/tools/MSFragger/MSFrragger.jar"
export JAVA_MEM="32G"

if [[ $MODE == entrap]]; then 
  export TARGET_DECOY_FASTA="${TARGET_DECOY_FASTA:-$DB_DIR/human_entrap_id.fasta}"
  export PARAM_DIR="$PROJECT_DIR/params/generated_entrap"
  export SEARCH_DIR="$RESULTS/search_entrap"
  export MOKAPOT_DIR="$RESULTS/mokapot_entrap"
  export LOGS="$PROJECT_DIR/logs_entrap"
  export REPLICATES="${REPLICATES:-1}"
else
  export TARGET_DECOY_FASTA="${TARGET_DECOY_FASTA:-$DB_DIR/human_sp_td.fasta}"
  export PARAM_DIR="$PROJECT_DIR/params/generated"
  export SEARCH_DIR="$RESULTS/search"
  export MOKAPOT_DIR="$RESULTS/mokapot"
  export LOGS="$PROJECT_DIR/logs"
  export REPLICATES="${REPLICATES:-3}"
fi

TOOLS=(comet sage msfragger)
CONDITIONS=(nomod oxM)
