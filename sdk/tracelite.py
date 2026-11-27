import functools
import os
import time
from contextlib import contextmanager

import httpx

TRACELITE_URL = os.getenv("TRACELITE_API", "http://localhost:8000")


def _send(name: str, prompt_version: str | None, spans: list[dict]):
    try:
        r = httpx.post(
            TRACELITE_URL + "/traces",
            json={"name": name, "prompt_version": prompt_version, "spans": spans},
            timeout=2,
        )
        return r.json().get("id")
    except Exception:
        # Never break the user's app because tracing failed.
        return None


def trace(name: str, model: str = "", prompt_version: str | None = None):
    """Decorator: log one function call as a trace with one span."""

    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            start = time.time()
            result = fn(*args, **kwargs)
            latency = (time.time() - start) * 1000

            inp = " ".join([str(a) for a in args] + [str(v) for v in kwargs.values()])
            out = str(result)
            span = {
                "model": model,
                "input": inp,
                "output": out,
                "latency_ms": latency,
                # TODO: use real token counts from the API response
                "prompt_tokens": len(inp) // 4,
                "completion_tokens": len(out) // 4,
            }
            _send(name, prompt_version, [span])
            return result

        return wrapper

    return decorator


class RagTrace:
    """Collects several steps (retrieval, llm) and sends them as one trace."""

    def __init__(self, name: str, prompt_version: str | None = None):
        self.name = name
        self.prompt_version = prompt_version
        self.spans: list[dict] = []

    @contextmanager
    def step(self, kind: str, model: str = "", input: str = ""):
        record = {"kind": kind, "model": model, "input": input, "output": ""}
        start = time.time()
        try:
            yield record  # caller fills in record["output"]
        finally:
            record["latency_ms"] = (time.time() - start) * 1000
            record["output"] = str(record["output"])
            record.setdefault("prompt_tokens", len(input) // 4)
            record.setdefault("completion_tokens", len(record["output"]) // 4)
            self.spans.append(record)

    def send(self):
        return _send(self.name, self.prompt_version, self.spans)
