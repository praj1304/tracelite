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
