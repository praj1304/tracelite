from fastapi import FastAPI

from . import models  # noqa: F401
from .db import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TraceLite")


@app.get("/health")
def health():
    return {"status": "ok"}
