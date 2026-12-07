"""Check deterministic replay of previously interrupted local runs."""
import json
import re
from pathlib import Path

P=Path(__file__).resolve().parent


def items(path):
    result=[]
    for line in path.read_text().splitlines():
        try:
            x=json.loads(line)["answer"]
        except (KeyError,json.JSONDecodeError):
            # In a forcibly interrupted JSONL, the last line may be partial.
            break
        result.append([
            {"text":c["message"].get("content"),
             "tool": [m["function"] for m in c["message"].get("tool_calls",[])],
             "finish":c.get("finish_reason")} for c in x["choices"]
        ])
    return result


if __name__=="__main__":
    rows=[]
    for old in sorted((P/"comparative-interruptions").glob("*/replies.jsonl")):
        task=re.match(r"((?:Design|Recap)-mini-\d+)-react-",old.parent.name)
        if not task:continue
        new=P/"comparative-runs"/task[1]/"react"
        if not (new/"receipt.json").is_file():continue
        a,b=items(old),items(new/"replies.jsonl")
        n=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
        rows.append({"task":task[1],"original_complete_responses":len(a),"rerun_complete_responses":len(b),
                     "common_response_prefix":n,"entire_original_prefix_reproduced":n==len(a)})
    print(json.dumps(rows,indent=2))
