#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
pin=98b7dc9d6738cfaa97db97850df6fcc1ee90b988
export pin
xargs -P 5 -n 2 bash -euc '
rel=$1; hash=$2
[[ "$rel" =~ ^benchmark/inputs/(public|reference)/(Design|Recap)/mini-[0-9]{3}\.json$ && "$hash" =~ ^[a-f0-9]{40}$ ]]
file=up/$rel
if [[ ! -f $file ]]; then
  mkdir -p "$(dirname "$file")"
  curl -fsSL --retry 2 --max-time 30 "https://raw.githubusercontent.com/microsoft/InfoOrgBench/$pin/$rel" -o "$file.part"
  [[ $(git hash-object "$file.part") == "$hash" ]]
  mv "$file.part" "$file"
fi
[[ $(git hash-object "$file") == "$hash" ]]
' _ < comparative-inputs.tsv
