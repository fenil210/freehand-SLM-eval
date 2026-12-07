"""Post-hoc: separate a strict leading textual call from a native tool call."""
import json

from recovery_study import ROOT, cases, classify


def leading_call(text):
    if not isinstance(text,str):
        return None
    try:
        value, _ = json.JSONDecoder().raw_decode(text.lstrip())
    except ValueError:
        return None
    if not isinstance(value,dict) or set(value) != {"name","arguments"}:
        return None
    if value["name"] != "bash" or not isinstance(value["arguments"],dict):
        return None
    return {"function":{"name":"bash","arguments":json.dumps(value["arguments"])}}


if __name__=="__main__":
    by_id={row["case"]:row for row in cases()}
    out=[]
    for f in sorted(f for m in ("qwen4","coder3") for f in (ROOT/m).glob("*.json")):
        row=json.loads(f.read_text())
        if row.get("result")!="no_tool" or not row.get("response"):
            continue
        message=row["response"]["choices"][0]["message"]
        assert not message.get("tool_calls")
        call=leading_call(message.get("content"))
        out.append({"model":row["model"],"case":row["case"],"arm":row["arm"],
                    "literal_leading_json":call is not None,
                    "text_only_valid_retry": bool(call and classify({"tool_calls":[call]},by_id[row["case"]])=="valid_retry")})
    print(json.dumps(out,indent=2))
