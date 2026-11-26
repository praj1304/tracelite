from fastapi import FastAPI

app = FastAPI(title="TraceLite")


@app.get("/health")
def health():
    return {"status": "ok"}
