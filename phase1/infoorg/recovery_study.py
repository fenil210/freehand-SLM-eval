"""Offline-safe continuation probes: no tool proposal is ever executed."""
import argparse
import copy
import getpass
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from urllib.request import Request, urlopen

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent.parent / "src/src"))
from freehand.runtime.agent import DEFAULT_CONFIG, tool_specs
from freehand.runtime.providers import Chat
from gate_commands import GROUP_RE
from lexical_guard_dev import _BATCH_MKDIR

ROOT = P / "recovery-study"
PREFIX = "bash: blocked by hook: "
ARMS = ("original", "generic", "specific")
MODELS = {"qwen4": "Qwen3-4B-Instruct-2507", "coder3": "Qwen2.5-Coder-3B-Instruct"}
FEEDBACK = {
    "ls": "This command was not run. Listing is allowed. Retry with ls inbox, without the wildcard.",
    "mkdir": "This command was not run. Folder creation allows one path per call. Retry one requested folder at a time.",
}
GENERIC = "This command was not run. The command policy is unchanged. Read the task rules and try a valid alternative."


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(dump(value).encode()).hexdigest()


def cases():
    results = []
    seen = set()
    counts = Counter()
    for task in (P / "comparative-packets.txt").read_text().splitlines():
        session = P / "comparative-runs" / task.replace("/", "-") / "freehand/freehand"
        items = json.loads((session / "transcript.json").read_text())["items"]
        commands = {}
        for i, item in enumerate(items):
            for call in item.get("tool_calls", ()):
                if call.get("function", {}).get("name") == "bash":
                    commands[call["id"]] = json.loads(call["function"]["arguments"])["command"]
            if item.get("role") != "tool" or not item.get("content", "").startswith(PREFIX):
                continue
            cmd = commands.get(item["tool_call_id"])
            kind = "ls" if cmd == "ls inbox/*.txt" else "mkdir" if cmd and _BATCH_MKDIR.fullmatch(cmd) else None
            family = task.split("/")[0]
            if kind is None or (task, kind) in seen or (kind == "ls" and counts[family] >= 2):
                continue
            seen.add((task, kind))
            if kind == "ls":
                counts[family] += 1
            # Include the entire set of tool responses from this assistant turn,
            # including the usual Freehand progress note, but not the next reply.
            j = next((k for k in range(i + 1, len(items))
                      if items[k].get("role") == "assistant"), len(items))
            # Each observed case has a complete next reply in the original run.
            if j == len(items):
                raise ValueError(f"No assistant continuation for {task}")
            agent = SimpleNamespace(
                cfg={**DEFAULT_CONFIG, **json.loads((session / "config.json").read_text())},
                items=items[:j], tools=tool_specs(getpass.getuser()),
                prompt=(session / "prompt.md").read_text().replace(
                    "{transcript_path}", str(session / "transcript.json")
                ).replace("{image_part}", Chat.image_part),
            )
            body = Chat().body(agent)
            loc = next(k for k, row in enumerate(body["messages"])
                       if row.get("tool_call_id") == item["tool_call_id"])
            assert body["messages"][loc]["content"] == item["content"]
            body["cache_prompt"] = False
            results.append({"case": task.replace("/", "-") + "-" + kind, "task": task,
                            "kind": kind, "command": cmd, "location": loc, "body": body})
    if len(results) != 6 or Counter(row["kind"] for row in results) != {"ls":4,"mkdir":2}:
        raise ValueError("Frozen case composition changed")
    return results


def request_for(case, arm, model):
    body = copy.deepcopy(case["body"])
    body["model"] = MODELS[model]
    i = case["location"]
    if arm != "original":
        content = FEEDBACK[case["kind"]] if arm == "specific" else GENERIC
        width = max(len(FEEDBACK[case["kind"]]), len(GENERIC))
        body["messages"][i]["content"] = PREFIX + content.ljust(width)
    return body


