"""Build packet-level comparisons from completed receipts only."""
from itertools import combinations
import json
from math import comb
from pathlib import Path
from statistics import mean,median

P = Path(__file__).resolve().parent
ARMS = ("freehand","react","direct","silhouette","fixed_cut")
FAMILIES = ("All", "Design", "Recap")


def one(arm, record):
    m = record["metric"]
    native = record.get("metadata") or {}
    agent = record.get("agent") if isinstance(record.get("agent"), dict) else {}
    usage = agent.get("usage") or record.get("usage") or {}
    return {"score": m["structure_score"], "parent_recall": m.get("parent_recall"),
            "leaf_recall": m.get("leaf_recall"), "valid": m["valid_output"],
            "folder_economy": m.get("folder_economy"), "unplaced": m.get("unplaced"),
            "integrity_problems": m.get("problems") or [],
            "wall_s": record.get("runtime_s",record.get("wall_s",record.get("org_seconds"))),
            "model_calls": native.get("model_calls", agent.get("requests", 1 if usage else None)),
            "input_tokens": native.get("input_tokens",usage.get("input_tokens",usage.get("prompt_tokens"))),
            "output_tokens": native.get("output_tokens",usage.get("output_tokens",usage.get("completion_tokens"))),
            "server_rss": record.get("peak_server_rss",record.get("server_rss")),
            "reported_stop": record.get("error") or agent.get("stop_reason") or record.get("response_status") or native.get("status"),
            "underlying_error_type": agent.get("error_type"),
            "episode_seconds_reported": agent.get("elapsed_seconds",native.get("elapsed_s")),
            "cached_input_tokens": native.get("cached_tokens",(usage.get("prompt_tokens_details") or {}).get("cached_tokens"))}


def paired(rows, arm_a, arm_b):
    d = [r["arms"][arm_a]["score"] - r["arms"][arm_b]["score"] for r in rows
         if arm_a in r["arms"] and arm_b in r["arms"]]
    wins = sum(x>1e-12 for x in d);losses=sum(x<-1e-12 for x in d)
    n = wins+losses
    return {"n_pairs":len(d), "mean_delta": mean(d) if d else None,
            "median_delta":median(d) if d else None,
            "wins":wins,"losses":losses,"ties":len(d)-n,
            "conditional_two_sided_sign_p": min(1.,2*sum(comb(n,k) for k in range(min(wins,losses)+1))/2**n) if n else None}


def summary():
    rows=[]
    for task in (P/"comparative-packets.txt").read_text().splitlines():
        tid=task.replace("/","-")
        row={"task":task,"arms":{},"incomplete":[]}
        for arm in ARMS:
            folder=P/"comparative-runs"/tid/arm
            f=folder/"receipt.json" if arm in ARMS[:3] else P/"comparative-author"/f"{tid}-{arm}.json"
            if not f.is_file():
                if folder.exists(): row["incomplete"].append(arm)
                continue
            data=json.loads(f.read_text())
            if data["metric"]["task"]!=task: raise ValueError(f"Wrong task in {f}")
            row["arms"][arm]=one(arm,data)
        rows.append(row)
    result={}
    for label in FAMILIES:
        sel=[r for r in rows if label=="All" or r["task"].split("/")[0]==label]
        totals={}
        for arm in ARMS:
            r=[x["arms"][arm] for x in sel if arm in x["arms"]]
            totals[arm]={"n":len(r),"score":mean(x["score"] for x in r) if r else None,
                         "median_wall_s":median(x["wall_s"] for x in r) if r else None,
                         "valid":sum(x["valid"] for x in r)}
        result[label]={"planned":len(sel),"arm_totals":totals,
                       "paired":{f"{a}_minus_{b}":paired(sel,a,b) for a,b in combinations(ARMS,2)}}
    return {"summary":result,"packets":rows}

if __name__ == "__main__":
    print(json.dumps(summary(),indent=2))
