"""Summarize completed development receipts and model-visible read outputs."""
from collections import Counter
import json
from pathlib import Path
import re

P = Path(__file__).resolve().parent
FILE = re.compile(r"inbox/(F\d{3})\.txt")
MARK = re.compile(r"(?m)^==> inbox/(F\d{3})\.txt <==$")


def audit(path):
    r = json.loads(path.read_text())
    transcript = json.loads((path.parent / "freehand/transcript.json").read_text())["items"]
    journal = [json.loads(x) for x in
               (path.parent / "freehand/log/journal.jsonl").read_text().splitlines()]
    paths = json.loads(path.with_name("task.json").read_text())["expected"]
    categories = Counter()
    unique = set()
    if r["metadata"]["transcript_edits"] != 0:
        raise ValueError(f"Unexpected transcript edits: {path}")
    for entry in r["successful_commands"]:
        cmd = entry["cmd"]
        if cmd.startswith("cat "):
            ids = FILE.findall(cmd)
            if cmd == "cat inbox/*.txt":
                categories["wildcard"] += 1
            elif len(ids) > 1:
                categories["explicit_batch"] += 1
            else:
                categories["single"] += 1
            unique.update(ids)
    results = [item["content"] for item in transcript if item.get("role") == "tool"]
    labels = [MARK.findall(result) for result in results if isinstance(result,str)]
    successful_moves = [row for row in journal if row["kind"] == "tool_result"
                        and row.get("exit_code") == 0]
    move_calls = [row for row in journal if row["kind"] == "tool_call"
                  and row["tool"] == "bash" and
                  json.loads(row["args"]).get("command", "").startswith("mv ")]
    first_move = move_calls[0] if move_calls else None
    success_count = sum(row["cmd"].startswith("mv ") for row in r["successful_commands"])
    score = r["metric"]
    return {
        "task": r["task"], "arm": r["arm"], "score": score["structure_score"],
        "valid": score["valid_output"], "placed": len(paths) - score["unplaced"],
        "n_records": len(paths), "wall_s": r["runtime_s"], "stop": r["error"] or r["metadata"]["status"],
        "explicit_id_mentions_in_successful_reads": len(unique),
        "read_commands": dict(categories),
        "nonempty_header_responses": sum(bool(n) for n in labels),
        "distinct_labeled_ids": len({i for row in labels for i in row}),
        "first_move_attempt_turn": first_move["turn"] if first_move else None,
        "seconds_to_first_move_attempt": first_move["ts"] - r["metadata"]["t0"] if first_move else None,
        "successful_move_calls": success_count, "successful_tool_results_in_journal": len(successful_moves),
        "requests": r["metadata"]["model_calls"],
        "input_tokens": r["metadata"]["input_tokens"],
        "cached_tokens": r["metadata"]["cached_tokens"],
        "output_tokens": r["metadata"]["output_tokens"],
    }


if __name__ == "__main__":
    out = [audit(f) for f in sorted((P / "batching-dev-runs").glob("*/*/receipt.json"))]
    print(json.dumps(out, indent=2))
