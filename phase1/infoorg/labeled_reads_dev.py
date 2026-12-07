"""Development-only file attribution for successful literal batch reads."""
import re

from gate_commands import CAT_RE, Guard
from comparative_freehand import Agent

_MAX_BYTES=30_000


def labeled_read(guard: Guard, command: str, result: str):
    """Return marked equivalent public evidence, or the original response."""
    match=CAT_RE.fullmatch(command)
    if not match or not guard.check(command):
        return result
    if match[1]=="inbox/*.txt":
        items=sorted(guard.path("inbox").glob("*.txt"))
    else:
        items=[guard.path(item) for item in match[1].split()]
    suffix=re.search(r"(\[exit 0, [\d.]+s\])\Z",result)
    if len(items)<2 or suffix is None or any(p is None for p in items):
        return result
    if sum(p.stat().st_size for p in items)>_MAX_BYTES:
        return result
    text="\n".join(f"==> inbox/{p.name} <==\n"+p.read_text(encoding="utf-8") for p in items)
    return text+"\n"+suffix[1]


class LabeledReadAgent(Agent):
    def tool_bash(self,args,k):
        result=super().tool_bash(args,k)
        return labeled_read(self.read_guard,str(args.get("command") or ""),result)
