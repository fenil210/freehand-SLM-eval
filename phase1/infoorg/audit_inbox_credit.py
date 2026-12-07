"""Post-hoc, zero-inference attribution of official agreed triplets."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/"up/benchmark/engine"))
from scoring.structure import _closest, shared_depth, strip_common_prefix, structure_metrics


def mapping(file,key):
    rows=json.loads(file.read_text())[key]
    res={r["id"]:tuple(r["path"]) for r in rows}
    if len(res)!=len(rows):
        raise ValueError(f"Duplicate record ID: {file}")
    return res


def is_unplaced(path):
    return path == ("inbox",)


def decompose(out,gold):
    if out.keys()!=gold.keys():
        raise ValueError("Output must preserve the gold inventory")
    ids=sorted(out)
    r=dict(zip(ids,strip_common_prefix(gold[i] for i in ids)[0],strict=True))
    counters=defaultdict(Counter)
    for triple in combinations(ids,3):
        pairs=list(combinations(triple,2))
        ref_depth=[shared_depth(r[i],r[j]) for i,j in pairs]
        out_depth=[shared_depth(out[i],out[j]) for i,j in pairs]
        ref_pair=_closest(*ref_depth)
        out_pair=_closest(*out_depth)
        level=min(ref_depth)
        if ref_pair < 0 or ref_pair!=out_pair:
            continue
        i,j=pairs[out_pair]
        n=int(is_unplaced(out[i]))+int(is_unplaced(out[j]))
        counters[level][("placed_pair","mixed_pair","inbox_pair")[n]]+=1
    official=structure_metrics(out,gold)
    for level in official["levels"]:
        if sum(counters[level["level"]].values())!=level["agreed"]:
            raise AssertionError("Attribution did not reproduce official agreement")
    return counters,official


def audit(receipt,arm):
    row=json.loads(receipt.read_text())
    if not row['metric']['valid_output']:
        return None
    task=row["metric"]["task"]
    gold=mapping(P/"up/benchmark/inputs/reference"/f"{task}.json","records")
    out=mapping(receipt.with_name("output.json"),"assignments")
    silhouette_dir = P / "smoke" / f'author-silhouette-{task.replace("/", "-")}'
    silhouette = mapping(silhouette_dir / "output.json", "assignments")
    attribution,official=decompose(out,gold)
    if abs(official["structure_score"]-row["metric"]["structure_score"])>1e-12:
        raise AssertionError("Replay score differs from official receipt")
    pending={i for i in out if is_unplaced(out[i])}
    if len(pending)!=row["metric"]["unplaced"]:
        raise AssertionError("Inbox size mismatch")
    masked={i:out[i] if i in pending else silhouette[i] for i in out}
    masked_attribution,masked_grade=decompose(masked,gold)
    totals=sum(attribution.values(),Counter())
    return {
        "task":task,"arm":arm,"n_records":len(out),"unplaced":len(pending),
        "official_structure_score":official["structure_score"],
        "actual_agreed_triplets_by_level":attribution,
        "actual_agreed_triplets":dict(totals),
        "directly_actioned_agreement_fraction":totals['placed_pair']/sum(totals.values()) if totals else None,
        "same_subset_silhouette_structure_score":masked_grade["structure_score"],
        "same_subset_silhouette_agreed_triplets_by_level":masked_attribution,
    }


if __name__=="__main__":
    results=[]
    for arm in ("freehand","react","direct"):
        for file in sorted((P/"comparative-runs").glob(f"*/{arm}/receipt.json")):
            result=audit(file,arm)
            if result is not None:
                results.append(result)
    print(json.dumps(results,indent=2))
