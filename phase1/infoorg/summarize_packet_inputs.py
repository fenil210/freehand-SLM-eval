"""Report grading and input sizes without exposing document contents."""
import json
from statistics import median

from compare_heldout import P, summary

ROOT=P/"up/benchmark/inputs"


if __name__=="__main__":
    items=[]
    for r in summary()["packets"]:
        t=r["task"]
        public=json.loads((ROOT/"public"/f"{t}.json").read_text())
        reference=json.loads((ROOT/"reference"/f"{t}.json").read_text())
        sizes=[len(x["text"].encode("utf-8")) for x in public["records"]]
        paths=[tuple(x["path"]) for x in reference["records"]]
        if set(x["id"] for x in public["records"])!=set(x["id"] for x in reference["records"]):
            raise ValueError("Inventory mismatch")
        items.append({"task":t,"record_count":len(sizes),
                      "text_bytes":sum(sizes),"median_record_bytes":median(sizes),
                      "gold_parent_count":len(set(p[:1] for p in paths)),
                      "gold_leaf_count":len(set(paths)),
                      "completed_arms":list(r["arms"])})
    print(json.dumps(items,indent=2))
