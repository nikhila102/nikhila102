import unittest

from reader import Image, SIZE, evaluate, np, read_cents, render, train


class ReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = train()

    def test_amounts_and_leading_zeros(self):
        for n in [0, 7, 12345, 67890, 99999]:
            image = render(n, np.random.default_rng(9), shift=0)
            self.assertEqual(read_cents(image, self.model), n)

    def test_displacement(self):
        for seed in range(5):
            image = render(31576, np.random.default_rng(seed), shift=3)
            self.assertEqual(read_cents(image, self.model), 31576)

    def test_bad_layout_or_blank(self):
        for size in [(100, 100), SIZE]:
            with self.assertRaises(ValueError):
                read_cents(Image.new("L", size, 255), self.model)

    def test_range(self):
        for n in (-1, 100000):
            with self.assertRaises(ValueError):
                render(n, np.random.default_rng(0))

    def test_reproducible_and_counts_errors(self):
        report = evaluate(np.zeros_like(self.model), 5)
        self.assertEqual(report, evaluate(np.zeros_like(self.model), 5))
        for row in report.values():
            self.assertEqual(row["exact"], 0)
            self.assertEqual(row["total_digits"], 25)
            self.assertEqual(len(row["first_errors"]), 3)
