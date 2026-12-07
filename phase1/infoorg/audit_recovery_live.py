"""Audit replay exposure, first retry and final output on completed receipts."""
from collections import Counter
import json
from pathlib import Path
from recovery_study import FEEDBACK, GENERIC, PREFIX, digest

P = Path(__file__).resolve().parent
BASE = P/"recovery-live/completed"


def bash_calls(message):
    for c in message.get("tool_calls", ()):
        f=c.get("function", {})
        if f.get("name")=="bash":
            yield c["id"], json.loads(f["arguments"])["command"]


def stable_prefix(items):
    """Strip volatile call IDs; retain all text, including timestamp-dependent notes."""
    norm=[]
    for msg in items:
        row=dict(msg)
        row.pop("tool_call_id",None)
        if "tool_calls" in row:
            row["tool_calls"]=[{k:v for k,v in call.items() if k!="id"} for call in row["tool_calls"]]
        norm.append(row)
    return digest(norm)


def inspect(path):
    r=json.loads(path.read_text())
    items=json.loads((path.parent/"freehand/transcript.json").read_text())["items"]
    reference=GENERIC if r["arm"]=="generic" else FEEDBACK["ls"]
    seen=set()
    target=None
    i=None
    for n,row in enumerate(items):
        if row.get("role")=="assistant":
            seen.update(cid for cid,cmd in bash_calls(row) if cmd=="ls inbox/*.txt")
        if row.get("role")=="tool" and row.get("tool_call_id") in seen and row.get("content","").strip()==PREFIX+reference:
            target=row
            i=n
            break
    if r["target_denials"] and target is None:
        raise ValueError(f"Target shown but first response not verified for {r['task']}")
    report={"task":r["task"],"arm":r["arm"],"exposed":target is not None,
            "n_target_denials":len(r["target_denials"]),"rt_s":r["runtime_s"],
            "score":r["metric"]["structure_score"],"valid_output":r["metric"]["valid_output"],
            "unplaced":r["metric"]["unplaced"],"stop":r["error"] or r["metadata"]["status"],
            "requests":r["metadata"]["model_calls"],
            "successful_commands":dict(Counter(c["cmd"].split()[0] for c in r["successful_commands"]))}
    if target is not None:
        next_turn=next((row for row in items[i+1:] if row.get("role")=="assistant"), {})
        calls=list(bash_calls(next_turn))
        report["first_retry_command"]=calls[0][1] if calls else None
        report["valid_listing_retry"]=bool(calls and calls[0][1] in ("ls","ls inbox"))
        report["pre_denial_prefix_sha_without_ids"]=stable_prefix(items[:i])
    return report


if __name__=="__main__":
    rows=[inspect(f) for f in sorted(BASE.glob("*/*/receipt.json"))]
    print(json.dumps(rows,indent=2))