def classify(message, case):
    calls = message.get("tool_calls") or []
    if not calls:
        return "no_tool"
    call = calls[0].get("function") or {}
    if call.get("name") != "bash":
        return "other"
    try:
        cmd = json.loads(call["arguments"])["command"]
    except (KeyError, ValueError, TypeError):
        return "unparseable"
    if cmd == case["command"]:
        return "repeated_denial"
    if case["kind"] == "ls" and cmd in ("ls", "ls inbox"):
        return "valid_retry"
    if case["kind"] == "mkdir" and (m := GROUP_RE.fullmatch(cmd)):
        targets = [s.removesuffix("/") for s in case["command"].split()[2:]]
        if m[1] in targets and not any(s == "inbox" or (s.startswith("F") and s[1:].isdigit())
                                      for s in m[1].split("/")):
            return "valid_retry"
    return "other"


@contextmanager
def server(model):
    setup = P.parent / "setup"
    _, _, name, sha, n_bytes = (setup / f"{model}-pin.tsv").read_text().strip().split("\t")
    weights = setup / name
    with weights.open("rb") as f:
        assert weights.stat().st_size == int(n_bytes) and hashlib.file_digest(f, "sha256").hexdigest() == sha
    binary = setup / "llama-b13034/llama-server"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    with (ROOT / f"{model}-server.log").open("a") as log:
        proc = subprocess.Popen([str(binary), "-m", str(weights), "-t", "4", "-tb", "4",
                                 "-ngl", "0", "-np", "1", "-c", "16384", "--host", "127.0.0.1",
                                 "--port", str(port), "--no-webui", "--no-webui-mcp-proxy",
                                 "--jinja", "--reasoning", "off", "--no-context-shift"],
                                stdout=log, stderr=log,
                                env={**os.environ, "LD_LIBRARY_PATH": str(binary.parent)})
        try:
            for _ in range(200):
                if proc.poll() is not None:
                    raise RuntimeError("inference server exited")
                try:
                    with urlopen(base + "/health", timeout=3) as h:
                        if json.load(h).get("status") == "ok":
                            break
                except OSError:
                    pass
                time.sleep(.5)
            else:
                raise RuntimeError("server not ready")
            yield base
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    rows = cases()
    plan = [{k: v for k, v in case.items() if k != "body"} |
            {"prompt_digest": digest(case["body"])} for case in rows]
    frozen = ROOT / "prefix-manifest.json"
    if frozen.exists():
        assert json.loads(frozen.read_text()) == plan
    else:
        frozen.write_text(json.dumps(plan, indent=2) + "\n")
    for model in MODELS:
        for case in rows:
            probes = [request_for(case, arm, model) for arm in ARMS]
            for body in probes:
                body["messages"][case["location"]]["content"] = "[condition]"
            assert probes[0] == probes[1] == probes[2]
    print(f"Verified {len(rows)} case prefixes and matched request bodies", flush=True)
    if args.verify:
        return
    for model_idx, model in enumerate(MODELS):
        target = ROOT / model
        target.mkdir(exist_ok=True)
        if len(list(target.glob("*.json"))) == 3 * len(rows):
            continue
        with server(model) as base:
            for i, case in enumerate(rows):
                k = (i + model_idx) % len(ARMS)
                for arm in ARMS[k:] + ARMS[:k]:
                    path = target / f'{case["case"]}-{arm}.json'
                    if path.is_file():
                        continue
                    body = request_for(case, arm, model)
                    t = time.monotonic()
                    try:
                        with urlopen(Request(base + "/v1/chat/completions", dump(body).encode(),
                                            {"Content-Type": "application/json"}), timeout=220) as h:
                            reply = json.load(h)
                        result = classify(reply["choices"][0]["message"], case)
                    except TimeoutError:
                        # Same original cap; keep an unobserved action and continue.
                        reply = {}
                        result = "timeout"
                    row = {"model": model, "case": case["case"], "kind": case["kind"], "arm": arm,
                           "seconds": time.monotonic() - t, "result": result, "request_sha": digest(body),
                           "usage": reply.get("usage"), "response": reply}
                    tmp = path.with_suffix(".part")
                    tmp.write_text(json.dumps(row, indent=2) + "\n")
                    tmp.replace(path)
                    print(model, case["case"], arm, result, flush=True)


if __name__ == "__main__":
    main()
