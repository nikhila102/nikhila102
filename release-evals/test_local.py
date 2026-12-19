import json
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from evaluate import ROOT, load, evaluate


class LocalTests(unittest.TestCase):
    def invoke(self, payload, status=200):
        requests = []

        class Stub(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                requests.append((self.path, body))
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(payload).encode())

        with HTTPServer(("127.0.0.1", 0), Stub) as server:
            server.timeout = 4
            worker = threading.Thread(target=server.handle_request)
            worker.start()
            result = subprocess.run(
                [sys.executable, ROOT / "run_local.py", "fixture", "--port",
                 str(server.server_port)], capture_output=True, timeout=6)
            worker.join()
        path, body = requests[0]
        self.assertEqual(path, "/api/generate")
        self.assertFalse(body["stream"])
        self.assertEqual(body["format"], "json")
        self.assertIn('"questions"', body["prompt"])
        return result

    def test_replay(self):
        answers = load(ROOT / "answers.json")
        result = self.invoke(dict(done=True, response=json.dumps(answers)))
        self.assertEqual(result.returncode, 1)
        output = json.loads(result.stdout)
        self.assertEqual(output["report"], evaluate(answers))
        self.assertEqual(output["predictions"], answers)

    def test_success(self):
        answers = dict(old=["30s", "r1"], new=["60s", "r2"], retry=["2", "r2"],
                       location=None, quota=None, future=None)
        result = self.invoke(dict(done=True, response=json.dumps(answers)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["report"]["passed"], 6)

    def test_invalid_generation(self):
        for payload in [dict(done=False, response="{}"),
                        dict(done=True, response='{"a":1,"a":2}'),
                        dict(done=True, response="{}"),
                        dict(done=True, response="bad")]:
            result = self.invoke(payload)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)

    def test_server_failure(self):
        result = self.invoke({}, 503)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"503", result.stderr)
