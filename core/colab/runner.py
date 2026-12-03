"""One Cloud Run job, in two stages; no network listener or model API."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote, urlencode
from urllib.request import Request, ProxyHandler, build_opener, HTTPRedirectHandler

REPO = "https://github.com/Leoncheng7758/LeonAgent.git"
BASE_SHA = "089d1d41a7db5a1e1d342ee63df3437792167f13"
TARGET = "colab-smoke.txt"
MODEL = "qwen2.5-coder:7b"
TASK = "Create colab-smoke.txt with content exactly OK. Return only the required JSON object."
MAX = 2 << 20
PRODUCTS = ("request.json", "proposal.json", "result.json", "changes.patch", "test.log")


def wire(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def make_request(job, commit):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", job):
        raise ValueError("invalid job ID")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("expected full Git SHA")
    return dict(schema=1, job=job, commit=commit, repo=REPO, model=MODEL, task=TASK,
                allowed_files=[{"path": TARGET, "content": ""}])


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GCS:
    def __init__(self, bucket, job):
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", bucket):
            raise ValueError("invalid Cloud Storage bucket")
        self.bucket, self.job = bucket, job
        self.http = build_opener(ProxyHandler({}), NoRedirect())
        req = Request("http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token",
                      headers={"Metadata-Flavor": "Google"})
        with self.http.open(req, timeout=10) as response:
            self.token = json.loads(response.read(16384))["access_token"]

    def key(self, name):
        if name not in PRODUCTS:
            raise ValueError("unknown object")
        return f"leonagent/{self.job}/{name}"

    def get(self, name):
        uri = f"https://storage.googleapis.com/storage/v1/b/{self.bucket}/o/{quote(self.key(name), safe='')}?alt=media"
        req = Request(uri, headers={"Authorization": f"Bearer {self.token}"})
        with self.http.open(req, timeout=30) as response:
            data = response.read(MAX + 1)
        if len(data) > MAX:
            raise ValueError("input object too large")
        return data

    def put(self, name, data):
        if len(data) > MAX:
            raise ValueError("output object too large")
        query = urlencode(dict(uploadType="media", name=self.key(name), ifGenerationMatch=0))
        uri = f"https://storage.googleapis.com/upload/storage/v1/b/{self.bucket}/o?{query}"
        req = Request(uri, data=data, method="POST", headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": "application/octet-stream"})
        with self.http.open(req, timeout=30) as response:
            response.read(8192)


class Local:
    def __init__(self, directory):
        self.directory = directory

    def get(self, name):
        with (self.directory / name).open("rb") as f:
            data = f.read(MAX + 1)
        if len(data) > MAX:
            raise ValueError("input object too large")
        return data

    def put(self, name, data):
        with (self.directory / name).open("xb") as f:
            f.write(data)


def apply(store, request, binary):
    raw = store.get("request.json")
    if json.loads(raw) != request:
        raise ValueError("request does not match this job and commit")
    envelope = json.loads(store.get("proposal.json"))
    if set(envelope) != {"schema", "request_sha256", "model", "proposal"} or (
            envelope["schema"] != 1 or envelope["request_sha256"] != hashlib.sha256(raw).hexdigest()
            or envelope["model"] != MODEL):
        raise ValueError("proposal does not correspond to the exact pinned request")
    p = envelope["proposal"]
    if not isinstance(p, dict) or set(p) != {"files"} or not isinstance(p["files"], list) or len(p["files"]) != 1:
        raise ValueError("expected one file")
    item = p["files"][0]
    if not isinstance(item, dict) or set(item) != {"path", "content"} or item["path"] != TARGET:
        raise ValueError("proposal contains an unauthorized path")
    content = item["content"]
    if not isinstance(content, str) or len(content.encode()) > 4096 or "\x00" in content:
        raise ValueError("invalid smoke file")
    with tempfile.TemporaryDirectory(prefix="leon-colab-") as scratch:
        root = Path(scratch)
        proposal = root / "proposal.json"
        proposal.write_bytes(wire(p))
        output = root / "result"
        command = [
            binary, "-repo", REPO, "-commit", request["commit"],
            "-file", TARGET, "-mock", str(proposal), "-out", str(output), "-timeout", "2m",
            "--", "sh", "-c", 'git diff --check && test "$(cat colab-smoke.txt)" = OK',
        ]
        run = subprocess.run(command, timeout=135, check=False)
        for name in ("changes.patch", "test.log", "result.json"):
            artifact = output / name
            if artifact.is_file():
                data = artifact.read_bytes()
                if name == "result.json":
                    result = json.loads(data)
                    result["model"] = MODEL
                    result["provider"] = "colab-imported"
                    data = wire(result)
                    print(data.decode(), flush=True)
                store.put(name, data)
        return run.returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", type=Path)
    parser.add_argument("--binary", default="/usr/local/bin/leonagent-core")
    args = parser.parse_args()
    stage = os.environ.get("LEON_STAGE", "prepare")
    if stage not in {"prepare", "apply"}:
        raise ValueError("invalid stage")
    req = make_request(os.environ["LEON_JOB"], os.environ.get("LEON_COMMIT", BASE_SHA))
    store = Local(args.local) if args.local is not None else GCS(os.environ["LEON_BUCKET"], req["job"])
    if stage == "prepare":
        store.put("request.json", wire(req))
        print(f"Prepared {req['job']} at {req['commit']}")
        return 0
    return apply(store, req, args.binary)


if __name__ == "__main__":
    raise SystemExit(main())
