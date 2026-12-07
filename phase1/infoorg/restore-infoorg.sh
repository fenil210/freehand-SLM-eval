#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
pin=$(cut -f1 pin.txt)
while IFS=$'\t' read -r rel pin_blob; do
  mkdir -p "$(dirname "up/$rel")"
  test -s "up/$rel" || { curl -fsSL --retry 1 --max-time 35 "https://raw.githubusercontent.com/microsoft/InfoOrgBench/$pin/$rel" -o "up/$rel.part"; mv "up/$rel.part" "up/$rel"; }
done < fetch.tsv
python - <<'PY'
import hashlib
from pathlib import Path
for line in Path('fetch.tsv').read_text().splitlines():
    name,sha=line.split('\t')
    data=Path('up',name).read_bytes()
    assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==sha,name
PY
