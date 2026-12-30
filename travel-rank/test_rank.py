import unittest
from rank import Ranker, evaluate, sessions


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.model = Ranker(["AAB", "CD", "CE", "CF"])

    def test_unique_sessions(self):
        self.assertEqual(self.model.similarity("A", "B"), 1)

    def test_personalization(self):
        self.assertEqual(self.model.recommend("A", k=1), ["B"])
        self.assertEqual(self.model.recommend("A", False, 1), ["C"])

    def test_unknown_history(self):
        self.assertEqual(self.model.recommend("?"), ["C", "A", "B"])

    def test_excludes_seen(self):
        self.assertEqual(self.model.recommend("ABCDEF"), [])

    def test_hidden_target_and_miss(self):
        self.assertEqual(evaluate(self.model, ["AB", "AZ"], True),
                         {"top1": 1, "top3": 1, "sessions": 2})

    def test_reproducible(self):
        self.assertEqual(list(sessions(20, 1)), list(sessions(20, 1)))
