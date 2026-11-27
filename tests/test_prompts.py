def test_prompt_versions_must_be_unique(client):
    body = {
        "name": "support-bot",
        "version": "v1",
        "template": "Answer using: {context}",
    }
    assert client.post("/prompts", json=body).status_code == 201
    assert client.post("/prompts", json=body).status_code == 409


def test_compare_groups_by_version(client, make_trace):
    make_trace(latency=300, version="cmp-a")
    make_trace(latency=900, version="cmp-b")
    rows = {r["prompt_version"]: r for r in client.get("/prompts/compare").json()}
    assert rows["cmp-a"]["avg_latency_ms"] == 300
    assert rows["cmp-b"]["avg_latency_ms"] == 900
