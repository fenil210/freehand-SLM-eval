import tempfile
import unittest
from pathlib import Path
from gate_commands import Guard
from labeled_reads_dev import labeled_read


class LabelFiles(unittest.TestCase):
    def test_markers_and_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"inbox").mkdir()
            (p/"inbox/F001.txt").write_text("abc")
            (p/"inbox/F002.txt").write_text("def")
            guard=Guard(p,{"F001","F002"})
            raw="abcdef\n[exit 0, 0.1s]"
            actual=labeled_read(guard,"cat inbox/F001.txt inbox/F002.txt",raw)
            self.assertEqual(actual,"==> inbox/F001.txt <==\nabc\n==> inbox/F002.txt <==\ndef\n[exit 0, 0.1s]")
            for cmd in ("cat inbox/F001.txt","cat inbox/F001.txt; cat inbox/F002.txt","cat /etc/password"):
                self.assertEqual(labeled_read(guard,cmd,raw),raw)
            f=p/"inbox/F002.txt"
            f.unlink()
            f.symlink_to(p/"inbox/F001.txt")
            self.assertEqual(labeled_read(guard,"cat inbox/*.txt",raw),raw)

if __name__=="__main__":
    unittest.main()
