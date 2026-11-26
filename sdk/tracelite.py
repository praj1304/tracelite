import functools
import time
import httpx

TRACELITE_URL = "http://localhost:8000"


def trace(name: str, model: str = "", prompt_version: str | None = None):
    """Decorator that times a function call and ships a single-span trace to TraceLite."""

    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            start = time.time()
            result = fn(*args, **kwargs)
            latency = (time.time() - start) * 1000

            inp = str(args) + str(kwargs)
            out = str(result)
            span = {
                "model": model,
                "input": inp,
                "output": out,
                "latency_ms": latency,
                # TODO: use real token counts from the LLM API response instead of len // 4
                "prompt_tokens": len(inp) // 4,
                "completion_tokens": len(out) // 4,
            }
            try:
                httpx.post(
                    TRACELITE_URL + "/traces",
                    json={
                        "name": name,
                        "prompt_version": prompt_version,
                        "spans": [span],
                    },
                    timeout=2,
                )
            except Exception:
                # Never break the caller's app if the TraceLite collector is unreachable.
                pass
            return result

        return wrapper

    return decorator
