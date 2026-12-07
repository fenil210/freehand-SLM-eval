"""Scripted positive control through the pinned Freehand dispatcher and benchmark scorer."""
from collections import defaultdict
import json
from pathlib import Path
import tempfile
from comparative_freehand import Agent, Guard, P, prepare_one, score_one, task_files


def control(task, run):
    prepare_one(task,run,verbose=False)
    work=run/"workspace"
    public=json.loads(task_files(task)[2].read_text())
    gold=json.loads(task_files(task)[3].read_text())
    ids={row["id"] for row in public["records"]}
    g=Guard(work,ids)
    agent=Agent(run/"freehand")
    agent.cfg={"workdir":str(work),"tool_output_max_chars":50000}
    agent.pre_bash_hook=g.hook
    groups=defaultdict(list); parents={}
    n=0
    def execute(command):
        nonlocal n
        assert g.check(command),command
        n+=1
        out=agent.tool_bash({"command":command,"timeout_s":3},n)
        assert "[exit 0," in out,(command,out)
        return out
    assert ids <= {s.removesuffix(".txt") for s in execute("ls inbox").split()}
    assert public["records"][0]["text"].strip() in execute("cat inbox/"+public["records"][0]["id"]+".txt")
    for r in gold["records"]:
        path=tuple(r["path"])
        if path[0] not in parents:
            parents[path[0]]=f"p{len(parents)+1:02d}"
        groups[path].append(r["id"])
    for i,(path,members) in enumerate(sorted(groups.items()),1):
        folder=f"{parents[path[0]]}/l{i:02d}"
        execute("mkdir -p "+folder)
        execute("mv "+" ".join("inbox/"+x+".txt" for x in members)+" "+folder+"/")
    grade=score_one(run,verbose=False)
    assert grade["valid_output"] and grade["unplaced"]==0 and grade["exact_tree"]
    assert abs(grade["structure_score"]-1)<1e-12
    return {"task":task,"n":len(ids),"successful_native_tool_calls":n,
            "official_structure_score":grade["structure_score"],"remaining":grade["unplaced"],
            "model_calls":0,"note":"Operator-supplied correct moves are a pipeline check, not model performance."}

if __name__=="__main__":
    with tempfile.TemporaryDirectory(dir=P) as folder:
        out=[control(task,Path(folder)/task.replace("/","-")) for task in ("Design/mini-001","Recap/mini-001")]
        print(json.dumps(out,indent=2))
