# CDR API Monitoring - Member04

## Architecture

FastAPI -> Prometheus -> Grafana

## Components

- FastAPI metrics middleware
- Prometheus scrape configuration
- Prometheus operational alert rules
- Grafana API monitoring dashboard
- Docker Compose deployment
- Controlled traffic and recovery tests

## Verified results - 2026-12-11

| Test | Result |
|---|---|
| API regression | 15 passed |
| Controlled HTTP traffic | 120 requests |
| Successful requests | 108 |
| Intentional HTTP 404 | 12 |
| Server errors | 0 |
| Observed P95 latency | 4.79 ms |
| Alert firing | PASS |
| Service recovery | PASS |
| Alert resolution | PASS |

## Reproduction

From the repository root:

    python -m pip install -r api/requirements-dev.txt
    python -m pytest api/tests -q
    docker build -f api/Dockerfile -t cdr-api-monitoring:0.1.0 .
    docker compose -f monitoring/docker-compose.yml up -d

The existing monitoring network must be available.

Register the scrape configuration and alert rule
with the existing Prometheus configuration.
Validate with promtool before reloading.

Import monitoring/grafana/cdr-api-monitoring.json
using the existing Prometheus data source.

Traffic test:

    sudo docker exec -i cdr-api-monitoring python - < monitoring/tests/api-load-test.py

Controlled recovery test:

    bash monitoring/tests/test_api_recovery.sh

Run the recovery test only on the dedicated
monitoring container, never the production API.

## Limitations

- API currently uses synthetic mock data.
- ClickHouse integration is pending.
- Alert evaluation works without external notification.
- Container recovery is performed by the test script.
- Latency measurements are not production benchmarks.
- Metrics counters reset when the process restarts.
