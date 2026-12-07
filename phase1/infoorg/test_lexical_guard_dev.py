import tempfile
import unittest
from pathlib import Path

from gate_commands import Guard
from lexical_guard_dev import FolderBatchGuard, LexicalGuard


class EquivalentListing(unittest.TestCase):
    def test_safe_listing_spelling_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"inbox").mkdir()
            (root/"inbox/F001.txt").write_text("record")
            stock=Guard(root,{"F001"})
            alias=LexicalGuard(root,{"F001"})
            for cmd in ("ls inbox/", "ls inbox/*.txt", "ls inbox/F001.txt"):
                self.assertFalse(stock.check(cmd),cmd)
                self.assertTrue(alias.check(cmd),cmd)
            for cmd in ("ls inbox -a","ls inbox/F999.txt","ls inbox/*.txt | head",
                        "ls inbox/F001.txt; ls","find inbox -type f","ls /etc",
                        "ls inbox/F001.txt inbox/F001.txt","ls inbox/../"):
                self.assertFalse(alias.check(cmd),cmd)
            (root/"inbox/F002.txt").symlink_to(root/"inbox/F001.txt")
            self.assertFalse(alias.check("ls inbox/*.txt"))
            self.assertEqual(stock.check("mkdir -p a/b"),alias.check("mkdir -p a/b"))

    def test_bounded_folder_batches_have_original_path_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"inbox").mkdir()
            stock=Guard(root,{"F001"})
            candidate=FolderBatchGuard(root,{"F001"})
            equivalent="mkdir -p meeting/overview meeting/decisions meeting/problems meeting/actions"
            self.assertFalse(stock.check(equivalent))
            self.assertTrue(candidate.check(equivalent))
            self.assertTrue(candidate.check("mkdir -p meeting/overview/ meeting/decisions/"))
            self.assertFalse(candidate.check("mkdir -p meeting/overview meeting/overview/"))
            for cmd in ("mkdir -p p/a p/a", "mkdir -p p/a inbox/b",
                        "mkdir -p p/a /var/x", "mkdir -p p/a ../b", "mkdir -p p/a p/b; ls", "ls inbox/"):
                self.assertFalse(candidate.check(cmd),cmd)
            (root/"link").symlink_to(root/"inbox")
            self.assertFalse(candidate.check("mkdir -p p/a link/b"))

if __name__=="__main__":
    unittest.main()
