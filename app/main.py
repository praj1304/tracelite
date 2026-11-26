from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy.orm import Session

from . import models  # noqa: F401
from .db import Base, engine, get_db
from .models import Span, Trace

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TraceLite")

# Price per 1000 tokens: (prompt, completion)
# Rough numbers; check the provider's pricing page for exact rates.
PRICES = {
    "gpt-4o-mini": (0.00015, 0.0006),
}
DEFAULT_PRICE = (0.001, 0.002)


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Estimate USD cost for a single span using a static per-1k-token price table."""
    p, c = PRICES.get(model, DEFAULT_PRICE)
    return prompt_tokens / 1000 * p + completion_tokens / 1000 * c


class SpanIn(BaseModel):
    kind: str = "llm"
    model: str = ""
    input: str = ""
    output: str = ""
    latency_ms: float = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0


class TraceIn(BaseModel):
    name: str
    prompt_version: str | None = None
    spans: list[SpanIn]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/traces", status_code=201)
def create_trace(data: TraceIn, db: Session = Depends(get_db)):
    trace = Trace(name=data.name, prompt_version=data.prompt_version)
    db.add(trace)
    db.commit()
    db.refresh(trace)

    for s in data.spans:
        cost = estimate_cost(s.model, s.prompt_tokens, s.completion_tokens)
        db.add(Span(trace_id=trace.id, cost_usd=cost, **s.model_dump()))
    db.commit()

    return {"id": trace.id}
