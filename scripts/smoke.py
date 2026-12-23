#!/usr/bin/env python3
"""End-to-end check of step 2: one question must be visible as logs, metrics and a trace.

Queries the backends from inside the Compose network, so nothing extra is published.
Exit code 0 only if every check passes. Standard library only.
"""
import json
import subprocess
import sys
import time
import urllib.request

COMPOSE = ["docker", "compose", "-f", "compose.yml", "-f", "compose.lgtm.yml"]
DEADLINE_S = 120

INNER = """
import sys, urllib.parse as p, urllib.request as u
base, params = sys.argv[1], sys.argv[2]
print(u.urlopen(base + ("?" + params if params else ""), timeout=10).read().decode())
"""


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(
        f"http://localhost:8000{path}", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def get(url: str, params: dict | None = None) -> dict:
    from urllib.parse import urlencode
    out = subprocess.run(
        [*COMPOSE, "exec", "-T", "rag-api", "python3", "-c", INNER, url, urlencode(params or {})],
        capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def promql(query: str) -> list:
    return get("http://mimir:9009/prometheus/api/v1/query", {"query": query})["data"]["result"]


def main() -> int:
    print("ingest:", post("/ingest", {}))
    reply = post("/ask", {"question": "À quoi sert un exemplar ?"})
    trace_id = reply["trace_id"]
    print("ask   : sources", reply["sources"], "trace", trace_id)

    def log_line():
        q = f'{{service_name="rag-api"}} | trace_id="{trace_id}"'
        return get("http://loki:3100/loki/api/v1/query_range", {"query": q})["data"]["result"]

    def full_trace():
        services = json.dumps(get(f"http://tempo:3200/api/v2/traces/{trace_id}"))
        return "rag.generate" in services and '"litellm"' in services

    checks = {
        "logs    : rag-api line found in Loki by trace_id": log_line,
        "traces  : one trace spans rag-api AND litellm in Tempo": full_trace,
        "metrics : rag stage histogram in Mimir":
            lambda: promql('rag_stage_duration_seconds_count{stage="generate"}'),
        "metrics : LiteLLM token usage in Mimir":
            lambda: promql("gen_ai_client_token_usage_count or gen_ai_client_token_usage_token_count"),
        "metrics : every platform target is up":
            lambda: len(r := promql("up")) >= 6 and all(s["value"][1] == "1" for s in r),
    }
    start, pending = time.time(), dict(checks)
    while pending and time.time() - start < DEADLINE_S:
        for name, check in list(pending.items()):
            try:
                if check():
                    print(f"  OK   {name} ({time.time() - start:.0f}s)")
                    del pending[name]
            except (subprocess.CalledProcessError, KeyError, ValueError):
                pass  # not there yet
        if pending:
            time.sleep(5)
    for name in pending:
        print(f"  FAIL {name}")
    return 1 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
