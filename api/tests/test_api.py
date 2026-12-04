import unittest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)
WINDOW = {"start": "2026-01-01T00:00:00Z", "end": "2026-01-01T00:02:00Z"}


class TestAPI(unittest.TestCase):
    def test_health(self):
        self.assertEqual(client.get("/health").json(), {"status": "ok", "service": "cdr-api", "data_source": "mock", "database": "not_configured"})

    def test_cell_kpi(self):
        r = client.get("/kpi", params={**WINDOW, "cell_id": "CELL0001"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], 2)
        row = r.json()["items"][0]
        self.assertEqual(row["attempts"], 50)
        self.assertAlmostEqual(row["drop_rate"], 33.333333, places=6)
        self.assertEqual(row["fail_rate"], 10)

    def test_region_weighted(self):
        r = client.get("/kpi", params={**WINDOW, "region_id": "R1", "group_by": "region"})
        self.assertEqual(r.status_code, 200)
        rows = r.json()["items"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["attempts"], 150)
        self.assertAlmostEqual(rows[0]["drop_rate"], 100*15/135, places=6)
        self.assertEqual(rows[0]["fail_rate"], 10)
        self.assertFalse(rows[1]["is_final"])
        self.assertIsNone(rows[0]["cell_id"])

    def test_zero_denominator(self):
        row = client.get("/kpi", params={**WINDOW, "cell_id": "CELL0003"}).json()["items"][0]
        self.assertIsNone(row["drop_rate"])
        self.assertIsNone(row["fail_rate"])

    def test_empty(self):
        self.assertEqual(client.get("/kpi", params={**WINDOW, "region_id": "UNKNOWN"}).json(), {"data_source": "mock", "count": 0, "items": []})

    def test_invalid_time(self):
        for params in ({**WINDOW, "start": WINDOW["end"]}, {**WINDOW, "start": "2026-01-01T00:00:00"}, {**WINDOW, "start": "invalid"}, {"end": WINDOW["end"]}):
            self.assertEqual(client.get("/kpi", params=params).status_code, 422)

    def test_utc_and_exclusive_end(self):
        r = client.get("/kpi", params={"start": "2026-01-01T03:30:00+03:30", "end": "2026-01-01T03:31:00+03:30", "cell_id": "CELL0001"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], 1)

    def test_alerts(self):
        r = client.get("/alerts", params={**WINDOW, "region_id": "R1"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], 1)
        self.assertEqual(client.get("/alerts", params={**WINDOW, "region_id": "R2"}).json()["count"], 0)

    def test_region_with_cell_rejected(self):
        self.assertEqual(client.get("/kpi", params={**WINDOW, "group_by": "region", "cell_id": "CELL0001"}).status_code, 422)

    def test_openapi(self):
        self.assertEqual(client.get("/docs").status_code, 200)
        self.assertEqual(set(client.get("/openapi.json").json()["paths"]), {"/health", "/kpi", "/alerts"})
