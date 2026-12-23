"""python -m unittest discover tests"""
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from lm_cases import check, load  # noqa: E402

VOCAB = {re.sub(r"\d+$", "", g).lower() for g in (REPO / "tools/vocab_glosses_v0.txt").read_text().split()}


class Cases(unittest.TestCase):
    def test_well_formed(self):
        cases = load(None)
        signs = [tuple(c["signs"]) for c in cases]
        self.assertEqual(len(signs), len(set(signs)))
        for c in cases:
            with self.subTest(" ".join(c["signs"])):
                self.assertLessEqual(set(c["signs"]), VOCAB)
                self.assertIn(c["split"], ("example", "test", "counter"))
                self.assertEqual(bool(c["good"]), c["kind"] != "unclear")
                self.assertTrue(c["wrong"])

    def test_good_passes_and_wrong_fails(self):
        for c in load(None):
            for s in c["good"] or ["?"]:
                with self.subTest(s):
                    self.assertEqual(check(c, s), [])
            for s in c["wrong"]:
                with self.subTest(s):
                    self.assertNotEqual(check(c, s), [])


if __name__ == "__main__":
    unittest.main()
