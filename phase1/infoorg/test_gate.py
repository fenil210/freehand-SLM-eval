import tempfile, unittest
from pathlib import Path
from gate_commands import Guard
class Allowlist(unittest.TestCase):
 def test_paths(self):
  with tempfile.TemporaryDirectory() as s:
   p=Path(s);(p/"inbox").mkdir();(p/"inbox/F001.txt").write_text("record")
   (p/"topic/proposal").mkdir(parents=True)
   g=Guard(p,{"F001"})
   for cmd in ("ls","ls inbox","cat inbox/F001.txt","cat inbox/*.txt","mkdir -p topic/two","mv inbox/F001.txt topic/proposal/"):
    self.assertTrue(g.check(cmd),cmd)
   for cmd in ("cat ../../secret","cat inbox/F001.txt; ls","cat $(ls)","ls\necho bad","mkdir -p ..","mkdir -p inbox/evil",
               "mkdir -p topic/F001","mv inbox/F001.txt topic/two","mv inbox/F001.txt topic/proposal/../../",
               "mv inbox/F001.txt inbox/F001.txt topic/proposal","curl https://example.com","python -c 'print(1)'"):
    self.assertFalse(g.check(cmd),cmd)
   (p/"inbox/F002.txt").symlink_to(p/"inbox/F001.txt")
   self.assertFalse(g.check("cat inbox/*.txt"))
   (p/"topic/proposal/F001.txt").symlink_to(p/"missing")
   self.assertFalse(g.check("mv inbox/F001.txt topic/proposal"))
if __name__=="__main__":unittest.main(verbosity=2)
