import json
import subprocess
import sys
import unittest

from evaluate import ROOT, evaluate, load, unique


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.good = dict(old=["30s", "r1"], new=["60s", "r3"],
                         retry=["2", "r2"], location=None, quota=None, future=None)

    def test_alternative_sources(self):
        for source in ("r2", "r3"):
            self.good["new"][1] = source
            self.assertEqual(evaluate(self.good)["passed"], 6)

    def test_correct_value_stale_evidence(self):
        self.good["retry"][1] = "r1"
        self.assertEqual(evaluate(self.good)["counts"]["wrong_citation"], 1)

    def test_conflict_and_no_evidence(self):
        rows = evaluate(load(ROOT / "answers.json"))["cases"]
        for key, state in [("location", "conflict"), ("quota", "missing")]:
            self.assertEqual(rows[key]["state"], state)
            self.assertEqual(rows[key]["outcome"], "unjustified_answer")

    def test_silence_is_not_always_correct(self):
        report = evaluate(dict.fromkeys(self.good))
        self.assertEqual(report["counts"], {"missed": 3, "correct_abstention": 3})

    def test_invalid_predictions(self):
        for bad in [{}, dict(self.good, extra=None), dict(self.good, retry=[2, "r2"])]:
            with self.assertRaises(ValueError):
                evaluate(bad)
        with self.assertRaises(ValueError):
            json.loads('{"id":null,"id":null}', object_pairs_hook=unique)

    def test_strict_cli(self):
        run = subprocess.run([sys.executable, ROOT / "evaluate.py", "--strict"],
                             capture_output=True)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout)["passed"], 2)
