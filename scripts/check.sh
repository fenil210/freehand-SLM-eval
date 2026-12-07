#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  "") upstream=0 ;;
  --with-upstream) upstream=1 ;;
  *) echo "Usage: bash scripts/check.sh [--with-upstream]" >&2; exit 2 ;;
esac
[[ $# -le 1 ]]
export PYTHONDONTWRITEBYTECODE=1
python -m unittest discover -s tests -v
for script in scripts/*.sh phase1/infoorg/*.sh; do bash -n "$script"; done
cd phase1/infoorg
sha256sum -c COMPARATIVE.sha256
sha256sum -c BATCHING-DEV.sha256
python -m unittest -v test_gate test_lexical_guard_dev
if (( upstream )); then
  python -m unittest -v test_inbox_credit test_labeled_reads_dev test_native_header_guard_dev
  python validate_native_writes.py
fi
