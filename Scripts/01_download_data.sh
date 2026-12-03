#!/usr/bin/env bash

source "$(dirname "$0")/config.sh"
mkdir -p "$DATA_RAW"

pridepy download-all-public-raw-files -a "$PXD" -o "$DATA_RAW" -p ftp

