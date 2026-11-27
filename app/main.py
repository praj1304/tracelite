from fastapi import FastAPI

from . import analytics, models, traces  # noqa: F401 (models registers SQLAlchemy tables)
from .db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TraceLite", description="Small LLM observability tool")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(traces.router)
app.include_router(analytics.router)
