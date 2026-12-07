#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
IFS=$'\t' read -r repo rev name sha size < coder3-pin.tsv
if [[ ! -f "$name" ]]; then
  curl -fLsS --max-time 165 "https://huggingface.co/$repo/resolve/$rev/$name?download=true" -o "$name.part"
  [[ $(wc -c < "$name.part") -eq "$size" ]]
  printf '%s  %s\n' "$sha" "$name.part" | sha256sum -c -
  mv "$name.part" "$name"
fi
printf '%s  %s\n' "$sha" "$name" | sha256sum -c -
