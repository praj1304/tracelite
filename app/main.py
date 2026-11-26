from statistics import mean, pstdev

from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy import func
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


@app.get("/traces")
def list_traces(db: Session = Depends(get_db)):
    traces = db.query(Trace).order_by(Trace.id.desc()).limit(50).all()
    return [
        {"id": t.id, "name": t.name, "prompt_version": t.prompt_version}
        for t in traces
    ]


@app.get("/metrics")
def metrics(db: Session = Depends(get_db)):
    count = db.query(func.count(Span.id)).scalar()
    total_cost = db.query(func.sum(Span.cost_usd)).scalar() or 0
    avg_latency = db.query(func.avg(Span.latency_ms)).scalar() or 0
    return {
        "spans": count,
        "total_cost_usd": round(total_cost, 6),
        "avg_latency_ms": round(avg_latency, 1),
    }


@app.get("/alerts/anomalies")
def anomalies(z: float = 2.0, db: Session = Depends(get_db)):
    """Flag spans whose latency or cost is far above the recent mean (z-score > z)."""
    # TODO: z-score uses mean/pstdev, so one massive outlier inflates std and can mask
    # smaller anomalies. Replace with median + MAD or a rolling baseline window.
    spans = db.query(Span).order_by(Span.id.desc()).limit(500).all()
    found = []
    for field in ["latency_ms", "cost_usd"]:
        values = [getattr(s, field) for s in spans]
        if len(values) < 5:
            continue
        avg, std = mean(values), pstdev(values)
        if std == 0:
            continue
        for s in spans:
            score = (getattr(s, field) - avg) / std
            if score > z:
                found.append(
                    {"span_id": s.id, "metric": field, "z": round(score, 2)}
                )
    return found
