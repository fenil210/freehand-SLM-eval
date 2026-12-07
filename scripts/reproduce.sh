#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../phase1/infoorg"
case "${1:-}" in
  baselines)
    [[ $# == 1 ]]
    PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
      python comparative_baselines.py > comparative-author.jsonl
    ;;
  heldout)
    [[ $# -le 2 ]]
    bash run-comparative-stage.sh "${2:-19}"
    ;;
  batch-label)
    [[ $# == 1 ]]
    bash run-batch-label-followup.sh
    python audit_batching_dev.py > batching-dev-summary.json
    ;;
  summarize)
    [[ $# == 1 ]]
    python compare_heldout.py > comparative-summary.json
    python paired_sensitivity.py > comparative-paired-sensitivity.json
    python summarize_packet_inputs.py > comparative-packet-inputs.json
    python audit_native_actions.py > comparative-actions.json
    python audit_react_actions.py > comparative-react-actions.json
    python audit_inbox_credit.py > comparative-inbox-audit.json
    python audit_assignment_permutation.py > comparative-assignment-null.json
    ;;
  *)
    echo 'Usage: bash scripts/reproduce.sh baselines|heldout [COUNT]|batch-label|summarize' >&2
    exit 2
    ;;
esac
