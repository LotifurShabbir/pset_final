#!/usr/bin/env python3
"""Check that the fixtures agree with the problem statement.

Verifies Appendix A.3 record counts, the Appendix A.4/A.5 arithmetic, and the
Part II advanced-fixture structure (72 h of points, scrape gap, counter reset).
Exits non-zero on the first failed check.

    python tools/check_fixtures.py            # checks fixtures/
    python tools/check_fixtures.py --dir /tmp/judge-fixtures
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Appendix A.3: request observations, metric series, log lines, trace spans, config revisions
A3 = {"A": (30000, 8, 3, 5, 2), "B": (30000, 8, 1, 2, 1), "C": (30000, 5, 1, 1, 1), "D": (32400, 5, 1, 2, 1),
      "E": (30000, 6, 1, 1, 0), "F": (30000, 3, 1, 2, 2), "G": (30000, 4, 2, 2, 1), "H": (30000, 5, 2, 2, 1)}
KEYS = ("request_observations", "metric_series", "log_lines", "trace_spans", "config_revisions")
FAILED = 0


def check(cond: bool, msg: str) -> None:
    global FAILED
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAILED += 1


def metric(doc, name, **labels):
    for m in doc["metric_series"]:
        if m["name"] == name and all(m["labels"].get(k) == v for k, v in labels.items()):
            return m["value"]
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent.parent / "fixtures"))
    d = Path(ap.parse_args().dir)
    docs = {}
    for sid, counts in A3.items():
        doc = json.loads((d / f"scenario-{sid}.compact.json").read_text(encoding="utf-8"))
        docs[sid] = doc
        got = (len(doc["request_observations"]["rows"]),) + tuple(len(doc[k]) for k in KEYS[1:])
        check(got == counts, f"{sid}: Appendix A.3 counts {counts} (got {got})")
        cols = doc["request_observations"]["columns"]
        check(cols == ["timestamp", "route", "service", "outcome", "attempt_number", "is_canary", "mesh_rejected", "latency_ms"],
              f"{sid}: shipped column order (Appendix A.2)")
        ts = [r[0] for r in doc["request_observations"]["rows"]]
        check(min(ts) == 0 and max(ts) == 299, f"{sid}: timestamps are offsets 0-299 s")

    rows = docs["A"]["request_observations"]["rows"]
    failed = sum(1 for r in rows if r[3] == "error")
    check(failed == 4260 and len(rows) == 30000, f"A: Appendix A.4 4260 / 30000 = 14.2% (got {failed})")
    check(metric(docs["A"], "http_requests_errors_total") == 4260, "A: metric path also gives 4,260")
    check(any(r["commit_sha"] == "a41f9c2" and r["previous_value"] == "200" and r["current_value"] == "20"
              for r in docs["A"]["config_revisions"]), "A: CFG-014 a41f9c2 200 -> 20 present")

    rows = docs["B"]["request_observations"]["rows"]
    canary = [r for r in rows if r[5]]
    stable = [r for r in rows if not r[5]]
    s_err = sum(1 for r in stable if r[3] == "error")
    check(len(canary) == 4080 and all(r[3] == "error" for r in canary), "B: 4,080 canary requests, all failing")
    check(len(stable) == 25920 and s_err == 181, f"B: stable 181 / 25,920 = {s_err / max(len(stable), 1):.2%}")
    check(metric(docs["B"], "http_requests_errors_total", rollout="canary") == 4080
          and metric(docs["B"], "http_requests_errors_total", rollout="stable") == 181, "B: rollout-labelled metric path")

    rows = docs["C"]["request_observations"]["rows"]
    check(sum(1 for r in rows if r[6]) == 9000, "C: 9,000 mesh-rejected requests")
    check(metric(docs["C"], "envoy_http_local_rate_limited") == 9000, "C: limiter metric 9,000")

    rows = docs["D"]["request_observations"]["rows"]
    logical = [r for r in rows if r[4] == 1]
    first_fail = sum(1 for r in logical if r[3] == "error")
    attempts_fail = sum(1 for r in rows if r[3] == "error")
    check(len(logical) == 30000 and first_fail == 1200, "D: 1,200 / 30,000 = 4% user-visible")
    check(attempts_fail == 3600, f"D: 3,600 failed attempts ({attempts_fail / 30000:.0%} of logical, {attempts_fail / len(rows):.1%} of attempts)")
    check(attempts_fail / first_fail == 3, "D: 3 attempts per failed request")

    check(sum(1 for r in docs["E"]["request_observations"]["rows"] if r[3] == "error") == 12, "E: 12 user-visible failures")
    rev = docs["F"]["config_revisions"][-1]
    check(rev["is_emergency"] and rev["message"].startswith("EMERGENCY-") and rev["committed_at"].endswith("01:43:00+06:00"),
          "F: EMERGENCY- change by a human 22 minutes before 02:05")
    check(any(c.get("self_heal") for c in docs["G"]["context"].get("controllers", [])), "G: self-heal controller declared")
    check(docs["H"]["context"]["remediation_attempt"]["applied_value"] == "0", "H: prior revision also broken")

    adv = d / "advanced"
    idx = json.loads((adv / "index.json").read_text(encoding="utf-8"))
    check(len(idx["scenarios"]) == 8, "advanced: eight scenarios I-P")
    for s in idx["scenarios"]:
        doc = json.loads((adv / s["file"]).read_text(encoding="utf-8"))
        pts = doc["window"]["points"]
        ok_len = all(len(c["values"]) == pts == 4320 for c in doc["counters"])
        gaps = sum(1 for v in doc["counters"][0]["values"] if v is None)
        pod = next(c for c in doc["counters"] if c["labels"].get("pod"))
        vals = [v for v in pod["values"] if v is not None]
        reset = any(b < a for a, b in zip(vals, vals[1:]))
        check(ok_len and gaps == 2 and reset, f"advanced {s['id']}: 4,320 points, 2-minute gap, counter reset")
        sources = {c["source"] for c in doc["change_events"]}
        check(len(doc["change_events"]) >= 1 and sources <= {"git", "gitops", "k8s_audit", "feature_flag"},
              f"advanced {s['id']}: change events from known sources {sorted(sources)}")
    print(f"\n{'OK' if not FAILED else f'{FAILED} check(s) failed'}")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
