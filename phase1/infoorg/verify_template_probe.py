"""No-sampling audit of the pinned server template and native parser."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import Request, urlopen

from recovery_study import P, cases, digest, dump, request_for, server


def summarize_prompt(text, old_command, expected):
    calls = re.findall(r"<tool_call>\s*(.*?)\s*</tool_call>", text, re.S)
    blocks = re.findall(r"<tool_response>\s*(.*?)\s*</tool_response>", text, re.S)
    historical = []
    for group in calls:
        try:
            old = json.loads(group)
        except ValueError:
            # Tool instructions may contain placeholder pseudo-JSON.
            continue
        if isinstance(old, dict) and old.get("name") == "bash":
            historical.append(old.get("arguments"))
    return {"rendered_history_has_argument_object": any(
                isinstance(arg, dict) and arg.get("command") == old_command for arg in historical),
            "denial_inside_tool_response": any(x.strip() == expected.strip() for x in blocks),
            "prompt_sha256": hashlib.sha256(text.encode()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary",type=Path,help="pinned linked parser probe executable")
    args=parser.parse_args()
    case=next(row for row in cases() if row["case"]=="Design-mini-005-ls")
    out=[]
    for key in ("qwen4","coder3"):
        body=request_for(case,"specific",key)
        expected=body["messages"][case["location"]]["content"]
        setup=P.parent/"setup"
        _,_,filename,_,_=(setup/f"{key}-pin.tsv").read_text().strip().split("\t")
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8") as input_json:
            input_json.write(dump(body))
            input_json.flush()
            with server(key) as base:
                request=Request(base+"/apply-template",dump(body).encode(),{"Content-Type":"application/json"})
                with urlopen(request,timeout=35) as h:
                    render=json.load(h)["prompt"]
            raw=subprocess.check_output([str(args.binary.resolve()),str(setup/filename),input_json.name],
                                        text=True,timeout=60)
        answer=json.loads(raw)
        off=answer.pop("rendered_prompt")
        out.append({"model":key,"request_sha":digest(body),
                    "server":summarize_prompt(render,case["command"],expected),
                    "linked_probe_prompt_matches_server":render==off,
                    "linked_probe":answer})
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
