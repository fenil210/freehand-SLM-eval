#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p execution-study
base=https://raw.githubusercontent.com/ShishirPatil/gorilla/6ea57973c7a6097fd7c5915698c54c17c5b1b6c8/berkeley-function-call-leaderboard/bfcl_eval/data
fetch() {
  local artifact=$1 target=$2 digest=$3
  if [[ ! -f $target ]]; then
    curl --proto '=https' -fLsS --retry 2 --max-time 35 "$base/$artifact" -o "$target.part"
    [[ $(git hash-object "$target.part") == "$digest" ]]
    mv "$target.part" "$target"
  fi
  [[ $(git hash-object "$target") == "$digest" ]]
}
fetch BFCL_v4_multi_turn_base.json execution-study/records.jsonl 656fbd5e56969373353cd58b880234a6cc4edc99
fetch possible_answer/BFCL_v4_multi_turn_base.json execution-study/answers.jsonl 3ee85fcd5e8cccca24e2347e464b58fd1b9f02a1
