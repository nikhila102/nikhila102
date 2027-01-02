import unittest
from audit import audit, distance, digits, tokens


class AuditTests(unittest.TestCase):
    def test_edits(self):
        for a, b in [([], ["a"]), (["a"], []), (["a"], ["b"])]:
            self.assertEqual(distance(a, b), 1)

    def test_normalization(self):
        self.assertEqual(tokens("Ticket, PLEASE!"), ["ticket", "please"])

    def test_digit_order_and_zeros(self):
        self.assertNotEqual(digits("01 23"), digits("1 23"))
        self.assertNotEqual(digits("01 23"), digits("23 01"))

    def test_weighting_and_hallucination(self):
        rows = [dict(id="a", reference="hi", transcript="hi 5"),
                dict(id="b", reference="one two three", transcript="one two three")]
        result = audit(rows)
        self.assertEqual(result["word_error_pct"], 25)
        self.assertEqual(result["digit_mismatches"], ["a"])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            audit([dict(id="x", reference="hi", transcript="")] * 2)

    def test_empty(self):
        with self.assertRaises(ValueError):
            audit([])
