import contextlib
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch

import leoncode as lc


class TestCode(unittest.TestCase):
    def setUp(self):
        out = tempfile.TemporaryDirectory()
        self.addCleanup(out.cleanup)
        self.repo = Path(out.name)
        self.db = self.repo.parent / (self.repo.name + "-jobs.sqlite3")
        self.addCleanup(lambda: self.db.unlink(missing_ok=True))
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.test")
        (self.repo / "sample.py").write_text("x = 1\n")
        (self.repo / "link.py").symlink_to("sample.py")
        self.git("add", "sample.py", "link.py")
        self.git("commit", "-qm", "base")
        self.commit = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/main", self.commit)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def submit(self, require_gpu=False, file="sample.py"):
        return lc.submit(self.db, self.repo, self.commit, file,
                         "change x to 2", "preserve assignment", require_gpu=require_gpu)

    def stub(self, gpu=True, replacement="x = 2\n", done=True):
        def rpc(method, path, payload=None):
            if path == "/api/ps":
                return {"models": [{"name": lc.MODEL, "size": 100, "size_vram": 100 if gpu else 0}]}
            if path == "/api/generate":
                return {"done": True}
            self.assertEqual(payload["model"], lc.MODEL)
            self.assertEqual(payload["format"], lc.SCHEMA)
            self.assertEqual(json.loads(payload["messages"][1]["content"])["source"], "x = 1\n")
            self.assertNotIn("tools", payload)
            return {"done": done, "message": {"content":
                json.dumps({"replacement": replacement, "summary": "Adjusted x"})}}
        return rpc

    def test_commit_not_working_tree_and_patch_applies(self):
        (self.repo / "sample.py").write_text("x = 9\n")
        uid = self.submit()
        self.assertEqual(lc.get(self.db, uid)["status"], "queued")
        job = lc.next_job(self.db, uid, self.stub())
        self.assertEqual(job["status"], "ready_for_review")
        self.assertEqual(job["result"]["checks"], {"project_tests": "not_run", "python_syntax": "passed"})
        self.assertEqual((self.repo / "sample.py").read_text(), "x = 9\n")
        self.assertIn("-x = 1\n+x = 2", job["result"]["patch"])
        (self.repo / "sample.py").write_text("x = 1\n")
        subprocess.run(["git", "-C", str(self.repo), "apply", "--check", "-"],
                       input=job["result"]["patch"], text=True, check=True)
        self.assertIsNone(lc.next_job(self.db, uid, self.stub()))

    def test_symlink_and_unpushed_reject(self):
        with self.assertRaisesRegex(lc.JobError, "regular text"):
            self.submit(file="link.py")
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        with self.assertRaisesRegex(lc.JobError, "remote-tracking"):
            self.submit()

    def test_gpu_policy_prevents_request_on_cpu(self):
        uid = self.submit(require_gpu=True)
        seen = []
        def rpc(method, path, payload=None):
            seen.append(path)
            return self.stub(gpu=False)(method, path, payload)
        result = lc.next_job(self.db, uid, rpc)
        self.assertEqual(result["status"], "failed")
        self.assertIn("stopped before", result["result"]["error"])
        self.assertEqual(seen, ["/api/generate", "/api/ps"])

    def test_gpu_policy_accepts_reported_full_residency(self):
        result = lc.next_job(self.db, self.submit(True), self.stub())
        self.assertEqual(result["result"]["gpu"]["mode"], "full_gpu")

    def test_failed_patch_stays_queryable(self):
        uid = self.submit()
        res = lc.next_job(self.db, uid, self.stub(replacement="if\n"))
        self.assertEqual(res["status"], "failed")
        self.assertIn("does not compile", lc.get(self.db, uid)["result"]["error"])

    def test_incomplete_reply_fails(self):
        result = lc.next_job(self.db, self.submit(), self.stub(done=False))
        self.assertIn("incomplete", result["result"]["error"])

    def test_simulated_ollama_http(self):
        observed = []
        class Fake(BaseHTTPRequestHandler):
            def do_POST(self):
                observed.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                out = json.dumps({"done": True}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)
            def log_message(self, *args):
                pass
        real = http.client.HTTPConnection
        with HTTPServer(("127.0.0.1", 0), Fake) as server:
            th = threading.Thread(target=server.serve_forever, daemon=True)
            th.start()
            try:
                def factory(host, port, timeout):
                    self.assertEqual((host, port), ("127.0.0.1", 11434))
                    return real(host, server.server_port, timeout=timeout)
                with patch.object(lc.http.client, "HTTPConnection", side_effect=factory):
                    result = lc.ollama("POST", "/api/chat", {"model": lc.MODEL})
            finally:
                server.shutdown()
                th.join(5)
        self.assertEqual(result, {"done": True})
        self.assertEqual(observed, [("/api/chat", {"model": lc.MODEL})])


if __name__ == "__main__":
    unittest.main()
