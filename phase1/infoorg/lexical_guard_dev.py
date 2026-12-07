"""Development-only equivalence for harmless inbox listing spellings.

Allow no additional operations, shell punctuation, directories, or files.
The benchmark's original Guard is unchanged.
"""
import re

from gate_commands import Guard, LEAF, TOKEN


_EXPLICIT_LIST=re.compile(fr"ls ({TOKEN}(?: {TOKEN}){{0,79}})")


class LexicalGuard(Guard):
    def check(self,cmd):
        if super().check(cmd):
            return True
        if cmd=="ls inbox/":
            return self.path("inbox") is not None and self.path("inbox").is_dir()
        if cmd=="ls inbox/*.txt":
            return super().check("cat inbox/*.txt")
        matched=_EXPLICIT_LIST.fullmatch(cmd)
        return bool(matched and self.good_tokens(matched[1]))


# Separate development arm; it leaves listing policy frozen.
_BATCH_MKDIR=re.compile(fr"mkdir -p ({LEAF}/?(?: {LEAF}/?){{1,7}})")


class FolderBatchGuard(Guard):
    def check(self,cmd):
        if super().check(cmd):
            return True
        hit=_BATCH_MKDIR.fullmatch(cmd)
        if not hit:
            return False
        targets=[t.removesuffix("/") for t in hit[1].split()]
        return len(set(targets))==len(targets) and all(self.good_leaf(t) for t in targets)
