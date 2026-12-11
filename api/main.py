from api.metrics import install_metrics
"""OPS-01 stage 1: FastAPI with explicit mock data source."""
from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import AwareDatetime, BaseModel

from api.mock_data import ALERT_ROWS, KPI_ROWS

app = FastAPI(title="CDR Analytics API", version="0.1.0", description="Development only: synthetic data; ClickHouse not connected.")


class Filters(BaseModel):
    start: AwareDatetime
    end: AwareDatetime
    region_id: str | None = None
    cell_id: str | None = None


class Health(BaseModel):
    status: Literal["ok"]
    service: Literal["cdr-api"]
    data_source: Literal["mock"]
    database: Literal["not_configured"]


class KPI(BaseModel):
    cell_id: str | None
    region_id: str
    start_window: AwareDatetime
    attempts: int
    completed: int
    dropped: int
    failed: int
    drop_rate: float | None
    fail_rate: float | None
    is_final: bool


class Alert(BaseModel):
    alert_id: str
    cell_id: str
    region_id: str
    start_window: AwareDatetime
    last_window: AwareDatetime
    alert_type: str
    is_final: bool


class KPIResponse(BaseModel):
    data_source: Literal["mock"] = "mock"
    count: int
    items: list[KPI]


class AlertResponse(BaseModel):
    data_source: Literal["mock"] = "mock"
    count: int
    items: list[Alert]


def filters(
    start: Annotated[AwareDatetime, Query(description="Inclusive start, timezone required")],
    end: Annotated[AwareDatetime, Query(description="Exclusive end, timezone required")],
    region_id: Annotated[str | None, Query(min_length=1, max_length=64)] = None,
    cell_id: Annotated[str | None, Query(min_length=1, max_length=64)] = None,
) -> Filters:
    if start >= end:
        raise HTTPException(status_code=422, detail="start must be earlier than end")
    return Filters(start=start.astimezone(timezone.utc), end=end.astimezone(timezone.utc), region_id=region_id, cell_id=cell_id)


def matches(row, f):
    return ((f.region_id is None or row["region_id"] == f.region_id)
            and (f.cell_id is None or row["cell_id"] == f.cell_id))


def rate(numerator, denominator):
    return round(100 * numerator / denominator, 6) if denominator else None


def kpi_model(row):
    completed, dropped, failed = (row[k] for k in ("completed", "dropped", "failed"))
    attempts = completed + dropped + failed
    return KPI(**row, attempts=attempts, drop_rate=rate(dropped, completed + dropped), fail_rate=rate(failed, attempts))


@app.get("/health", response_model=Health)
def health():
    return Health(status="ok", service="cdr-api", data_source="mock", database="not_configured")


@app.get("/kpi", response_model=KPIResponse)
def kpi(f: Annotated[Filters, Depends(filters)], group_by: Literal["cell", "region"] = "cell"):
    if group_by == "region" and f.cell_id is not None:
        raise HTTPException(status_code=422, detail="cell_id is not allowed with region aggregation")
    rows = [r for r in KPI_ROWS if matches(r, f) and f.start <= r["start_window"] < f.end]
    if group_by == "region":
        grouped = {}
        for r in rows:
            key = (r["region_id"], r["start_window"])
            target = grouped.setdefault(key, dict(cell_id=None, region_id=key[0], start_window=key[1], completed=0, dropped=0, failed=0, is_final=True))
            for k in ("completed", "dropped", "failed"):
                target[k] += r[k]
            target["is_final"] = target["is_final"] and r["is_final"]
        rows = list(grouped.values())
    items = [kpi_model(r) for r in sorted(rows, key=lambda r: (r["start_window"], r["region_id"], r["cell_id"] or ""))]
    return KPIResponse(count=len(items), items=items)


@app.get("/alerts", response_model=AlertResponse)
def alerts(f: Annotated[Filters, Depends(filters)]):
    # Filter by alert start (proposed semantics; to confirm with storage team).
    items = [Alert(**r) for r in ALERT_ROWS if matches(r, f) and f.start <= r["start_window"] < f.end]
    return AlertResponse(count=len(items), items=items)


install_metrics(app)
