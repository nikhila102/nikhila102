import json
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

from generate import evaluate, generate, request_for


RAW = Path(__file__).with_name("focused.json").read_text()


class GenerationTests(unittest.TestCase):
    def exchange(self, reply):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                requests.append((self.path, json.loads(body)))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            def log_message(self, *args):
                pass

        payload = request_for("fixture", 17)
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            server.timeout = 3
            worker = Thread(target=server.handle_request)
            worker.start()
            try:
                raw = generate(payload, server.server_port)
            finally:
                worker.join()
        self.assertEqual(requests, [("/api/generate", payload)])
        self.assertIn("exactly 3", payload["prompt"])
        self.assertEqual(payload["options"]["seed"], 17)
        return raw

    def test_http_to_grade(self):
        raw = self.exchange({"done": True, "response": RAW})
        self.assertEqual(evaluate(raw)["score"], "6/6")

    def test_truncation(self):
        with self.assertRaises(ValueError):
            self.exchange({"done": True, "done_reason": "length", "response": RAW})

    def test_budget_and_duplicates(self):
        rows = json.loads(RAW)
        for invalid in ("invalid", json.dumps(rows[:2]), json.dumps(rows[:1] * 3)):
            with self.assertRaises(ValueError):
                evaluate(invalid)

    def test_wrong_prediction(self):
        rows = json.loads(RAW)
        rows[0]["expected"] = 0
        self.assertEqual(evaluate(json.dumps(rows))["unique_correct"], 2)
