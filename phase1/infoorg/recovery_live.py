"""Live two-packet feedback diagnostic; same frozen native allowlist."""
import hashlib,json,os,socket,subprocess,sys,threading,time,urllib.request
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/"up/benchmark"))
sys.path.insert(0,str(P.parent.parent/"src/src"))
from run_task import prepare_one,score_one,task_files
from freehand.runtime.agent import Agent
from gate_commands import Guard
from recovery_study import FEEDBACK, GENERIC
S=P.parent/"setup"
def req(url):
    with urllib.request.urlopen(url,timeout=5) as h:return json.load(h)
def main():
    if len(sys.argv)!=3:
        raise SystemExit("Usage: recovery_live.py TASK ARM")
    task,arm=sys.argv[1:]
    if task not in {"Design/mini-005","Recap/mini-025"} or arm not in {"generic","specific"}:
        raise SystemExit("Only the preselected diagnostic arms and packets are allowed")
    t=time.monotonic()
    _,_,name,h,_=(S/"qwen4-pin.tsv").read_text().strip().split("\t")
    m=S/name
    with m.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==h
    binary=S/"llama-b13034/llama-server"
    run=P/"recovery-live"/"working"/task.replace("/","-")
    if run.exists():raise RuntimeError("Existing run; keep or archive it before any retry")
    prepare_one(task,run,verbose=False)
    work=run/"workspace"
    public=json.loads(task_files(task)[2].read_text())
    g=Guard(work,{r["id"] for r in public["records"]})
    a=Agent(run/"freehand",)
    width=max(len(GENERIC),len(FEEDBACK["ls"]))
    shown=[]
    def hook(cmd):
        reason=g.hook(cmd)
        if reason and cmd=="ls inbox/*.txt":
            shown.append({"turn":a.meta["turn"],"command":cmd})
            return (GENERIC if arm=="generic" else FEEDBACK["ls"]).ljust(width)
        return reason
    a.pre_bash_hook=hook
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
            (a.h/"task.md").write_text(sentence+boundary)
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
    result={"arm":arm,"target_denials":shown,"requested_wall_cap_s":470,"cache_prompt":True,"task":task,"agent":"Freehand v0.1.0","error":err,"runtime_s":time.monotonic()-t,
        "metadata":a.meta,"peak_server_rss":mem,"successful_commands":[x for x in events if x["rc"]==0],
        "attempted_disallowed":g.denied,"metric":metric}
    (run/"receipt.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result),flush=True)
if __name__=="__main__":main()
