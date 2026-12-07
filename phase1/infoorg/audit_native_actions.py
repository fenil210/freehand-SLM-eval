"""Profile the executed action mix for completed restricted Freehand episodes."""
from collections import Counter
import json
import re
from pathlib import Path

P = Path(__file__).resolve().parent
ID = re.compile(r"inbox/(F[0-9]{3})\.txt")


def measure(receipt, files):
    events = receipt["successful_commands"]
    kinds = Counter(x["cmd"].split()[0] for x in events)
    reads = set()
    single_reads = 0
    wildcard_reads = 0
    written = set()
    for e in events:
        cmd = e["cmd"]
        ids = ID.findall(cmd)
        if cmd.startswith("cat "):
            if cmd == "cat inbox/*.txt":
                wildcard_reads += 1
                # Every available fixture is public and files previously moved
                # cannot have been returned by a wildcard on the inbox.
                reads.update(set(files)-written)
            else:
                single_reads += len(ids)==1
                reads.update(ids)
        elif cmd.startswith("mv "):
            written.update(ids)
    outcome = receipt["metric"]
    return {
        "task": receipt["task"], "model_calls": receipt["metadata"]["model_calls"],
        "successful_ops": dict(kinds), "unique_records_read":len(reads),
        "single_file_reads":single_reads, "wildcard_reads":wildcard_reads,
        "denied_ops":len(receipt["attempted_disallowed"]),
        "unique_moves":len(written), "unplaced":outcome.get("unplaced"),
        "score":outcome["structure_score"], "wall_s":receipt["runtime_s"],
        "stop":receipt["error"] or receipt["metadata"]["status"],
    }


if __name__ == "__main__":
    out=[]
    for f in sorted((P/"comparative-runs").glob("*/freehand/receipt.json")):
        r=json.loads(f.read_text())
        task=json.loads((f.parent/"task.json").read_text())
        out.append(measure(r, task["expected"]))
    print(json.dumps(out,indent=2))
