from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_trace():
    body = {
        "name": "rag-demo",
        "prompt_version": "v1",
        "spans": [
            {
                "model": "gpt-4o-mini",
                "latency_ms": 400,
                "prompt_tokens": 500,
                "completion_tokens": 100,
            }
        ],
    }
    r = client.post("/traces", json=body)
    assert r.status_code == 201
    assert client.get("/metrics").json()["spans"] >= 1


def test_anomalies_detects_latency_spike():
    for _ in range(10):
        client.post(
            "/traces",
            json={
                "name": "normal",
                "prompt_version": "v1",
                "spans": [{"model": "gpt-4o-mini", "latency_ms": 400}],
            },
        )
    client.post(
        "/traces",
        json={
            "name": "slow",
            "prompt_version": "v1",
            "spans": [{"model": "gpt-4o-mini", "latency_ms": 9000}],
        },
    )
    found = client.get("/alerts/anomalies").json()
    assert any(a["metric"] == "latency_ms" and a["z"] > 2.0 for a in found)
