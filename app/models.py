from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text

from .db import Base


def _utc_now():
    return datetime.now(timezone.utc)


class Trace(Base):
    """One user request (e.g., a full RAG question) grouping one or more spans."""

    __tablename__ = "traces"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    prompt_version = Column(String, nullable=True)
    created_at = Column(DateTime, default=_utc_now)


class Span(Base):
    """One step inside a trace (retrieval or LLM call)."""

    __tablename__ = "spans"

    id = Column(Integer, primary_key=True)
    trace_id = Column(Integer, ForeignKey("traces.id"))
    kind = Column(String, default="llm")
    model = Column(String, nullable=True)
    input = Column(Text, default="")
    output = Column(Text, default="")
    latency_ms = Column(Float, default=0)
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    cost_usd = Column(Float, default=0)
    quality_score = Column(Float, nullable=True)  # filled in by the judge
    judge_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utc_now)


class PromptVersion(Base):
    """Stored prompt template version for tracking and comparison."""

    __tablename__ = "prompt_versions"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    version = Column(String)
    template = Column(Text)
    created_at = Column(DateTime, default=_utc_now)
