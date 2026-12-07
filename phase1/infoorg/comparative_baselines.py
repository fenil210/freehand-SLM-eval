"""Evaluate source-pin author algorithms on every frozen evaluation packet."""
import json
from pathlib import Path

from reproduce_clustering import run

P = Path(__file__).resolve().parent

if __name__ == "__main__":
    tasks = (P/"comparative-packets.txt").read_text().splitlines()
    receipts = P/"comparative-author"
    receipts.mkdir(exist_ok=True)
    for task in tasks:
        for method in ("silhouette", "fixed_cut"):
            target = receipts/f'{task.replace("/", "-")}-{method}.json'
            if target.exists():
                print(target.read_text().strip(), flush=True)
                continue
            row = run(task, method)
            tmp = target.with_suffix(".part")
            tmp.write_text(json.dumps(row)+"\n")
            tmp.replace(target)
            print(json.dumps(row), flush=True)
