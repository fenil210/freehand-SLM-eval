"""Guard the published result scope and ensure aggregates agree with task data."""

import json
from pathlib import Path
from statistics import mean
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read_results(filename):
    return json.loads((ROOT / "results" / filename).read_text(encoding="utf-8"))


class PublishedResults(unittest.TestCase):
    def test_heldout_scores_and_coverage_match_packet_records(self):
        report = read_results("comparative-summary.json")
        packets = report["packets"]
        frozen = (ROOT / "phase1/infoorg/comparative-packets.txt").read_text().splitlines()
        input_counts = {
            row["task"]: row["record_count"]
            for row in read_results("comparative-packet-inputs.json")
        }
        metrics = report["summary"]["All"]["arm_totals"]

        self.assertEqual([row["task"] for row in packets], frozen)
        self.assertEqual(set(input_counts), set(frozen))
        self.assertEqual(len(frozen), 19)
        self.assertEqual(sum(input_counts.values()), 839)
        self.assertEqual(
            set(metrics), {"freehand", "react", "direct", "silhouette", "fixed_cut"}
        )

        placements = {name: 0 for name in metrics}
        for row in packets:
            self.assertEqual(set(row["arms"]), set(metrics))
            self.assertEqual(row["incomplete"], [])
            for name, arm in row["arms"].items():
                n = input_counts[row["task"]]
                self.assertTrue(arm["valid"])
                self.assertEqual(arm["integrity_problems"], [])
                self.assertIn(arm["unplaced"], range(n + 1))
                placements[name] += n - arm["unplaced"]
            self.assertGreater(
                row["arms"]["silhouette"]["score"],
                max(a["score"] for name, a in row["arms"].items() if name != "silhouette"),
            )
        self.assertEqual(
            placements, {"freehand": 0, "react": 236, "direct": 839,
                         "silhouette": 839, "fixed_cut": 839}
        )

        for name, fields in metrics.items():
            self.assertEqual(fields["n"], len(packets))
            self.assertAlmostEqual(fields["score"], mean(p["arms"][name]["score"] for p in packets))

    def test_development_is_separate_and_exposure_is_not_imputed(self):
        rows = read_results("batching-dev-summary.json")
        grid = {(row["task"], row["arm"]): row for row in rows}
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(grid), len(rows))
        for task in ("Design/mini-001", "Recap/mini-001"):
            for arm in ("batch", "batch_labels"):
                row = grid[task, arm]
                self.assertEqual(row["placed"], 0)
                self.assertEqual(row["score"], 0)
        self.assertEqual(grid["Design/mini-001", "batch_labels"]["distinct_labeled_ids"], 36)
        self.assertEqual(grid["Recap/mini-001", "batch_labels"]["distinct_labeled_ids"], 0)
