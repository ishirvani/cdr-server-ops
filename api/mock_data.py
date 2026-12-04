"""Synthetic fixture only; not measured network data."""
from datetime import datetime, timezone


def minute(value):
    return datetime(2026, 1, 1, 0, value, tzinfo=timezone.utc)


# First row follows the team's proposed JSON contract. Remaining rows are synthetic.
KPI_ROWS = (
    dict(cell_id="CELL0001", region_id="R1", start_window=minute(0), completed=30, dropped=15, failed=5, is_final=True),
    dict(cell_id="CELL0001", region_id="R1", start_window=minute(1), completed=20, dropped=10, failed=2, is_final=True),
    dict(cell_id="CELL0002", region_id="R1", start_window=minute(0), completed=90, dropped=0, failed=10, is_final=True),
    dict(cell_id="CELL0002", region_id="R1", start_window=minute(1), completed=0, dropped=0, failed=4, is_final=False),
    dict(cell_id="CELL0003", region_id="R2", start_window=minute(0), completed=0, dropped=0, failed=0, is_final=True),
)

# Example alert from two consecutive windows of CELL0001. Actual alerts will
# be supplied by the streaming/storage team, not recalculated by the API.
ALERT_ROWS = (
    dict(alert_id="MOCK-001", cell_id="CELL0001", region_id="R1", start_window=minute(0), last_window=minute(1), alert_type="HIGH_DROP_RATE", is_final=True),
)
