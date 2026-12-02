# Fixture format

## Part I: `fixtures/scenario-<A..H>.compact.json`

The shipped form described in Appendix A.2 of the statement.

| Key | Contents |
|---|---|
| `window` | `start`, `end` (2026-12-03T02:00–02:05+06:00), `requests_per_second` (100) |
| `context` | service directory, edge path, `declared_emergency_pattern`, and scenario facts such as `active_canary_routes`, `controllers`, `pods`, `retry_policy`, `remediation_attempt` |
| `request_observations` | `columns` + `rows`. `id` is derived (`REQ-00001` …); `timestamp` is seconds after `window.start` |
| `metric_series` | `id, name, labels, window_start, window_end, value` |
| `log_lines` | `id, timestamp, service, level, message, trace_id` (message is the proxy library's JSON string) |
| `trace_spans` | `id, trace_id, span_id, parent_span_id, service, span_kind, status_code, attributes` |
| `config_revisions` | the Section 10 shape, including `commit_sha`, `author`, `committed_at`, `message`, `is_emergency` |
| `errata` | present where Section 19 corrects a Part I number; state which reading your platform uses |

Record counts match Appendix A.3 and are listed in `fixtures/index.json`. `python tools/make_fixtures.py --verbose` also writes the named-field form to `fixtures/verbose/` (not committed; it is large).

## Part II: `fixtures/advanced/scenario-<I..P>.json`

| Key | Contents |
|---|---|
| `window` | 72 hours ending 2026-12-03T02:05+06:00, `step_seconds` 60, `points` 4,320 |
| `counters` | cumulative counters: `istio_requests_total` (by `reporter`, `response_code`, `response_flags`, `destination_service`, `pod`, `route`), `payments_requests_total` per merchant, and `istio_request_duration_milliseconds_bucket` (`le` 100/300/1000/+Inf). `null` marks the 2-minute scrape gap; one pod series resets to zero |
| `otlp.traces` / `otlp.logs` | OTLP/JSON payloads ready to POST to a Collector (`tools/replay_otlp.py`). Spans mix `http.status_code` and `http.response.status_code` |
| `change_events` | from `git`, `gitops`, `k8s_audit` and `feature_flag` sources |

Shared features in every advanced file: diurnal traffic, the scrape gap, the counter reset, merchant `M-1007` failing 100% for the last two hours inside a healthy aggregate, and the low-traffic route `/v1/payments/payout` with a single failure. The ground truth used for calibration scoring is held by the organisers and is not in this repository.

## Regenerating

```bash
python tools/make_fixtures.py                 # default seed 20261203, writes fixtures/
python tools/make_fixtures.py --seed 7 --out /tmp/other   # judges may use another seed
python tools/check_fixtures.py                # checks counts and arithmetic against the statement
```
