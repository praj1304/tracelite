import json
import os
import re

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .db import get_db
from .models import Span

router = APIRouter()

JUDGE_PROMPT = """You are grading an AI assistant's answer.

Question: {question}
Answer: {answer}

Score the answer from 1 (bad) to 5 (excellent) for relevance and faithfulness.
Reply with JSON only: {{"score": <1-5>, "reason": "<one short sentence>"}}"""


def call_llm(prompt: str) -> str:
    """Call any OpenAI-compatible chat completions endpoint."""
    url = os.getenv("JUDGE_API_URL")
    key = os.getenv("JUDGE_API_KEY")
    model = os.getenv("JUDGE_MODEL", "gpt-4o-mini")
    r = httpx.post(
        url,
        headers={"Authorization": "Bearer " + key},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        },
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def parse_judgement(text: str) -> tuple[float, str]:
    """Extract JSON score (clamped to 1..5) and reason from model output."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    data = json.loads(match.group(0))
    score = max(1.0, min(5.0, float(data["score"])))
    return score, str(data.get("reason", ""))


def fallback_score(question: str, answer: str) -> tuple[float, str]:
    """Offline word-overlap heuristic so demos run without an API key (not a real judge)."""
    if not answer.strip():
        return 1.0, "empty answer (heuristic)"
    q_words = set(re.findall(r"\w+", question.lower()))
    a_words = set(re.findall(r"\w+", answer.lower()))
    overlap = len(q_words & a_words) / max(len(q_words), 1)
    score = 2 + 3 * min(overlap * 2, 1)
    return round(score, 1), "word overlap heuristic (no judge API configured)"


def judge_span(span: Span) -> tuple[float, str]:
    if os.getenv("JUDGE_API_URL") and os.getenv("JUDGE_API_KEY"):
        try:
            text = call_llm(
                JUDGE_PROMPT.format(question=span.input, answer=span.output)
            )
            return parse_judgement(text)
        except Exception as e:
            print("judge failed, using fallback:", e)
    return fallback_score(span.input, span.output)


@router.post("/judge/run")
def judge_unscored(limit: int = 20, db: Session = Depends(get_db)):
    spans = (
        db.query(Span)
        .filter(Span.quality_score.is_(None), Span.kind == "llm", Span.output != "")
        .limit(limit)
        .all()
    )
    for s in spans:
        s.quality_score, s.judge_reason = judge_span(s)
    db.commit()
    return {"judged": len(spans)}


@router.post("/judge/{span_id}")
def judge_one(span_id: int, db: Session = Depends(get_db)):
    span = db.get(Span, span_id)
    if span is None:
        raise HTTPException(status_code=404, detail="span not found")
    span.quality_score, span.judge_reason = judge_span(span)
    db.commit()
    return {
        "span_id": span.id,
        "quality_score": span.quality_score,
        "reason": span.judge_reason,
    }
