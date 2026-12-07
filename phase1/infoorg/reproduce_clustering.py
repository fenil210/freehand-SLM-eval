"""Reproduce author baseline from source and time artifact creation, not grade computation."""
import json, resource, sys, time
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P/"up/benchmark"),str(P/"up/benchmark/algorithm-source")]
from completion.methods import predict
from run_task import prepare_one,score_one,task_files
def run(task,method):
    family,_,p,_=task_files(task)
    r=P/"smoke"/("author-"+method+"-"+task.replace("/","-"))
    if r.exists(): raise RuntimeError("Already prepared: use a fresh run path")
    t=time.monotonic()
    prepare_one(task,r,verbose=False)
    data=json.loads(p.read_text())
    prep=time.monotonic()
    prediction=predict(data,method)
    pred=time.monotonic()
    assert sorted(o['id'] for o in prediction["assignments"])==sorted(o['id'] for o in data['records'])
    for o in prediction["assignments"]:
        src=r/"workspace"/"inbox"/(o["id"]+".txt")
        folder=(r/"workspace").joinpath(*o["path"])
        folder.mkdir(exist_ok=True,parents=True)
        src.rename(folder/src.name)
    end=time.monotonic()
    result=score_one(r,verbose=False)
    return dict(method=method,org_seconds=end-t,predict_seconds=pred-prep,
                max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,metric=result)
if __name__=="__main__":
    assert len(sys.argv)==3 and sys.argv[2] in {"silhouette","fixed_cut"}
    res=run(sys.argv[1],sys.argv[2])
    print(json.dumps(res))
