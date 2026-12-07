"""Development-only bounded GNU tail view with native filename headers."""
import re
from gate_commands import Guard, TOKEN

HEADER_READ=re.compile(fr"tail -n \+1 -v -- ({TOKEN}(?: {TOKEN}){{1,7}})")
MAX_BYTES=30_000


class NativeHeaderGuard(Guard):
    def check(self, cmd):
        if super().check(cmd):
            return True
        match=HEADER_READ.fullmatch(cmd)
        if not match or not self.good_tokens(match[1]):
            return False
        paths=[self.path(x) for x in match[1].split()]
        return all(p is not None for p in paths) and sum(p.stat().st_size for p in paths)<=MAX_BYTES
