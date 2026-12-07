"""Profile requested ReAct-FC calls; original grader supplies actual outcomes."""
from collections import Counter
import json
from pathlib import Path

P=Path(__file__).resolve().parent


def audit(run):
    r=json.loads((run/"receipt.json").read_text())
    elapsed=0.
    actions=Counter()
    first_move=None
    turns=[]
    for i,l in enumerate((run/"replies.jsonl").read_text().splitlines(),1):
        event=json.loads(l)
        elapsed+=event["seconds"]
        for item in event["answer"]["choices"]:
            for t in item["message"].get("tool_calls",[]):
                name=t["function"]["name"]
                actions[name]+=1
                if name=="move_files" and first_move is None:
                    first_move={"turn":i,"cumulative_rpc_seconds":elapsed}
        turns.append(i)
    a=r["agent"]; m=r["metric"]
    if len(turns)!=a["requests"]:
        raise ValueError("ReAct receipt and successful request trace disagree")
    return {"task":r["task"],"completed_requests":len(turns),
            "requested_tools":dict(actions),"first_move_request":first_move,
            "rejected_tools":a["rejected_tools"],"unplaced":m.get("unplaced"),
            "score":m["structure_score"],"wall_s":r["wall_s"],"status":a["stop_reason"]}


if __name__=="__main__":
    v=[audit(f.parent) for f in sorted((P/"comparative-runs").glob("*/react/receipt.json"))]
    print(json.dumps(v,indent=2))
