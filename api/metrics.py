from time import perf_counter

from fastapi import Request, Response
from prometheus_client import (
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    CONTENT_TYPE_LATEST,
    generate_latest,
)

REGISTRY = CollectorRegistry()

REQUESTS = Counter(
    "cdr_api_requests_total",
    "Total CDR API requests",
    ["method", "route", "status"],
    registry=REGISTRY,
)

DURATION = Histogram(
    "cdr_api_request_duration_seconds",
    "CDR API request duration",
    ["method", "route"],
    registry=REGISTRY,
)

IN_PROGRESS = Gauge(
    "cdr_api_requests_in_progress",
    "Requests currently being processed",
    registry=REGISTRY,
)


def install_metrics(app):

    @app.middleware("http")
    async def monitor(request: Request, call_next):

        if request.url.path == "/metrics":
            return await call_next(request)

        started = perf_counter()
        status = 500

        IN_PROGRESS.inc()

        try:
            response = await call_next(request)
            status = response.status_code
            return response

        finally:
            route = getattr(
                request.scope.get("route"),
                "path",
                "unmatched",
            )

            REQUESTS.labels(
                request.method,
                route,
                str(status),
            ).inc()

            DURATION.labels(
                request.method,
                route,
            ).observe(perf_counter() - started)

            IN_PROGRESS.dec()

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(
            content=generate_latest(REGISTRY),
            media_type=CONTENT_TYPE_LATEST,
        )
