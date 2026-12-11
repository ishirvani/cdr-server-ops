# OPS-01 / Stage 1 — FastAPI mock

Development only. The existing root app.py, Dockerfile and deployment workflow are unchanged. Do not manually dispatch the existing deployment workflow on a development branch. The new api-dev.yml uses a GitHub-hosted runner and does not deploy to the server.

From the repository root:

```bash
python -m pip install -r api/requirements-dev.txt
python -m unittest discover -s api/tests -v
python -m uvicorn api.main:app --host 127.0.0.1 --port 8081
```

Swagger: http://127.0.0.1:8081/docs

Sample requests (quote URLs):

```bash
curl -fsS http://127.0.0.1:8081/health
curl -fsS 'http://127.0.0.1:8081/kpi?start=2026-01-01T00:00:00Z&end=2026-01-01T00:02:00Z&region_id=R1&group_by=region'
curl -fsS 'http://127.0.0.1:8081/alerts?start=2026-01-01T00:00:00Z&end=2026-01-01T00:02:00Z'
```

Container build on a host with registry and PyPI access:

```bash
docker build -f api/Dockerfile -t cdr-api-dev:0.1.0 .
docker run --rm --name cdr-api-dev -p 127.0.0.1:8081:8080 cdr-api-dev:0.1.0
```

Provisional API contract: required timezone-aware start/end, UTC normalized, half-open range [start,end), optional exact region_id/cell_id filters; group_by=cell (default) or region; alerts filtered by start_window. Region finality is all returned cell windows final; completeness must be confirmed with storage team. No-data response is an empty array. Unknown rates are null. Fixture rows are synthetic; /health explicitly reports mock and database not_configured. Real ClickHouse adapter, alert schema, data-set selection, finality semantics, full dependency locking, image transfer/deployment and live integration are pending. Existing root CI/CD is not replaced by this package.
