import tempfile
import unittest
from pathlib import Path
from comparative_freehand import Agent
from native_header_guard_dev import NativeHeaderGuard


class HeaderGuard(unittest.TestCase):
    def test_dispatch_retains_exact_file_attribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); root=p/"workspace"
            (root/"inbox").mkdir(parents=True)
            a=root/"inbox/F001.txt"; b=root/"inbox/F002.txt"
            a.write_text("abc"); b.write_text("def")
            cmd="tail -n +1 -v -- inbox/F001.txt inbox/F002.txt"
            g=NativeHeaderGuard(root,{"F001","F002"})
            self.assertTrue(g.check(cmd))
            for rejected in (
                cmd+"; ls",
                cmd+" | head",
                "tail -n +1 -v -- /etc/passwd inbox/F001.txt",
                "tail -n +1 -v -- inbox/F001.txt inbox/F001.txt",
                "tail -n +1 -v -- inbox/F001.txt inbox/F999.txt",
                "tail -n +1 -v -- inbox/*.txt",
            ):
                self.assertFalse(g.check(rejected),rejected)
            agent=Agent(p/"session")
            agent.cfg={"workdir":str(root),"tool_output_max_chars":50000}
            agent.pre_bash_hook=g.hook
            r=agent.tool_bash({"command":cmd,"timeout_s":3},1)
            self.assertIn("==> inbox/F001.txt <==\nabc",r)
            self.assertIn("==> inbox/F002.txt <==\ndef",r)
            self.assertIn("[exit 0,",r)
            b.write_bytes(b"x"*30_001)
            self.assertFalse(g.check(cmd))
            b.unlink(); b.symlink_to(a)
            self.assertFalse(g.check(cmd))


if __name__=="__main__":
    unittest.main()
