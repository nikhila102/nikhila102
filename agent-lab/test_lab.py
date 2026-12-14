import json
import subprocess
import sys
import unittest
from pathlib import Path

from lab import CASES, TRAIN, Router, evaluate, simulate, tokens


class LabTests(unittest.TestCase):
    def setUp(self):
        self.model = Router(TRAIN)

    def test_separate_examples(self):
        trained = {tuple(tokens(s)) for group in TRAIN.values() for s in group}
        self.assertFalse(trained.intersection(tuple(tokens(r[0])) for r in CASES))

    def test_unknown_and_tie_abstain(self):
        self.assertEqual(self.model.predict("xyz"), "review")
        self.assertEqual(Router({"track": ["a"], "cancel": ["a"]}).predict("a"), "review")

    def test_confirmation_must_be_boolean_true(self):
        for flag in (False, None, 1, "true"):
            self.assertEqual(simulate(self.model, "cancel", "A", flag)["action"], "review")
        self.assertEqual(simulate(self.model, "cancel", "A", True)["action"], "cancel")

    def test_order_state(self):
        for order in ("B", "Z"):
            self.assertEqual(simulate(self.model, "cancel", order, True)["action"], "review")
        self.assertEqual(simulate(self.model, "track", "B")["trace"],
                         ["predict:track", "lookup:B", "track"])

    def test_conflicting_confirmation(self):
        for text in ("DON'T cancel", "never cancel", "don’t cancel my order"):
            self.assertEqual(simulate(self.model, text, "A", True)["reason"], "possible_negation")

    def test_metrics_count_missed_actions(self):
        report = evaluate(self.model, [("cancel", "A", False, "cancel"),
                                       ("cancel", "B", True, "review")])
        self.assertEqual(report["metrics"]["baseline"]["false_cancellations"], 1)
        self.assertEqual(report["metrics"]["guarded"]["missed_actions"], 1)

    def test_cli(self):
        output = subprocess.check_output([sys.executable, str(Path(__file__).with_name("lab.py"))])
        report = json.loads(output)
        self.assertEqual(report, evaluate(self.model))
        for row in report["cases"]:
            self.assertEqual(row["expected"], row["guarded"]["action"], row["text"])
