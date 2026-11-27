import os

import pytest
from fastapi.testclient import TestClient

# Use a throwaway database for tests so local dev data is never touched.
if os.path.exists("test_tracelite.db"):
    os.remove("test_tracelite.db")
os.environ["DATABASE_URL"] = "sqlite:///./test_tracelite.db"


@pytest.fixture
def client():
    from app.main import app  # imported after DATABASE_URL is set

    return TestClient(app)


@pytest.fixture
def make_trace(client):
    def _make(latency=400, version="v1", question="q", answer="a"):
        body = {
            "name": "rag-demo",
            "prompt_version": version,
            "spans": [
                {
                    "model": "gpt-4o-mini",
                    "input": question,
                    "output": answer,
                    "latency_ms": latency,
                    "prompt_tokens": 500,
                    "completion_tokens": 100,
                }
            ],
        }
        r = client.post("/traces", json=body)
        assert r.status_code == 201
        return r.json()["id"]

    return _make
