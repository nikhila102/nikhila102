import unittest

from simulate import simulate, workload


class SchedulingTests(unittest.TestCase):
    def test_single_worker_queue(self):
        result = simulate([(0, 5), (1, 5)], 1, 0, 10)
        self.assertEqual(result["p95_ms"], 19)
        self.assertEqual(result["over_target"], 1)
        self.assertEqual(result["requests_per_second"], 100)

    def test_full_batch_dispatches_early(self):
        result = simulate([(2, 4), (4, 8)], 2, 10)
        self.assertEqual(result["trace"][0]["start"], 4)
        self.assertEqual(result["padded_tokens"], 4)
        self.assertAlmostEqual(result["p95_ms"], 15.64)

    def test_deadline_is_inclusive(self):
        trace = simulate([(0, 5), (10, 5), (11, 1)], 4, 10)["trace"]
        self.assertEqual([b["size"] for b in trace], [2, 1])
        self.assertEqual(trace[1]["start"], 21)

    def test_busy_worker_does_not_restart_window(self):
        trace = simulate([(0, 50), (4, 1), (5, 1)], 2, 2)["trace"]
        self.assertEqual(trace[1]["start"], 57)
        self.assertEqual(trace[1]["size"], 2)

    def test_replay_and_conservation(self):
        rows = workload(17)
        report = simulate(rows, 8, 10)
        self.assertEqual(report, simulate(workload(17), 8, 10))
        self.assertEqual(sum(b["size"] for b in report["trace"]), len(rows))

    def test_invalid_requests(self):
        for rows in ([], [(2, 1), (1, 1)], [(0, 0)], [(0, True)]):
            with self.assertRaises(ValueError):
                simulate(rows, 2, 5)
