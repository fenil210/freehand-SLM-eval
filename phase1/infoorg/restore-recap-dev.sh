#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rev=98b7dc9d6738cfaa97db97850df6fcc1ee90b988
while IFS=$'\t' read -r p h; do
  [[ "$p" == benchmark/inputs/public/Recap/mini-001.json || "$p" == benchmark/inputs/reference/Recap/mini-001.json ]]
  [[ "$h" =~ ^[a-f0-9]{40}$ ]]
  f="up/$p"
  mkdir -p "$(dirname "$f")"
  if [[ ! -f "$f" ]] || [[ "$(git hash-object "$f")" != "$h" ]]; then
    curl -fLsS --retry 2 --max-time 35 "https://raw.githubusercontent.com/microsoft/InfoOrgBench/$rev/$p" -o "$f.part"
    [[ "$(git hash-object "$f.part")" == "$h" ]]
    mv "$f.part" "$f"
  fi
done < recap-dev.tsv
