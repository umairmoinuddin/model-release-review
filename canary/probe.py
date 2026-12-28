"""Run from the gateway pod on an isolated test cluster."""

import json, sys, time, math
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from service import policy


token, observer, wrong_audience = sys.stdin.read().split()


def call(metrics, authorized=token):
    client = HTTPConnection("127.0.0.1", 8080, timeout=5)
    try:
        start = time.monotonic()
        client.request(
            "POST",
            "/route",
            json.dumps(metrics),
            {"Authorization": "Bearer " + authorized} if authorized else {},
        )
        r = client.getresponse()
        return (
            r.status,
            json.loads(r.read()),
            round(1000 * (time.monotonic() - start), 2),
        )
    finally:
        client.close()


version = sys.argv[1]
assert call([0, 16, 0], False)[0] == 401
assert call([0, 16, 0], observer)[0] == 403
assert call([0, 16, 0], wrong_audience)[0] == 401
assert call([0, 99, 0])[0] == 400
if version == "outage":
    status, row, _ = call([0, 16, 0])
    assert status == 503 and row["route"] == "REVIEW"
    print("Confirmed downstream outage returned 503 and REVIEW")
    sys.exit()
for _ in range(20):
    status, row, _ = call([0, 16, 0])
    if status == 200 and row["version"] == version:
        break
    time.sleep(1)
assert row["version"] == version
assert row["route"] == ("REPORT" if version == "stable" else "REVIEW")
inputs = [[i % 61, (i // 61 + 16 + i % 61) % 61, i % 2] for i in range(512)]
start = time.monotonic()
with ThreadPoolExecutor(max_workers=6) as pool:
    rows = list(pool.map(call, inputs))
    if version == "neural":
        while time.monotonic() - start < 60:
            batch = inputs[:128]
            rows.extend(pool.map(call, batch))
            inputs.extend(batch)
elapsed = time.monotonic() - start
assert len({x[1]["trace"] for x in rows}) == len(rows)
for (status, r, _), m in zip(rows, inputs, strict=True):
    assert status == 200 and r["version"] == version and r["span"] != r["parent"]
    assert r["route"] == (policy(*m) if policy(*m) == r["proposal"] else "REVIEW")
latencies = sorted(r[2] for r in rows)
print(
    json.dumps(
        dict(
            version=version,
            n=len(rows),
            duration_s=round(elapsed, 2),
            rps=round(len(rows) / elapsed, 1),
            workers=6,
            holds=sum(x[1]["route"] == "REVIEW" for x in rows),
            ms={p: latencies[math.ceil(len(rows) * p / 100) - 1] for p in [50, 95, 99]},
            sample=rows[0][1],
        )
    )
)
