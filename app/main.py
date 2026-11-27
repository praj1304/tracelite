from fastapi import FastAPI

from . import (
    alerts,
    analytics,
    judge,
    models,  # noqa: F401 (importing this registers the tables)
    prompts,
    traces,
)
from .db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TraceLite", description="Small LLM observability tool")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(traces.router)
app.include_router(analytics.router)
app.include_router(prompts.router)
app.include_router(judge.router)
app.include_router(alerts.router)
