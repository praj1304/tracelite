from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from .db import get_db
from .models import PromptVersion, Span, Trace

router = APIRouter()


class PromptIn(BaseModel):
    name: str
    version: str
    template: str


@router.post("/prompts", status_code=201)
def create_prompt(data: PromptIn, db: Session = Depends(get_db)):
    exists = (
        db.query(PromptVersion)
        .filter(PromptVersion.name == data.name, PromptVersion.version == data.version)
        .first()
    )
    if exists:
        raise HTTPException(status_code=409, detail="that version already exists")

    prompt = PromptVersion(name=data.name, version=data.version, template=data.template)
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return {"id": prompt.id}


@router.get("/prompts")
def list_prompts(db: Session = Depends(get_db)):
    rows = db.query(PromptVersion).order_by(PromptVersion.id.desc()).all()
    return [
        {"id": p.id, "name": p.name, "version": p.version, "template": p.template}
        for p in rows
    ]


@router.get("/prompts/compare")
def compare_versions(db: Session = Depends(get_db)):
    """Aggregate call count, avg latency, avg cost, and avg quality per prompt_version."""
    rows = (
        db.query(
            Trace.prompt_version,
            func.count(Span.id),
            func.avg(Span.latency_ms),
            func.avg(Span.cost_usd),
            func.avg(Span.quality_score),
        )
        .join(Span, Span.trace_id == Trace.id)
        .filter(Trace.prompt_version.isnot(None), Span.kind == "llm")
        .group_by(Trace.prompt_version)
        .all()
    )
    return [
        {
            "prompt_version": version,
            "spans": count,
            "avg_latency_ms": round(latency or 0, 1),
            "avg_cost_usd": round(cost or 0, 6),
            "avg_quality": round(quality, 2) if quality is not None else None,
        }
        for version, count, latency, cost, quality in rows
    ]
