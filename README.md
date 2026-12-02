# DEGRADE-GUARD

**Service-mesh incident platform challenge: problem statement, fixtures and starter kit.**

Build a platform that decides whether an SLO is actually burning, attributes the failure to a specific configuration change, proposes a safe recovery action, and refuses to act when a human or a second controller already owns the outcome.

Observe → Attribute → Decide → Remediate → Verify (Part I) · Collect → … → Learn (Part II)

## Start here

1. **Read the statement:** [`statement/DEGRADE-GUARD-statement-v3.pdf`](statement/DEGRADE-GUARD-statement-v3.pdf) (or the [`.docx`](statement/DEGRADE-GUARD-statement-v3.docx)).
   - **Part I** (Sections 1–18, Appendices A–D) is the required challenge: R1–R6, scenarios A–H.
   - **Part II** (Sections 19–25) is the advanced track: errata, R7–R14, mandatory architecture and design patterns, scenarios I–P.
2. **Load a fixture:** `python starter/load_fixture.py A`
3. **Follow "Your first hour"** (statement Section 4.6) and the [starter kit](starter/README.md).
4. **Work in your own team repository.** The rules require a dedicated repository with commits made during the event. Copy `fixtures/` (or regenerate it) into your repository; do not open pull requests here.

Python 3.10+ is enough to run everything in `tools/` and `starter/`; it uses only the standard library. Your own platform can use any language, framework or model.

## Repository layout

| Path | What it is |
|---|---|
| `statement/` | The final problem statement (v3): `.docx` and a rendered `.pdf`. Part I is the unchanged v2 statement; Part II starts on page 46 |
| `fixtures/scenario-A…H.compact.json` | Part I telemetry fixtures in the shipped compact form (Appendix A.2). Counts match Appendix A.3; see [`fixtures/index.json`](fixtures/index.json) |
| `fixtures/advanced/scenario-I…P.json` | Part II fixtures: 72 h of 1-minute counters, OTLP traces and logs, change events from all four sources |
| `fixtures/advanced/variants/` | Part II variants named in Sections 20–21: HTTP/2, ambient waypoint, missing stats, partial and full outlier ejection, latency queueing, three GitOps hazards, authorship ambiguity |
| `fixtures/corrected/` | Scenarios A–H on the corrected readings of Section 19 (Part II replays A–H on these) |
| `tools/make_fixtures.py` | The generator for all fixtures (the `make_fixtures.py` mentioned in Appendix A.2). Deterministic per `--seed`; `--verbose` writes the named-field form |
| `tools/check_fixtures.py` | Checks the fixtures against the statement (counts, 14.2%, 0.7%, 9,000, 4%/3 attempts, gap and reset) |
| `tools/replay_otlp.py` | Sends an advanced scenario's traces and logs to an OpenTelemetry Collector |
| `tools/counters_to_openmetrics.py` | Converts the 72 h counters to OpenMetrics for Prometheus backfill |
| `starter/` | Fixture loader and a configuration template (`config/slo.example.yaml`). A starting point, not a solution |
| `stack/` | Part II reference stack: Collector, Prometheus, Loki, Tempo, Grafana ([README](stack/README.md)) |
| `stack/faults/` | The R7 pipeline faults: a second Collector replica without trace-ID routing, a Collector outage script, exemplars dropped |
| `diagrams/` | Editable Excalidraw sources and the render pipeline for Figures 8–10 ([README](diagrams/README.md)) |
| `docs/FIXTURE_FORMAT.md` | Field-by-field description of both fixture formats |

## Fixtures at a glance

| Scenario | What the data shows | Key numbers |
|---|---|---|
| A Connection pool collapsed | `maxConnections` 200 → 20 on `DestinationRule/ledger-service`, commit `a41f9c2` | 4,260 / 30,000 = 14.2%; `upstream_rq_pending_overflow`, flag `UO` |
| B Canary is failing | Canary subset at 13.6% fails every request | 4,080 canary failures; stable 181 / 25,920 = 0.7% |
| C Mesh is shedding | Edge local rate limiter | 9,000 rejected (429, `RL`); 105 genuine 503s |
| D Retries amplified it | 2 retries on 5xx | 1,200 / 30,000 user-visible (4%); 3,600 failed attempts in 32,400 rows |
| E One pod crashed | One of six pods in CrashLoopBackOff | 12 user-visible failures; pod named in context |
| F A human just changed it | `EMERGENCY-1142` commit 22 minutes before 02:05 | human principal and age in `config_revisions` |
| G Two controllers fight | Argo CD-style self-heal on `infra/mesh` | `controllers` in context; self-heal sync events |
| H The remediation failed | Prior revision also broken; service fully down | 19,704 failures; ejections and zero ready replicas |
| I–P (advanced) | Two changes, delayed effect, change outside Git, cause outside the mesh, metastable retry storm, gray failure, alert storm, blind spot | 72 h counters with scrape gap, counter reset, per-merchant outage, low-traffic route |

**Which file for which requirement (Part II):**

| Requirement | Data in this repository |
|---|---|
| R7 Collect | any `advanced/*.json` → `tools/replay_otlp.py`; faults in `stack/faults/` (`--split`, `collector_outage.sh`, exemplars) |
| R8 Observe | 72 h counters in every advanced file (tiers, reset, gap, latency buckets, merchant `M-1007`, `/v1/payments/payout`); `variants/latency-queueing.json` |
| R9 Correlate | OTLP traces and logs (trace IDs, mixed attribute names, `Service_Name` label mismatch, orphan CLIENT spans); stack for LogQL/TraceQL |
| R10 Attribute | `response_flags` × `reporter` in the counters; `variants/stats-missing`, `http2`, `ambient-waypoint`, `outlier-partial`, `outlier-full`, `authorship-ambiguity`; change events from git, gitops, k8s_audit, feature_flag |
| R11 Remediate | `variants/gitops-revert-conflict`, `gitops-sync-window`, `gitops-flux-slow`; scenario M |
| R12 Verify | scenario M (cause removed, symptom persists) |
| R13, R14 | your own platform's telemetry; calibration on A–H (answers are in the statement) and I–P |

Where the statement's Section 19 (Errata) corrects a Part I number, the fixture keeps the Part I value and adds an `errata` note. State in your README which reading your platform uses.

Judges may run `tools/make_fixtures.py` with another seed and change identifiers. **Do not hard-code outcomes for record IDs.**

## Not in this repository

- **A reference solution.** It is kept separate from the student material.
- **Ground truth for Part II calibration scoring.** It is held by the organisers. Because the generator is public, judges should run it with a fresh `--seed` (and may rename identifiers) for scoring.
- **The official hackathon rulebook.** Sections 15–17 of the statement summarise the rules that apply to this challenge; the organisers' rulebook governs conduct.

## Verifying the repository

```bash
python tools/check_fixtures.py                              # all checks should PASS
python tools/make_fixtures.py --out /tmp/regen && diff -r fixtures /tmp/regen   # reproducible
```

The same two checks run in CI on every push (`.github/workflows/fixtures.yml`).
