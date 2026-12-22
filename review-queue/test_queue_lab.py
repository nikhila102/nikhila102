import unittest
from unittest.mock import patch

from queue_lab import Event, benchmark, evaluate, fit, select


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.rows = [Event(0, 1, (True,), True), Event(0, 0, (False,), False),
                     Event(1, 0, (False,), True)]

    def test_daily_limit_and_ties_ignore_labels(self):
        self.assertEqual(select(self.rows, lambda x: 0, 1), self.rows[1:])

    def test_known_counts(self):
        self.assertEqual(evaluate(self.rows, sum, 1),
                         dict(reviewed=2, caught=2, missed=0, false_alarms=0,
                              precision=1, recall=1))

    def test_no_positive_labels(self):
        self.assertIsNone(evaluate(self.rows[1:2], sum, 1)["recall"])

    def test_smoothed_unseen_combinations(self):
        score = fit(self.rows[:2])
        self.assertGreater(score((True,)), score((False,)))

    def test_reject_zero(self):
        with self.assertRaises(ValueError):
            select(self.rows, sum, 0)

    def test_temporal_split(self):
        with patch("queue_lab.fit", wraps=fit) as train:
            result = benchmark()
        train.assert_called_once()
        self.assertEqual({e.day for e in train.call_args.args[0]}, set(range(20)))
        for period in result.values():
            self.assertEqual([row["reviewed"] for row in period.values()], [50, 50])
        self.assertEqual(result, benchmark())
