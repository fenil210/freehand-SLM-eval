#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $# -eq 2 ]]
flock -n 9 || exit 12
sha256sum -c BATCHING-DEV.sha256
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v 7714843
time timeout --signal=TERM --kill-after=10 535 python -u batching_dev.py "$@"
