"""Development-only instruction ablation; cloned frozen native operation path."""
import hashlib,json,os,socket,subprocess,sys,threading,time,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/"up/benchmark"))
sys.path.insert(0,str(P.parent.parent/"src/src"))
from run_task import prepare_one,score_one,task_files
from freehand.runtime.agent import Agent
from gate_commands import Guard
from lexical_guard_dev import FolderBatchGuard, LexicalGuard
from labeled_reads_dev import LabeledReadAgent
from native_header_guard_dev import NativeHeaderGuard
from rejection_feedback_dev import FolderFeedbackGuard
S=P.parent/"setup"
def req(url):
    with urllib.request.urlopen(url,timeout=5) as h:return json.load(h)
def main():
    if len(sys.argv)!=3:
        raise SystemExit("Usage: batching_dev.py DEVELOPMENT_TASK CONDITION")
    task,arm=sys.argv[1:]
    if task not in {"Design/mini-001", "Recap/mini-001"} or arm not in {"control","batch","write","both","listing","labels","batch_labels","native_headers","folder_batch","feedback_generic","feedback_specific"}:
        raise SystemExit("Development packets and the frozen conditions only")
    run_code={"control":"f020","batch":"f021","write":"f022","both":"f023","listing":"f024","labels":"f025","batch_labels":"f026","native_headers":"f027","folder_batch":"f028","feedback_generic":"f029","feedback_specific":"f030"}[arm]
    t=time.monotonic()
    _,_,name,h,_=(S/"qwen4-pin.tsv").read_text().strip().split("\t")
    m=S/name
    with m.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==h
    binary=S/"llama-b13034/llama-server"
    run=P/"batching-dev-runs"/task.replace("/","-")/run_code
    if run.exists():raise RuntimeError("Existing run; keep or archive it before any retry")
    prepare_one(task,run,verbose=False)
    work=run/"workspace"
    public=json.loads(task_files(task)[2].read_text())
    guard_class={"listing":LexicalGuard,"native_headers":NativeHeaderGuard,"folder_batch":FolderBatchGuard}.get(arm,Guard)
    known={r["id"] for r in public["records"]}
    g=FolderFeedbackGuard(work,known,mode=arm) if arm.startswith("feedback_") else guard_class(work,known)
    a=(LabeledReadAgent if arm in ("labels","batch_labels") else Agent)(run/"freehand")
    a.read_guard=g
    a.pre_bash_hook=g.hook
    events=[]
    def observe(cmd,rc,duration):events.append({"cmd":cmd,"rc":rc,"seconds":duration})
    a.post_bash_hook=observe
    with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    base=f"http://127.0.0.1:{port}"
    env=dict(os.environ,LD_LIBRARY_PATH=str(binary.parent),OMP_NUM_THREADS="4")
    proc=None;timer=None;err=None;mem=None
    with (run/"server.log").open("a") as log:
        try:
            proc=subprocess.Popen([str(binary),"-m",str(m),"-t","4","-tb","4","-ngl","0","-np","1","-c","16384",
                                 "--host","127.0.0.1","--port",str(port),"--no-webui","--no-webui-mcp-proxy",
                                 "--jinja","--reasoning","off","--no-context-shift"],env=env,stdout=log,stderr=log)
            for _ in range(200):
                if proc.poll() is not None:raise RuntimeError("llama server exited")
                try:
                    if req(base+"/health").get("status")=="ok":break
                except OSError:pass
                time.sleep(.5)
            else:raise RuntimeError("llama server readiness timeout")
            cfg={"model":"Qwen3-4B-Instruct-2507","provider":"openai-chat","api_base":base+"/v1","auth":"none",
                 "stream":False,"workdir":str(work),"max_turns":32,"max_output_tokens":1600,"request_max_retries":0,
                 "unbounded_connection_retries":False,"reasoning_effort":None,"tool_output_max_chars":50000,
                 "request_extra":{"temperature":0,"top_p":1,"seed":0,"cache_prompt":True}}
            (a.h/"config.json").write_text(json.dumps(cfg))
            (a.h/"prompt.md").write_bytes((P.parent.parent/"src/src/freehand/prompt.md").read_bytes())
            sentence=(run/"TASK.md").read_text()
            boundary=("\n\nExecution boundary for this run: only literal commands are allowed. "
                      "Use ls, cat inbox/*.txt or cat with exact listed inbox filenames. To place files, "
                      "use mkdir -p group/proposal, then mv inbox/F001.txt inbox/F002.txt group/proposal/ "
                      "(using actual IDs and previously created directories; folder names shown are placeholders). Individual commands only, no compound shell. "
                      "The host runs the inventory checker and scorer afterward; do not try to call the checker yourself.")
            instructions=[]
            if arm in ("batch","both","batch_labels"):
                instructions.append("When reading files, use one cat command with several literal inbox filenames "
                                    "(up to eight files per request) instead of one request per file.")
            if arm in ("write","both"):
                instructions.append("Do not wait to read the whole inbox before starting to place records. "
                                    "As soon as you have evidence for a particular folder placement, make that move.")
            if arm=="native_headers":
                instructions.append("Use a filename-labeled batch read such as tail -n +1 -v -- inbox/F001.txt inbox/F002.txt "
                                    "with two to eight literal filenames and at most 30,000 bytes combined.")
            addon=("\n\n" + " ".join(instructions)) if instructions else ""
            (a.h/"task.md").write_text(sentence+boundary+addon)
            timer=threading.Timer(470,a.cancel);timer.start()
            a.run()
        except Exception as e:
            err=repr(e)
        finally:
            if timer:timer.cancel()
            if proc:
                try:mem=next(x for x in Path(f"/proc/{proc.pid}/status").read_text().splitlines() if x.startswith("VmHWM:"))
                except (OSError,StopIteration):pass
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=8)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
    metric=score_one(run,verbose=False)
    result={"arm":arm,"requested_wall_cap_s":470,"cache_prompt":True,"task":task,"agent":"Freehand v0.1.0","error":err,"runtime_s":time.monotonic()-t,
        "metadata":a.meta,"peak_server_rss":mem,"successful_commands":[x for x in events if x["rc"]==0],
        "attempted_disallowed":g.denied,"metric":metric}
    (run/"receipt.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result),flush=True)
if __name__=="__main__":main()
