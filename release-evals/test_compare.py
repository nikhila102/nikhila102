import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from compare import ROOT, checked, dashboard, load
from run_local import run


class ComparisonTests(unittest.TestCase):
    def test_equal_scores_hide_changes(self):
        page = dashboard([])
        self.assertIn("2/6 → 2/6", page)
        self.assertIn("1 improved · 1 regressed", page)
        self.assertIn("Synthetic demo", page)

    def test_runner_format_and_escaping(self):
        answers = load(ROOT / "answers.json")
        answers["old"] = ["<script>", "r1"]
        with patch("run_local.HTTPConnection") as connection:
            response = connection.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = json.dumps(dict(done=True, response=json.dumps(answers)))
            result = run("<script>")
        result["report"]["passed"] = 6
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "run.json"
            path.write_text(json.dumps(result))
            page = dashboard([path, path])
        self.assertIn("1/6 → 1/6", page)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_stale_prompt(self):
        with self.assertRaisesRegex(ValueError, "prompt"):
            checked(dict(prompt_sha256="stale"))

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out.html"
            path.write_text("keep")
            result = subprocess.run([sys.executable, ROOT / "compare.py", "--output", path],
                                    capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(path.read_text(), "keep")
