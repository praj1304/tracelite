# TraceLite

> **Lightweight LLM Evaluation & Observability** — inspired by [Confident AI](https://www.confident-ai.com/) (YC W25)

TraceLite gives AI engineering teams per-span visibility into every LLM and retrieval step in their pipeline: latency, token usage, cost, quality scores, and automatic anomaly alerts. Built for the CloudCosmos *Clone & Elevate* hiring task.

---

## Why TraceLite?

Production LLM apps fail silently. Teams have no easy way to compare two prompt versions, spot a latency spike in a multi-step RAG pipeline, or know whether the model's answers are getting worse after a change. TraceLite solves that with a lightweight REST API, an intelligent judge, and a clean dark dashboard inspired by Confident AI.

---

## What it does

### Core — The Clone
| Endpoint | Description |
|---|---|
| `GET /health` | Health check |
| `POST /traces` | Ingest a trace with one or more nested spans (`retrieval` and `llm` kinds) |
| `GET /traces` | List recent traces |
| `GET /traces/{id}` | Inspect a single trace with all its spans |
| `GET /metrics` | Aggregate: trace count, span count, total cost, avg latency, avg quality |
| `GET /spans` | Flat span list for charting |

### Elevate — Enhancements
| Feature | Endpoint | Detail |
|---|---|---|
| **Prompt version comparison** | `GET /prompts/compare` | Group average latency, cost, and quality by `prompt_version` |
| **Prompt store** | `POST /prompts`, `GET /prompts` | Store and retrieve versioned templates |
| **LLM-as-judge scoring** | `POST /judge/run`, `POST /judge/{span_id}` | Scores answers 1–5 for relevance & faithfulness via any OpenAI-compatible endpoint; falls back to a word-overlap heuristic when no API key is set |
| **Anomaly detection** | `GET /alerts/anomalies?z=2.0` | Z-score spike detection on latency and cost, comparing `llm` and `retrieval` spans separately |
| **Webhook alerts** | `POST /alerts/check` | Runs anomaly detection and optionally POSTs to `ALERT_WEBHOOK_URL` |

---

## Dashboard

A Confident AI–inspired dark dashboard (`dashboard.py`) built with Streamlit:

- **Obsidian canvas** (`#09090b`) with electric-indigo accent (`#6366f1`) and cyan highlights (`#38bdf8`)
- **5 live KPI cards**: Traces, Spans, Total Spend, Avg Latency, Avg Quality
- **Latency & cost line charts** across LLM spans
- **Prompt version comparison table** with per-version latency, cost, and quality
- **Anomaly alert panel** with adjustable z-score threshold slider
- **Recent traces filter** with monospace JetBrains Mono text
- One-click **Judge** and **Alert check** action buttons

---

## Quick start

```bash
# 1 — Install backend deps
pip install -r requirements.txt

# 2 — Start the API (auto-reloads on file changes)
uvicorn app.main:app --reload
# → http://localhost:8000/docs for interactive API docs

# 3 — Seed demo data (63 synthetic traces across v1/v2 with cost spikes)
python seed.py

# 4 — Install dashboard deps and open
pip install -r requirements-dashboard.txt
streamlit run dashboard.py
```

Run tests:
```bash
pytest          # 11 tests, all passing
```

With Docker + Postgres:
```bash
docker compose up --build
```

---

## Python SDK

```python
from sdk.tracelite import trace, RagTrace

# Simple decorator
@trace("my-llm", model="gpt-4o-mini", prompt_version="v2")
def ask(question):
    return llm_call(question)   # any LLM call

# Multi-step RAG trace
t = RagTrace("rag-answer", prompt_version="v2")
with t.step("retrieval", input=question) as s:
    s["output"] = vector_search(question)
with t.step("llm", model="gpt-4o-mini", input=question) as s:
    s["output"] = llm_call(question, context=s["output"])
t.send()
```

The SDK **fails open**: if the TraceLite collector is unreachable, the wrapped function runs normally and tracing is silently skipped.

---

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./tracelite.db` | Postgres in production |
| `JUDGE_API_URL` | _(none)_ | OpenAI-compatible chat completions URL |
| `JUDGE_API_KEY` | _(none)_ | API key for the judge |
| `JUDGE_MODEL` | `gpt-4o-mini` | Model used for judging |
| `ALERT_WEBHOOK_URL` | _(none)_ | POST target for anomaly notifications |
| `TRACELITE_API` | `http://localhost:8000` | API base URL used by the SDK and dashboard |

---

## Project structure

```
tracelite/
├── app/
│   ├── main.py        # FastAPI app + router registration
│   ├── db.py          # SQLAlchemy engine (SQLite / Postgres)
│   ├── models.py      # Trace, Span, PromptVersion
│   ├── traces.py      # POST /traces, GET /traces, GET /traces/{id}
│   ├── analytics.py   # GET /metrics, GET /spans, GET /alerts/anomalies
│   ├── prompts.py     # POST /prompts, GET /prompts/compare
│   ├── judge.py       # POST /judge/run, POST /judge/{span_id}
│   └── alerts.py      # POST /alerts/check + webhook
├── sdk/
│   └── tracelite.py   # @trace decorator + RagTrace context manager
├── tests/
│   ├── test_traces.py
│   ├── test_prompts.py
│   └── test_judge.py
├── dashboard.py       # Streamlit dark dashboard
├── seed.py            # Demo data generator
├── example_app.py     # SDK usage demo
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/ci.yml
```

---

## Known limitations & next steps

- **Token counts** in the SDK are rough `len // 4` estimates until provider API usage metadata is wired in.
- **Cost lookup** uses a hardcoded `PRICES` table in `app/traces.py`.
- **Anomaly detection** uses a global z-score; median/MAD or a rolling window would be more robust.
- `seed.py` data is fully synthetic for demo purposes.
- No authentication or multi-project isolation yet.

---

> AI assistance was used for boilerplate and debugging. Architecture, verification, and all tests were reviewed and run locally.
