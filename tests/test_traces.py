import pytest


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_read_trace(client, make_trace):
    trace_id = make_trace()
    data = client.get("/traces/" + str(trace_id)).json()
    assert data["name"] == "rag-demo"
    # 500 prompt tokens and 100 completion tokens on gpt-4o-mini
    assert data["spans"][0]["cost_usd"] == pytest.approx(0.000135)


def test_missing_trace_returns_404(client):
    assert client.get("/traces/999999").status_code == 404


def test_metrics_counts_spans(client, make_trace):
    make_trace()
    assert client.get("/metrics").json()["spans"] >= 1


def test_anomaly_found(client, make_trace):
    for _ in range(10):
        make_trace(latency=400)
    make_trace(latency=9000)
    found = client.get("/alerts/anomalies").json()
    assert any(a["metric"] == "latency_ms" and a["value"] == 9000 for a in found)
