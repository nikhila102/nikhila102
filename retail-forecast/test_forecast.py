import unittest

from forecast import backtest, metrics, predict, simulate


class ForecastTests(unittest.TestCase):
    def test_future_sales_cannot_change_forecast(self):
        demand, promo = simulate(35)
        original = list(backtest(demand, promo, 21))
        demand[21:] = [999] * 14
        changed = list(backtest(demand, promo, 21))
        self.assertEqual([x[3] for x in original[:7]], [x[3] for x in changed[:7]])
        self.assertNotEqual(original[7][3], changed[7][3])

    def test_baseline_alignment_and_partial_week(self):
        rows = list(backtest(list(range(23)), [0]*23, 7))
        self.assertEqual([r[2] for r in rows], list(range(14)))

    def test_constant_series(self):
        self.assertEqual(predict([12]*14, [0]*21), [12]*7)

    def test_missing_calendar(self):
        with self.assertRaises(ValueError):
            predict([1]*7, [0]*13)

    def test_shortage_sign(self):
        self.assertEqual(metrics([-5, 3]), dict(mae=4, bias=-1, unmet=5, surplus=3))
