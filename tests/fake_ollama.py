#!/usr/bin/env python3
"""Stand-in for Ollama: lets the whole stack run without a GPU or a model (CI, offline work).

Usage: python3 tests/fake_ollama.py      (listens on 11434, so stop the real Ollama first)
Embeddings are deterministic but meaningless: this tests plumbing, never answer quality.
"""
import hashlib
import json
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def vector(text: str) -> list[float]:
    rng = random.Random(hashlib.sha256(text.encode()).digest())
    return [rng.uniform(-1, 1) for _ in range(768)]


class Handler(BaseHTTPRequestHandler):
    def reply(self, body: dict) -> None:
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply({"models": []})

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        if self.path == "/api/embed":
            texts = [req["input"]] if isinstance(req["input"], str) else req["input"]
            self.reply({"model": req["model"], "embeddings": [vector(t) for t in texts],
                        "prompt_eval_count": 10})
        elif self.path == "/api/show":
            self.reply({"capabilities": ["completion", "thinking"], "model_info": {}, "template": ""})
        else:
            time.sleep(0.4)
            self.reply({"model": req["model"], "created_at": "2026-01-01T00:00:00Z", "done": True,
                        "done_reason": "stop", "message": {"role": "assistant", "content": "fake answer"},
                        "total_duration": 400_000_000, "prompt_eval_count": 120, "eval_count": 12})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 11434), Handler).serve_forever()
