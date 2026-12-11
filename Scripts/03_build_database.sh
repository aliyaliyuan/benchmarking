#!/usr/bin/env bash
# Download human (and entrapment) reviewed proteomes from UniProt and build
# concatenated target-decoy FASTAs 
# Files written to db/:
#   human_sp.fasta        
#   human_sp_td.fasta       human targets + reversed decoys (~40,828) - main run
#   db_info.txt             download date, entry counts and md5 checksums


source "$(dirname "$0")/config.sh"
S="$SCRIPT_DIR"
mkdir -p "$DB_DIR"

# uniprot human db
uniprot() {
  curl -fsSL -o "$2" \
    "https://rest.uniprot.org/uniprotkb/stream?format=fasta&query=%28proteome%3A$1%29%20AND%20%28reviewed%3Atrue%29"
}

# Only downloads if the file is missing or empty
[[ -s "$HUMAN_FASTA" ]] || uniprot UP000005640 "$HUMAN_FASTA"
[[ -s "$ENTRAP_FASTA" ]] || uniprot "$ENTRAP_PROTEOME" "$ENTRAP_FASTA"

# target decoy
python "$S/make_decoys.py" "$HUMAN_FASTA" "$DB_DIR/human_sp_td.fasta" --prefix "$DECOY_PREFIX"

# record UniProt download date, entry counts, checksums for documentation
{
  echo "downloaded: $(date -Iseconds)"
  for f in "$HUMAN_FASTA" "$ENTRAP_FASTA" "$DB_DIR"/*_td.fasta; do
    echo "$(basename "$f"): $(grep -c '^>' "$f") entries md5 $(md5sum < "$f" | cut -c1-32)"
  done
} | tee "$DB_DIR/db_info.txt"
