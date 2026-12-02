# Part II reference stack

A free, local observability stack for the advanced track (R7, R9, R13): OpenTelemetry Collector, Prometheus, Loki, Tempo and Grafana.
It is a reference, not a requirement: any backend per port is acceptable (statement, Section 23).

```bash
docker compose -f stack/docker-compose.yml up -d
python tools/replay_otlp.py I --shift-to-now      # traces + logs for scenario I into the Collector
```

| Service | URL | Notes |
|---|---|---|
| Collector | `localhost:4317` (gRPC), `localhost:4318` (HTTP) | `otel-collector.yaml`: memory_limiter, resource, transform (copies `http.status_code` to `http.response.status_code`), tail_sampling (keeps every error trace), batch |
| Prometheus | http://localhost:9090 | remote-write receiver enabled; scrapes the Collector |
| Loki | http://localhost:3100 | receives OTLP logs at `/otlp` |
| Tempo | http://localhost:3200 | TraceQL search, e.g. `{status=error}` |
| Grafana | http://localhost:3000 | anonymous admin, local use only; data sources pre-provisioned |

**72-hour counters into Prometheus** (backfill, so the long burn-rate windows have data):

```bash
python tools/counters_to_openmetrics.py I > scenario-I.om
docker run --rm --user root -v "$PWD":/w --entrypoint promtool prom/prometheus:v2.54.1 \
  tsdb create-blocks-from openmetrics /w/scenario-I.om /w/tsdb-I
# start a Prometheus on /w/tsdb-I with a long --storage.tsdb.retention.time, then query, e.g.
#   sum(increase(istio_requests_total{response_flags="UO"}[30m]))
#   resets(istio_requests_total{pod!=""}[72h])
```

The scrape-gap points are left out on purpose, so a no-data rule can fire on them.

Needs roughly 6–8 GB of free RAM with your own platform running alongside. The images are pinned to exact versions.
