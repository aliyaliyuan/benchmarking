#!/usr/bin/env bash

source "$(dirname "$0")/config.sh
S="$(dirname "$0")"
mkdir -p "$DB_DIR"
uniprot() {
  curl -sSL -o "$2" \
    "https://rest.uniprot.org/uniprotkb/stream?format=fasta&query=%28proteome%3A$1%29%20AND%20%28reviewed%3Atrue%29"
}

[[ -s "$HUMAN_FASTA" || uniprot UP000005640 "$HUMAN_FASTA"
[[ -s "$ENTRAP_FASTA" ]] || uniprot "$ENTRAP_PROTEOME" "$ENTRAP_FASTA"

python "$/make_decoys.py" "$HUMAN_FASTA" "$DB_DIR/human_sp_td.fasta" --prefix "$DECOY_PREFIX"
python "$/make_decoys.py" "$HUMAN_FASTA" "$ENTRAP_FASTA" "$DB_DIR/human_entrap_td.fasta" --prefix "$DECOY_PREFIX"

# uniprot release

{
  echo "downloaded: $(date - Iseconds)"
    for f in "$HUMAN_FASTA" "$ENTRAP_FASTA" "DB_DIR"/*_td.fasta; do 
      echo "$(basename "$f"): $(grep -c '^>' "$f") entries mdS $(md5sum < "$f" | cut -c1-32)"
    done
} | tee "$DB_DIR/db_info.txt"


  
