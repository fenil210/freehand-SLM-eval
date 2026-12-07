#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "${1:-}" =~ ^([1-9]|1[0-9])$ ]]
n=$1
mkdir -p comparative-logs
i=0
while IFS= read -r task; do
  ((i+=1))
  ((i<=n)) || break
  tid=${task//\//-}
  arms=(freehand react direct)
  if ((i%2==0)); then arms=(react freehand direct); fi
  for arm in "${arms[@]}"; do
    path="comparative-runs/$tid/$arm"
    if [[ -f "$path/receipt.json" ]]; then continue; fi
    # Wait for any already running arm without starting a second model.
    ( flock -w 550 9 ) 9>/tmp/freehand-inference.lock
    if [[ -f "$path/receipt.json" ]]; then continue; fi
    if [[ -d "$path" ]]; then
      echo "Incomplete existing $task $arm; inspect before replacing it." >&2
      exit 13
    fi
    printf '%s %s\n' "$task" "$arm"
    bash run-comparative-arm.sh "$task" "$arm" 9>/tmp/freehand-inference.lock > "comparative-logs/$tid-$arm.log" 2>&1
    [[ -s "$path/receipt.json" ]] || exit 14
    python compare_heldout.py > comparative-summary.part
    mv comparative-summary.part comparative-summary.json
  done
done < comparative-packets.txt
