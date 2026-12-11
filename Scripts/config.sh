#!/usr/bin/env bash
# settings and where everything is
set -euo pipefail
export MODE="${MODE:-main}"     

# SCRIPT_DIR is always the Scripts/ folder, wherever the caller is.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SCRIPT_DIR

export PROJECT_DIR="${PROJECT_DIR:-$(dirname "$SCRIPT_DIR")}"
export DATA_RAW="${DATA_RAW:-$PROJECT_DIR/data/raw}"
export DATA_MZML="${DATA_MZML:-$PROJECT_DIR/data/mzml}"
export DB_DIR="${DB_DIR:-$PROJECT_DIR/db}"
export TEMPLATE_DIR="${TEMPLATE_DIR:-$PROJECT_DIR/params/templates}"
export RESULTS="${RESULTS:-$PROJECT_DIR/results}"

# Dataset: set PXD to the real PRIDE accession, and list the raw file names to use
export PXD="${PXD:-PXD048839}"
export N_FILES="${N_FILES:-4}"

# Decoy proteins are reversed copies of the real ("target") proteins
export DECOY_PREFIX="${DECOY_PREFIX:-rev_}"
# UniProt UP000005640 
export HUMAN_FASTA="${HUMAN_FASTA:-$DB_DIR/human_sp.fasta}"

export THREADS="${THREADS:-8}"
export RAYON_NUM_THREADS="$THREADS"  # Sage thread count
export GNU_TIME="${GNU_TIME:-$(type -P time || echo /usr/bin/time)}"

# MSFragger 
export MSFRAGGER_JAR="${MSFRAGGER_JAR:-$HOME/tools/MSFragger-4.4.1/MSFragger-4.4.1.jar}"
export JAVA_MEM="${JAVA_MEM:-32G}"

read -ra TOOLS <<< "${TOOLS_LIST:-comet sage msfragger}"
read -ra CONDITIONS <<< "${CONDITIONS_LIST:-nomod oxM}"
