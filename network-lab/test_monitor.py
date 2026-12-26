import unittest
from unittest.mock import patch

from monitor import benchmark, evaluate, fit


class MonitorTests(unittest.TestCase):
    def test_peak_is_normal_only_at_peak(self):
        limits = fit(([30] * 23 + [60]) * 5)
        self.assertEqual((limits[0], limits[23]), (33, 63))

    def test_single_spike_does_not_raise_limit(self):
        self.assertEqual(fit([30] * 119 + [900])[23], 33)

    def test_incomplete_days(self):
        for n in (0, 23, 25):
            with self.assertRaises(ValueError):
                fit([20] * n)

    def test_strict_limit_and_day_wrap(self):
        rows = [(50, True), (51, False)] + [(20, False)] * 22 + [(51, True)]
        result = evaluate(rows, [50, 50] + [100] * 22)
        self.assertEqual([e["hour"] for e in result.pop("events")], [0, 1, 24])
        self.assertEqual(result, dict(detected=1, false_alarms=1, missed=1))

    def test_held_out_week_never_fitted(self):
        with patch("monitor.simulate", return_value=[(20, False)] * 504 + [(90, True)] * 168):
            for report in benchmark(details=True).values():
                self.assertEqual(report["detected"], 168)
                self.assertTrue(all(e["limit_ms"] == 23 for e in report["events"]))

    def test_repeatability(self):
        self.assertEqual(benchmark(7, True), benchmark(7, True))
