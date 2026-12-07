"""Matched literal versus typed operations on an in-memory public file fixture."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import time
from urllib.request import Request, urlopen

from recovery_study import dump
from execution_server import server

D = Path(__file__).resolve().parent / "execution-study"
IDS = (1, 3, 16, 25)
BLOBS = {"records": "656fbd5e56969373353cd58b880234a6cc4edc99",
         "answers": "3ee85fcd5e8cccca24e2347e464b58fd1b9f02a1"}
GOALS = {
    1: ("Move the workspace log.txt into its existing archive folder.",
        [("mv", "/alex/workspace/log.txt", "/alex/workspace/archive/log.txt")]),
    3: ("Copy the test image and the test document from the photography folder into its existing backup_tests folder. Keep the originals.",
        [("cp", f"/alex/projects/photography/{name}", f"/alex/projects/photography/backup_tests/{name}")
         for name in ("test_image1.jpg", "test_document.txt")]),
    16: ("In the research directory, make a copy of research_notes.txt inside archives named 2024_research_backup.txt. Leave the original where it is.",
         [("cp", "/alex/research/research_notes.txt", "/alex/research/archives/2024_research_backup.txt")]),
    25: ("Copy summary.txt from the workspace folder into the existing Research2023 folder. Keep the original.",
         [("cp", "/workspace/summary.txt", "/workspace/Research2023/summary.txt")]),
}
PATH = r"/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*"


def load(which):
    data = (D/f"{which}.jsonl").read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == BLOBS[which]
    return {r["id"]: r for line in data.splitlines() if (r := json.loads(line))}


def flatten(tree, base=""):
    files, dirs = {}, set()
    for name, node in tree.items():
        p = f"{base}/{name}"
        if node["type"] == "file":
            files[p] = node["content"]
        else:
            dirs.add(p)
            subfiles, subdirs = flatten(node["contents"], p)
            files.update(subfiles)
            dirs.update(subdirs)
    return files, dirs


def apply(op, src, dst, state, dirs):
    if op == "ls" and not src and not dst:
        return {"files": sorted(state), "directories": sorted(dirs)}
    if op not in ("cp", "mv") or not all(isinstance(x,str) and re.fullmatch(PATH,x)
                                         and not {"..","."}.intersection(x.split("/")) for x in (src,dst)):
        return {"error":"Use one available operation and absolute virtual paths."}
    if dst in dirs:
        dst = dst + "/" + PurePosixPath(src).name
    if src not in state or str(PurePosixPath(dst).parent) not in dirs or dst in state:
        return {"error":"Source must exist. Destination directory must exist and the destination file must not exist."}
    state[dst] = state[src]
    if op == "mv":
        del state[src]
    return {"ok":True, "source": src, "destination": dst}


def spec(name, desc, args):
    return {"type":"function","function":{"name":name,"description":desc,"parameters":{
        "type":"object","properties":{a:{"type":"string"} for a in args},
        "required":list(args),"additionalProperties":False}}}


SCHEMAS = {
    "literal":[spec("operation", "Run a single simulated file operation: ls, cp SOURCE DESTINATION, or mv SOURCE DESTINATION.", ("command",))],
    "typed":[spec("ls","List files and directories.", ()),
             spec("cp","Copy SOURCE to DESTINATION, keeping the source.", ("source","destination")),
             spec("mv","Move SOURCE to DESTINATION, removing the source.", ("source","destination"))],
}


def parse(call, arm):
    f = call["function"]
    values = json.loads(f["arguments"])
    if arm == "literal":
        if f["name"] != "operation" or set(values) != {"command"}:
            return None
        cmd = values["command"]
        if cmd == "ls":
            return "ls","",""
        if isinstance(cmd,str) and (m := re.fullmatch(fr"(cp|mv) ({PATH}) ({PATH})",cmd)):
            return tuple(m.groups())
    elif f["name"] == "ls" and values == {}:
        return "ls","",""
    elif f["name"] in ("cp","mv") and set(values)=={"source","destination"}:
        return f["name"],values["source"],values["destination"]
    return None


def run(case, arm, fixture, base):
    source, dirs = fixture
    state, gold = dict(source), dict(source)
    goal, ops = GOALS[case]
    for args in ops:
        assert apply(*args,gold,dirs).get("ok")
    messages = [{"role":"system","content":"Complete the requested file operation on the virtual workspace using the provided tools. File paths are absolute within the virtual map. Use list to inspect it when needed. Return briefly after finishing."},
                {"role":"user","content":goal}]
    usage = Counter()
    accepted = rejected = calls = 0
    t = time.monotonic()
    for _ in range(5):
        body = {"model":"Qwen3-4B-Instruct-2507","messages":messages,
                "tools":SCHEMAS[arm],"temperature":0,"top_p":1,"seed":0,
                "max_tokens":600,"cache_prompt":True,"stream":False}
        with urlopen(Request(base+"/v1/chat/completions",dump(body).encode(),
                             {"Content-Type":"application/json"}),timeout=150) as h:
            response = json.load(h)
        calls += 1
        usage.update({k:v for k,v in (response.get("usage") or {}).items() if isinstance(v,int)})
        msg = response["choices"][0]["message"]
        proposals = msg.get("tool_calls") or []
        messages.append({"role":"assistant","content":msg.get("content") or "", **({"tool_calls":proposals} if proposals else {})})
        if not proposals or len(proposals)>4:
            break
        for prop in proposals:
            try:
                act = parse(prop,arm)
            except (ValueError,KeyError,TypeError):
                act = None
            result = apply(*act,state,dirs) if act else {"error":"Unsupported call. Use one listed operation."}
            accepted += "error" not in result
            rejected += "error" in result
            messages.append({"role":"tool","tool_call_id":prop["id"],"content":dump(result)})
        if state == gold:
            break
    return {"case":case,"arm":arm,"exact_file_state":state==gold,
            "wall_s":time.monotonic()-t,"accepted":accepted,"rejected":rejected,
            "requests":calls,"usage":dict(usage),"history":messages,
            "final_hash":hashlib.sha256(dump(state).encode()).hexdigest()}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--verify",action="store_true")
    rows=load("records")
    traces=load("answers")
    fixtures={}
    for cid in IDS:
        key=f"multi_turn_base_{cid}"
        files, dirs = flatten(rows[key]["initial_config"]["GorillaFileSystem"]["root"])
        check=dict(files)
        trace=" ".join(x for turn in traces[key]["ground_truth"] for x in turn)
        for act in GOALS[cid][1]:
            assert act[0]+"(" in trace
            assert apply(*act,check,dirs).get("ok")
        assert check != files
        fixtures[cid]=(files,dirs)
    print("Verified four pinned fixtures and all four scripted transitions.",flush=True)
    if ap.parse_args().verify:
        return
    with server("qwen4") as base:
        for i, case in enumerate(IDS):
            for arm in (("literal","typed") if i%2==0 else ("typed","literal")):
                target=D/f"{case}-{arm}.json"
                if target.exists():
                    continue
                row=run(case,arm,fixtures[case],base)
                tmp=target.with_suffix(".part")
                tmp.write_text(json.dumps(row,indent=2)+"\n")
                tmp.replace(target)
                print(case,arm,row["exact_file_state"],flush=True)


if __name__ == "__main__":
    main()
