from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .db import get_db
from .models import Span, Trace

router = APIRouter()

# Price per 1000 tokens: (prompt, completion)
# Rough numbers; check the provider's pricing page for exact rates.
PRICES = {
    "gpt-4o-mini": (0.00015, 0.0006),
}
DEFAULT_PRICE = (0.001, 0.002)  # TODO: move prices to a config file


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Estimate USD cost for an LLM span from a static per-1k-token price table."""
    p, c = PRICES.get(model, DEFAULT_PRICE)
    return prompt_tokens / 1000 * p + completion_tokens / 1000 * c


class SpanIn(BaseModel):
    kind: str = "llm"  # "llm" or "retrieval"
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


@router.post("/traces", status_code=201)
def create_trace(data: TraceIn, db: Session = Depends(get_db)):
    trace = Trace(name=data.name, prompt_version=data.prompt_version)
    db.add(trace)
    db.commit()
    db.refresh(trace)

    for s in data.spans:
        cost = 0.0
        if s.kind == "llm":  # retrieval steps do not cost tokens
            cost = estimate_cost(s.model, s.prompt_tokens, s.completion_tokens)
        db.add(Span(trace_id=trace.id, cost_usd=cost, **s.model_dump()))
    db.commit()

    return {"id": trace.id}


@router.get("/traces")
def list_traces(limit: int = 50, db: Session = Depends(get_db)):
    traces = db.query(Trace).order_by(Trace.id.desc()).limit(limit).all()
    return [
        {
            "id": t.id,
            "name": t.name,
            "prompt_version": t.prompt_version,
            "created_at": t.created_at,
        }
        for t in traces
    ]


@router.get("/traces/{trace_id}")
def get_trace(trace_id: int, db: Session = Depends(get_db)):
    trace = db.get(Trace, trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="trace not found")

    spans = db.query(Span).filter(Span.trace_id == trace_id).order_by(Span.id).all()
    return {
        "id": trace.id,
        "name": trace.name,
        "prompt_version": trace.prompt_version,
        "spans": [
            {
                "id": s.id,
                "kind": s.kind,
                "model": s.model,
                "input": s.input,
                "output": s.output,
                "latency_ms": s.latency_ms,
                "prompt_tokens": s.prompt_tokens,
                "completion_tokens": s.completion_tokens,
                "cost_usd": s.cost_usd,
                "quality_score": s.quality_score,
                "judge_reason": s.judge_reason,
            }
            for s in spans
        ],
    }
