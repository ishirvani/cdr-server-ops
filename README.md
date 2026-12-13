# CDR Server Operations — auxiliary lab

This repository contains a minimal Python HTTP health service, Dockerfile and unit tests. It is not the final FastAPI v2 / ClickHouse implementation. The integrated project and operational guides live in [cdr-streaming-platform](https://github.com/ishirvani/cdr-streaming-platform).

## Local execution

Python 3.12 recommended. From repository root in an isolated environment:

```bash
python -m unittest -v test_app
python app.py
```

The service binds 0.0.0.0:8080; use only a private lab with an available port and appropriate network controls. In a second terminal: curl http://127.0.0.1:8080/health . Expected JSON contains status=ok and service=cdr-api. Other paths return 404.

## Container lab

```bash
docker build -t cdr-ops-health:local .
docker run --rm -p 127.0.0.1:18080:8080 cdr-ops-health:local
```

Check http://127.0.0.1:18080/health. Dockerfile uses python:3.12-slim and UID/GID 65534. No credentials are needed. Do not expose the port publicly or replace the shared service.

## CI and handoff

Workflow definitions: [CI](.github/workflows/ci.yml), [server health](.github/workflows/server-health.yml). Inspect the actual run results before claiming success. For real API, Grafana, Kubernetes and security evidence, see [API](https://github.com/ishirvani/cdr-streaming-platform/blob/main/api/README.md), [Kubernetes](https://github.com/ishirvani/cdr-streaming-platform/blob/main/k8s/README.md) and [CI](https://github.com/ishirvani/cdr-streaming-platform/blob/main/ci/README.md). This health endpoint alone does not prove Kafka, ClickHouse or Standard end-to-end readiness.
