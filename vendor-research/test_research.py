import unittest

from research import DOCS, compare


class ResearchTests(unittest.TestCase):
    def test_conflict_retains_both_quotes(self):
        result = compare("Monthly subscription price")["vendors"]["Birch"]
        self.assertEqual(result["status"], "conflict")
        self.assertIsNone(result["value"])
        self.assertEqual([(e["source"], e["quote"]) for e in result["evidence"]],
                         [(s, q) for s, _, q in DOCS if s in ("B2", "B3")])

    def test_backup_is_not_cloud(self):
        report = compare("cloud storage capacity")
        self.assertEqual(report["candidates"], ["A1", "B1", "C2"])
        self.assertEqual(report["vendors"]["Cedar"]["status"], "missing")
        self.assertEqual(report["vendors"]["Aster"]["value"], "200 GB")

    def test_ambiguous_or_unknown(self):
        for query in ("storage", "uptime", "annual subscription price"):
            self.assertTrue(all(v["status"] == "missing"
                                for v in compare(query)["vendors"].values()))

    def test_agreement(self):
        docs = DOCS + [("A3", "Aster", DOCS[0][2])]
        result = compare("CAPACITY cloud storage", docs)["vendors"]["Aster"]
        self.assertEqual(result["status"], "matched")
        self.assertEqual(len(result["evidence"]), 2)

    def test_input_order(self):
        self.assertEqual(compare("monthly subscription price"),
                         compare("monthly subscription price", DOCS[::-1]))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            compare("...")
        with self.assertRaises(ValueError):
            compare("storage", DOCS * 2)
