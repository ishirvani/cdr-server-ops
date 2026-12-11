import time
from collections import Counter
from urllib.request import urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:8080"
results = Counter()

for i in range(120):

    paths = ['/health', '/kpi?start=2026-01-01T00%3A00%3A00Z&end=2026-01-01T00%3A02%3A00Z&cell_id=CELL0001', '/alerts?start=2026-01-01T00%3A00%3A00Z&end=2026-01-01T00%3A02%3A00Z&region_id=R1']

    if i % 10 == 0:
        path = "/audit-invalid-route"
        expected = 404
    else:
        path = paths[i % 3]
        expected = 200

    started = time.perf_counter()

    try:
        with urlopen(base + path, timeout=5) as r:
            status = r.status

    except HTTPError as e:
        status = e.code

    elapsed = (time.perf_counter() - started) * 1000

    results[status] += 1

    print(
        f"{i+1:03d} {path} "
        f"HTTP={status} "
        f"LATENCY={elapsed:.2f}ms",
        flush=True
    )

    assert status == expected, (path, status)

    time.sleep(0.5)

print("TOTAL_REQUESTS:", sum(results.values()))
print("HTTP_STATUS_COUNTS:", dict(results))

assert results[200] == 108
assert results[404] == 12

print("API LOAD TEST: PASS")
