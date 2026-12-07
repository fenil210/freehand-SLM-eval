"""Descriptive paired deltas, with finalist bootstrap only after all 19 pairs."""
import json
import random
from statistics import mean

from compare_heldout import ARMS, summary

FAMILIES=("Design","Recap")


def contrast(packets,a,b,*,n_boot=20_000):
    strata={f:[] for f in FAMILIES}
    for row in packets:
        arm=row["arms"]
        if a in arm and b in arm:
            strata[row["task"].split("/")[0]].append(arm[a]["score"]-arm[b]["score"])
    n=sum(map(len,strata.values()))
    partial={f:mean(g) if g else None for f,g in strata.items()}
    family_mean=mean(partial.values()) if all(g for g in strata.values()) else None
    result={"n":n,"n_by_family":{f:len(g) for f,g in strata.items()},
            "per_family_delta":partial,
            "pooled_delta":mean([d for g in strata.values() for d in g]) if n else None,
            "equal_family_weight_delta":family_mean,"packet_bootstrap_95":None,
            "note":"This quantifies selected-packet variation, not uncertainty across new domains."}
    if n != len(packets) or not all(strata.values()):
        return result
    rng=random.Random(126375)
    values=[]
    for _ in range(n_boot):
        x=[d for group in strata.values() for d in rng.choices(group,k=len(group))]
        values.append(mean(x))
    values.sort()
    result["packet_bootstrap_95"]=[values[int((n_boot-1)*p)] for p in (.025,.975)]
    return result


if __name__=="__main__":
    packets=summary()["packets"]
    v={f"freehand_minus_{b}":contrast(packets,"freehand",b) for b in ARMS[1:]}
    print(json.dumps(v,indent=2))
