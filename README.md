# TraceLite

A lightweight LLM observability and trace-evaluation tool for tracking LLM calls—what was sent, how long each step took, token counts, and estimated cost—inspired by **Confident AI** (YC W25).
<img width="1911" height="901" alt="image" src="https://github.com/user-attachments/assets/b53831ff-f60a-453c-858d-a0cb162ed44b" />

I'm building this for the CloudCosmos 'Clone & Elevate' hiring task. I picked LLM observability and evaluation because production AI agents fail silently without per-span latency, cost, and quality visibility.

## What works so far

- `GET /health` health check endpoint
- `POST /traces` to ingest a trace with one or more spans and estimate per-span USD cost
- `GET /traces` to list recent traces and `GET /metrics` for span count, total cost, and average latency
- `GET /alerts/anomalies` z-score anomaly detection on span latency and cost
- Python `@trace(...)` SDK decorator (`sdk/tracelite.py`) that fails open so tracing never breaks the caller's app
- Streamlit dashboard (`dashboard.py`) displaying metrics, recent traces, and anomalies
- Pytest API test suite (`tests/test_api.py`) and `Dockerfile`

## What I'm adding next

- Prompt versions table and an endpoint comparing latency, cost, and quality across `prompt_version`
- LLM-as-judge scoring of traced answers (1–5 relevance and faithfulness), inspired by Confident AI's trace-to-eval workflow
- Robust anomaly detection (median + MAD or rolling baseline window instead of global mean/pstdev)
- Postgres, `docker-compose`, and GitHub Actions CI

## Run it

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
streamlit run dashboard.py
```

Run tests:

```bash
pytest
```

## Notes

- Cost estimation currently uses a static per-1k-token price lookup (`PRICES` in `app/main.py`) and the SDK estimates token counts as `len // 4` until real provider usage metadata is wired in.
- Uses SQLite (`tracelite.db`) for local development; designed to swap to Postgres later.
- AI assistance was used for boilerplate and debugging; architecture, validation, and testing were reviewed and verified locally.
