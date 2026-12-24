import json
import unittest
from pathlib import Path

from grader import grade, fee


def sample(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_text())


class GraderTests(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual([fee(s, False, True) for s in (4999, 5000)], [800, 300])
        self.assertEqual(fee(0, True, True), 300)

    def test_incomplete(self):
        self.assertEqual(grade(sample("basic"))["missed"],
                         ["early_waiver", "free_express_for_members",
                          "missing_standard_on_express", "strict_threshold"])

    def test_complete(self):
        self.assertEqual(grade(sample("focused"))["score"], "6/6")

    def test_wrong_answer_cannot_detect(self):
        row = dict(sample("focused")[0], expected=0)
        self.assertEqual(grade([row])["score"], "0/6")
        self.assertEqual(grade([row])["wrong_answers"], [{"case": 1, "correct": 800}])

    def test_duplicates(self):
        self.assertEqual(grade(sample("focused") * 2), grade(sample("focused")))

    def test_invalid(self):
        row = sample("basic")[0]
        for bad in ([], [row] * 31, [dict(row, subtotal=True)], [dict(row, member=1)],
                    [dict(row, subtotal=-1)], [dict(row, extra=1)], ["code"]):
            with self.assertRaises(ValueError):
                grade(bad)
