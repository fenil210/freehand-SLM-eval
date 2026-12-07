#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(find recovery-study/{qwen4,coder3} -maxdepth 1 -type f -name '*.json' | wc -l) -eq 36 ]]
[[ $(find execution-study -maxdepth 1 -type f -name '*-*.json' | wc -l) -eq 8 ]]
flock -n 9
ulimit -v 7714843
sha256sum -c recovery-live/FROZEN.sha256
run_one() {
  local task=$1 arm=$2 id
  id=${task//\//-}
  local out="recovery-live/completed/$id/$arm"
  local work="recovery-live/working/$id"
  [[ ! -s "$out/receipt.json" ]] || return 0
  [[ ! -e "$work" ]] || { echo "Archive incomplete work before resuming: $work"; exit 13; }
  printf '%s %s\n' "$task" "$arm"
  timeout --signal=TERM --kill-after=10 535 python -u recovery_live.py "$task" "$arm" > "recovery-live/$id-$arm.log" 2>&1
  [[ -s "$work/receipt.json" ]]
  mkdir -p "$(dirname "$out")"
  mv "$work" "$out"
}
run_one Design/mini-005 generic
run_one Recap/mini-025 specific
run_one Design/mini-005 specific
run_one Recap/mini-025 generic
