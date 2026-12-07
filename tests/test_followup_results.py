from collections import Counter
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "results/follow-up"


def load(name):
    return json.loads((ROOT / name).read_text())


class FollowupResults(unittest.TestCase):
    def test_recovery_and_unobserved_response(self):
        rows = load("recovery-replay.json")
        self.assertEqual(len(rows), 36)
        by_arm = Counter((r["model"],r["arm"],r["result"]) for r in rows)
        self.assertEqual(by_arm["qwen4","specific","valid_retry"],5)
        self.assertEqual(by_arm["qwen4","generic","timeout"],1)
        self.assertFalse(any("response" in r for r in rows))

    def test_live_retry_is_not_a_write(self):
        rows = load("live-recovery.json")
        self.assertEqual(len(rows),4)
        for r in rows:
            self.assertTrue(r["exposed"])
            self.assertEqual(r["score"], 0)
            self.assertEqual(r["successful_commands"].get("mv",0),0)
            self.assertEqual(r["valid_listing_retry"],r["arm"]=="specific")

    def test_simulated_and_parser_outcomes(self):
        rows = load("simulated-write-controls.json")
        self.assertEqual(len(rows),8)
        self.assertEqual(sum(r["exact_file_state"] for r in rows if r["arm"]=="typed"),2)
        self.assertEqual(sum(r["exact_file_state"] for r in rows if r["arm"]=="literal"),0)
        for row in load("template-audit.json"):
            self.assertTrue(row["linked_probe_prompt_matches_server"])
            self.assertEqual(row["parser_counts"],{"bare":0,"enveloped":1})
