#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Follow-up is separate from the frozen evaluation and begins only after it.
while IFS= read -r task; do
  for arm in freehand react direct; do
    [[ -s "comparative-runs/${task//\//-}/$arm/receipt.json" ]] || {
      printf 'Missing frozen receipt: %s %s\n' "$task" "$arm" >&2
      exit 11
    }
  done
done < comparative-packets.txt
mkdir -p batching-dev-logs
run_one() {
  local task=$1 arm=$2 code=$3 path="batching-dev-runs/${1//\//-}/$3"
  [[ ! -s "$path/receipt.json" ]] || return 0
  [[ ! -d "$path" ]] || { echo "Incomplete $task $arm; retain before retry" >&2; return 13; }
  printf '%s %s\n' "$task" "$arm"
  bash run-batching-dev.sh "$task" "$arm" 9>/tmp/freehand-inference.lock > "batching-dev-logs/${task//\//-}-$arm.log" 2>&1
  [[ -s "$path/receipt.json" ]]
}
# Two explicitly labeled development packets, alternating order of
# the matched batching arms. No based-on-results expansion.
run_one Design/mini-001 batch f021
run_one Recap/mini-001 batch_labels f026
run_one Design/mini-001 batch_labels f026
run_one Recap/mini-001 batch f021
