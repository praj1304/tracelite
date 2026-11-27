from statistics import mean, pstdev

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from .db import get_db
from .models import Span, Trace

router = APIRouter()


@router.get("/metrics")
def metrics(db: Session = Depends(get_db)):
    traces = db.query(func.count(Trace.id)).scalar()
    spans = db.query(func.count(Span.id)).scalar()
    total_cost = db.query(func.sum(Span.cost_usd)).scalar() or 0
    avg_latency = db.query(func.avg(Span.latency_ms)).scalar() or 0
    tokens = db.query(func.sum(Span.prompt_tokens + Span.completion_tokens)).scalar() or 0
    avg_quality = db.query(func.avg(Span.quality_score)).scalar()
    return {
        "traces": traces,
        "spans": spans,
        "total_cost_usd": round(total_cost, 6),
        "avg_latency_ms": round(avg_latency, 1),
        "total_tokens": tokens,
        "avg_quality": round(avg_quality, 2) if avg_quality is not None else None,
    }


@router.get("/spans")
def list_spans(limit: int = 200, db: Session = Depends(get_db)):
    spans = db.query(Span).order_by(Span.id.desc()).limit(limit).all()
    return [
        {
            "id": s.id,
            "trace_id": s.trace_id,
            "kind": s.kind,
            "model": s.model,
            "latency_ms": s.latency_ms,
            "tokens": s.prompt_tokens + s.completion_tokens,
            "cost_usd": s.cost_usd,
            "quality_score": s.quality_score,
            "created_at": s.created_at,
        }
        for s in spans
    ]


def find_anomalies(db: Session, z: float = 2.0):
    """Flag spans far above the recent mean (z-score), comparing llm and retrieval separately."""
    # LLM and retrieval spans are grouped separately because retrieval is much faster
    # and would otherwise distort the latency baseline.
    spans = db.query(Span).order_by(Span.id.desc()).limit(500).all()
    found = []
    for kind in ["llm", "retrieval"]:
        group = [s for s in spans if s.kind == kind]
        for field in ["latency_ms", "cost_usd"]:
            values = [getattr(s, field) for s in group]
            if len(values) < 5:
                continue
            avg, std = mean(values), pstdev(values)
            if std == 0:
                continue
            # TODO: outliers inflate std; try median/MAD or a rolling window
            for s in group:
                value = getattr(s, field)
                score = (value - avg) / std
                if score > z:
                    found.append(
                        {
                            "span_id": s.id,
                            "kind": kind,
                            "metric": field,
                            "value": value,
                            "z": round(score, 2),
                        }
                    )
    return found


@router.get("/alerts/anomalies")
def anomalies(z: float = 2.0, db: Session = Depends(get_db)):
    return find_anomalies(db, z)
