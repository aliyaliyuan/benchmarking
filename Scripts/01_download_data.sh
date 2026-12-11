#!/usr/bin/env bash
# Download the four QC raw files used in the paper from PRIDE
source "$(dirname "$0")/config.sh"
mkdir -p "$DATA_RAW"

FILES=(QExHF10717std.raw QExHF10735std.raw QExHF10748std.raw QExHF10772std.raw)

for f in "${FILES[@]}"; do
  pridepy download-file-by-name -a "$PXD" -f "$f" -o "$DATA_RAW" --checksum-check
done

