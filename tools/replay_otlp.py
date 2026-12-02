#!/usr/bin/env python3
"""Send an advanced scenario's OTLP traces and logs to a Collector (Part II, R7).

    python tools/replay_otlp.py I                       # to http://localhost:4318
    python tools/replay_otlp.py M --endpoint http://collector:4318
    python tools/replay_otlp.py I --shift-to-now        # move timestamps so data lands "now"

Uses only the standard library (OTLP/HTTP with JSON encoding).
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "advanced"


def shift(obj, delta_ns: int):
    if isinstance(obj, dict):
        return {k: (str(int(v) + delta_ns) if k.endswith("UnixNano") and isinstance(v, str) else shift(v, delta_ns)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [shift(x, delta_ns) for x in obj]
    return obj


def post(url: str, body: dict) -> int:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", help="I..P")
    ap.add_argument("--endpoint", default="http://localhost:4318")
    ap.add_argument("--shift-to-now", action="store_true")
    a = ap.parse_args()
    doc = json.loads((FIXTURES / f"scenario-{a.scenario}.json").read_text(encoding="utf-8"))
    traces, logs = doc["otlp"]["traces"], doc["otlp"]["logs"]
    if a.shift_to_now:
        from datetime import datetime
        end_ns = int(datetime.fromisoformat(doc["window"]["end"]).timestamp() * 1e9)
        delta = time.time_ns() - end_ns
        traces, logs = shift(traces, delta), shift(logs, delta)
    if traces.get("resourceSpans"):
        print("traces:", post(a.endpoint + "/v1/traces", traces))
    if logs.get("resourceLogs"):
        print("logs:", post(a.endpoint + "/v1/logs", logs))


if __name__ == "__main__":
    main()
