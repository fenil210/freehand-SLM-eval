import unittest
from audit_inbox_credit import decompose


class Credit(unittest.TestCase):
    def test_default_inbox_pair(self):
        gold={"a":("team",),"b":("team",),"c":("other",)}
        out={"a":("inbox",),"b":("inbox",),"c":("misc","leaf")}
        counts,grade=decompose(out,gold)
        self.assertEqual(counts[0]["inbox_pair"],1)
        self.assertEqual(counts[0]["placed_pair"],0)
        self.assertGreater(grade["structure_score"],0)

    def test_everything_unfiled_resolves_nothing(self):
        gold={"a":("team",),"b":("team",),"c":("other",)}
        counts,grade=decompose(dict.fromkeys(gold,("inbox",)),gold)
        self.assertEqual(sum(counts[0].values()),0)
        self.assertEqual(grade["structure_score"],0)


if __name__=="__main__":
    unittest.main()
