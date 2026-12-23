import json
import unittest

from dashboard import render
from queue_lab import benchmark


class DashboardTests(unittest.TestCase):
    def test_all_options_match_cli(self):
        page = render(17)
        data = json.loads(page.split("const data = ")[1].split(";")[0])
        self.assertEqual(set(data), {"5", "10", "15", "20", "30", "50"})
        for n, result in data.items():
            self.assertEqual(result, benchmark(17, int(n)))

    def test_reproducible(self):
        self.assertEqual(render(), render(42))
        self.assertNotEqual(render(), render(7))
