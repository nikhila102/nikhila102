import unittest

from grade import CANDIDATES, CASES, expected, grade


class EvaluationTests(unittest.TestCase):
    def test_repeated_borrower(self):
        self.assertEqual(list(grade(CANDIDATES["count_loans"])["failures"]), ["repeat"])

    def test_order_independent(self):
        for key in ("distinct", "subquery"):
            self.assertEqual(grade(CANDIDATES[key])["passed"], 5)

    def test_same_person_two_branches(self):
        self.assertEqual(expected(CASES["mixed"]), [("East", 1), ("West", 1)])

    def test_duplicate_results(self):
        sql = CANDIDATES["distinct"]
        self.assertEqual(grade(sql + " UNION ALL " + sql)["passed"], 2)

    def test_errors_are_failures_even_on_empty_data(self):
        for sql in ("SELECT missing FROM loans", "DELETE FROM loans"):
            self.assertIn("error", grade(sql)["failures"]["empty"])
