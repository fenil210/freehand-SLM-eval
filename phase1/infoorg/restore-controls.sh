#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rev=98b7dc9d6738cfaa97db97850df6fcc1ee90b988
export base="https://raw.githubusercontent.com/microsoft/InfoOrgBench/$rev"
while IFS=$'\t' read -r p h; do
  [[ "$p" == benchmark/* || "$p" == harness/* || "$p" == pyproject.toml ]]
  [[ "$h" =~ ^[a-f0-9]{40}$ ]]
  f="up/$p"
  mkdir -p "$(dirname "$f")"
  if [[ ! -f "$f" ]] || [[ "$(git hash-object "$f")" != "$h" ]]; then
    curl -fLsS --retry 2 --max-time 35 "$base/$p" -o "$f"
  fi
  [[ "$(git hash-object "$f")" == "$h" ]]
done < <(cat upstream-controls.tsv upstream-prompts.tsv)
