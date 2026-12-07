"""Literal allowlist for benign hierarchy operations. No arbitrary shell."""
import re
from pathlib import Path

SEG=r"[A-Za-z0-9][A-Za-z0-9_-]{0,30}"
LEAF=fr"{SEG}/{SEG}"
RID=r"F[0-9]{3}\.txt"
TOKEN=fr"inbox/{RID}"
GROUP_RE=re.compile(fr"mkdir -p ({LEAF})")
LIST_RE=re.compile(fr"ls(?: (inbox|{LEAF}))?")
CAT_RE=re.compile(fr"cat (inbox/\*\.txt|{TOKEN}(?: {TOKEN}){{0,15}})")
MV_RE=re.compile(fr"mv ({TOKEN}(?: {TOKEN}){{0,35}}) ({LEAF})/?")
FOLDER_IDS=re.compile(r"F[0-9]+")
class Guard:
    def __init__(self,workspace,known):
        self.root=Path(workspace).resolve()
        self.known=set(known)
        self.denied=[]
    def path(self,rel):
        parts=rel.split("/")
        p=self.root.joinpath(*parts)
        if any(self.root.joinpath(*parts[:i]).is_symlink() for i in range(1,len(parts)+1)):return None
        return p
    def good_leaf(self,l):
        return not any(x=="inbox" or FOLDER_IDS.fullmatch(x) for x in l.split("/")) and self.path(l) is not None
    def good_tokens(self,text):
        a=text.split(" ")
        return len(a)==len(set(a)) and all(Path(x).stem in self.known and (p:=self.path(x)) is not None and p.is_file() for x in a)
    def check(self,cmd):
        if m:=LIST_RE.fullmatch(cmd):
            if not m[1] or m[1]=="inbox" or self.good_leaf(m[1]):return True
        if m:=CAT_RE.fullmatch(cmd):
            if m[1]=="inbox/*.txt":
                inbox=self.path("inbox")
                return (inbox is not None and inbox.is_dir() and bool(tuple(inbox.iterdir())) and
                        all(p.is_file() and not p.is_symlink() and p.suffix==".txt" and p.stem in self.known for p in inbox.iterdir()))
            if self.good_tokens(m[1]):return True
        if m:=GROUP_RE.fullmatch(cmd):
            return self.good_leaf(m[1])
        if m:=MV_RE.fullmatch(cmd):
            dest=self.path(m[2])
            return (self.good_leaf(m[2]) and dest.is_dir() and self.good_tokens(m[1]) and
                    all(not (dest/Path(x).name).exists() and not (dest/Path(x).name).is_symlink() for x in m[1].split(" ")))
        return False
    def hook(self,cmd):
        if self.check(cmd):return None
        self.denied.append(cmd)
        return "Only literal ls, cat of known inbox files, mkdir -p group/proposal, and mv of inbox originals into an existing group/proposal are permitted."
