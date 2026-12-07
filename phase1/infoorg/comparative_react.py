"""Run the published InfoOrgBench ReAct-FC loop via a local Chat endpoint only."""
import hashlib,json,os,socket,subprocess,sys,time
from pathlib import Path
from urllib.request import Request
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P/"up/benchmark"),str(P/"up/harness")]
from run_task import prepare_one,score_one,task_files
from infoorgbench_harness.reactfc import run_episode
from infoorgbench_harness.models.http import _open_no_redirect
from infoorgbench_harness.models.protocols import CHAT,RESPONSES,from_responses_request
from stock_artifact import req

class LocalChat:
    protocol=CHAT
    def __init__(self,port,deadline,trace):
        self.url=f"http://127.0.0.1:{port}/v1/chat/completions"
        self.deadline=deadline;self.trace=trace
    def request(self,source_protocol,body):
        assert source_protocol==RESPONSES
        remaining=self.deadline-time.monotonic()
        if remaining<=0:raise TimeoutError
        data=from_responses_request(body,CHAT)
        data.update({"temperature":0,"seed":0,"top_p":1,"cache_prompt":True,"stream":False})
        request=Request(self.url,data=json.dumps(data,separators=(",",":")).encode(),headers={"Content-Type":"application/json"})
        begin=time.monotonic()
        with _open_no_redirect(request,remaining) as f:raw=f.read(16_000_001)
        if len(raw)>16_000_000:raise ValueError("oversize provider response")
        out=json.loads(raw)
        self.trace.write(json.dumps({"seconds":time.monotonic()-begin,"answer":out})+"\n")
        self.trace.flush()
        return raw,"application/json"

def main():
    task=sys.argv[1]
    if len(sys.argv)!=2 or task not in (P/"comparative-packets.txt").read_text().splitlines():
        raise SystemExit("Pass one frozen comparison task")
    run=P/"comparative-runs"/task.replace("/","-")/"react"
    if run.exists():raise RuntimeError("Existing run; do not overwrite")
    t=time.monotonic()
    S=P.parent/"setup"
    _,_,name,model_hash,_=(S/"qwen4-pin.tsv").read_text().strip().split("\t")
    with (S/name).open("rb") as h:need=hashlib.file_digest(h,"sha256").hexdigest()
    if need!=model_hash:raise RuntimeError("model pin check failed")
    binary=S/"llama-b13034/llama-server"
    prepare_one(task,run,verbose=False)
    (run/"workspace").rename(run/"input-verification")
    family,_,packet_path,_=task_files(task)
    packet=json.loads(packet_path.read_text())
    with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
    env=dict(os.environ,LD_LIBRARY_PATH=str(binary.parent),OMP_NUM_THREADS="4")
    args=[str(binary),"-m",str(S/name),"-t","4","-tb","4","-ngl","0","-np","1","-c","16384","--host","127.0.0.1",
          "--port",str(port),"--no-webui","--no-webui-mcp-proxy","--jinja","--reasoning","off","--no-context-shift"]
    with (run/"server.log").open("w") as log,(run/"replies.jsonl").open("w",buffering=1) as trace:
        proc=subprocess.Popen(args,env=env,stdout=log,stderr=log)
        result=None;rss=None
        try:
            for _ in range(150):
                if proc.poll() is not None:raise RuntimeError("server exited")
                try:
                    if req(f"http://127.0.0.1:{port}/health").get("status")=="ok":break
                except OSError:pass
                time.sleep(.5)
            else:raise TimeoutError("server readiness")
            result=run_episode(packet,family=family,model="Qwen3-4B-Instruct-2507",backend=LocalChat(port,time.monotonic()+470,trace),
                  settings={"max_output_tokens":1600,"decision_turns":32,"episode_seconds":470},workspace_root=run/"workspace")
            rss=next((x for x in Path(f"/proc/{proc.pid}/status").read_text().splitlines() if x.startswith("VmHWM:")),None)
        finally:
            proc.terminate()
            try:proc.wait(timeout=8)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
    result={"task":task,"arm":"published ReAct-FC over local OpenAI Chat; not equal primitive access","wall_s":time.monotonic()-t,
           "server_rss":rss,"agent":result,"metric":score_one(run,verbose=False)}
    (run/"receipt.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)

if __name__=="__main__":main()
