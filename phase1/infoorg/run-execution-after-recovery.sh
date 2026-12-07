#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(find recovery-study/{qwen4,coder3} -maxdepth 1 -type f -name '*.json' 2>/dev/null | wc -l) -eq 36 ]] || {
    echo "Recovery experiment not complete; no inference started." >&2
    exit 11
}
flock -n /tmp/freehand-inference.lock bash -c '
  ulimit -v 7714843
  sha256sum -c execution-study/FROZEN.sha256
  exec python -u execution_study.py
'
