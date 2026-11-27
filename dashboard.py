import html
import os

import httpx
import pandas as pd
import streamlit as st

BASE = os.getenv("TRACELITE_API", "http://localhost:8000")

st.set_page_config(
    page_title="TraceLite — LLM Observability",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

APPLE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg-canvas: #f5f5f7;
    --bg-surface: #ffffff;
    --bg-glass: rgba(255, 255, 255, 0.78);
    --text-primary: #1d1d1f;
    --text-secondary: #6e6e73;
    --border-subtle: rgba(0, 0, 0, 0.08);
    --accent-blue: #0071e3;
    --accent-grad: linear-gradient(135deg, #0071e3 0%, #5e5ce6 45%, #bf5af2 78%, #ff375f 100%);
    --hero-grad: radial-gradient(1100px 420px at 50% -10%, rgba(0, 113, 227, 0.14), rgba(191, 90, 242, 0.08) 45%, rgba(245, 245, 247, 0) 75%);
}

html, body, [class*="css"], .stApp {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "Segoe UI", sans-serif !important;
    background-color: var(--bg-canvas) !important;
    color: var(--text-primary) !important;
    -webkit-font-smoothing: antialiased;
}

.stApp {
    background-image: var(--hero-grad) !important;
}

#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    max-width: 1160px !important;
    padding-top: 2rem !important;
    padding-bottom: 4rem !important;
}

.tl-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.75rem 1.25rem;
    margin-bottom: 1.75rem;
    background: var(--bg-glass);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid var(--border-subtle);
    border-radius: 999px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
}

.tl-brand {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    font-weight: 600;
    font-size: 1rem;
    letter-spacing: -0.02em;
    color: var(--text-primary);
}

.tl-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--accent-grad);
    display: inline-block;
}

.tl-status {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.8rem;
    font-weight: 500;
    color: #1b7f37;
    background: rgba(52, 199, 89, 0.14);
    padding: 0.3rem 0.75rem;
    border-radius: 999px;
}

.tl-status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #34c759;
}

.tl-hero {
    text-align: center;
    padding: 1.35rem 1rem 2rem 1rem;
}

.tl-eyebrow {
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--accent-blue);
    margin-bottom: 0.5rem;
}

.tl-hero h1 {
    font-size: clamp(2.15rem, 4.1vw, 3.25rem) !important;
    font-weight: 700 !important;
    letter-spacing: -0.035em !important;
    line-height: 1.08 !important;
    margin: 0 0 0.75rem 0 !important;
    color: var(--text-primary);
}

.tl-gradient-text {
    background: var(--accent-grad);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.tl-subtitle {
    max-width: 640px;
    margin: 0 auto;
    font-size: 1.04rem;
    line-height: 1.5;
    color: var(--text-secondary);
}

.tl-kpi-card {
    position: relative;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 22px;
    padding: 1.25rem 1.35rem;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.04);
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.tl-kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.07);
}

.tl-kpi-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--accent-grad);
    opacity: 0.85;
}

.tl-kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--text-secondary);
    letter-spacing: 0.01em;
    margin-bottom: 0.4rem;
}

.tl-kpi-value {
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
    color: var(--text-primary);
    line-height: 1.15;
}

.tl-kpi-caption {
    margin-top: 0.35rem;
    font-size: 0.76rem;
    color: var(--text-secondary);
}

.tl-section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 1.85rem 0 0.75rem 0;
}

.tl-section-title {
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--text-primary);
    margin: 0;
}

.tl-section-meta {
    font-size: 0.84rem;
    color: var(--text-secondary);
}

.tl-empty-card {
    background: linear-gradient(135deg, rgba(52, 199, 89, 0.08), rgba(0, 113, 227, 0.06));
    border: 1px solid rgba(52, 199, 89, 0.22);
    border-radius: 20px;
    padding: 1.25rem 1.4rem;
    color: var(--text-primary);
    font-size: 0.94rem;
}

.tl-anomaly-card {
    background: linear-gradient(135deg, rgba(255, 59, 48, 0.07), rgba(255, 149, 0, 0.06));
    border: 1px solid rgba(255, 59, 48, 0.22);
    border-radius: 18px;
    padding: 0.95rem 1.2rem;
    margin-bottom: 0.65rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.tl-badge-warn {
    font-size: 0.78rem;
    font-weight: 600;
    color: #c9342b;
    background: rgba(255, 59, 48, 0.14);
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
}

div[data-testid="stDataFrame"], div[data-testid="stTable"], div[data-testid="stVegaLiteChart"] {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 20px;
    padding: 0.6rem;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.035);
}

div.stButton > button {
    background: var(--accent-blue) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 999px !important;
    padding: 0.5rem 1.15rem !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    box-shadow: 0 4px 14px rgba(0, 113, 227, 0.25) !important;
}

div.stButton > button:hover {
    background: #0077ed !important;
}

div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
    background-color: var(--bg-surface) !important;
    border-radius: 14px !important;
    border: 1px solid var(--border-subtle) !important;
}
</style>
"""

st.markdown(APPLE_CSS, unsafe_allow_html=True)


def get(path: str, params: dict | None = None):
    """Fetch JSON from the TraceLite API, showing a friendly UI error if unreachable."""
    try:
        resp = httpx.get(BASE + path, params=params, timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        st.error(
            f"Cannot reach the API at `{BASE}`. "
            "Start the backend in another terminal with: `uvicorn app.main:app --reload`"
        )
        st.stop()


def post(path: str, params: dict | None = None):
    """Send a POST action to the TraceLite API."""
    try:
        resp = httpx.post(BASE + path, params=params, timeout=60)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        st.error(f"Request failed: {exc}")
        return None


health = get("/health")
m = get("/metrics")

status_label = "API Online" if health.get("status") == "ok" else "API Degraded"
st.markdown(
    f"""
    <div class="tl-nav">
        <div class="tl-brand">
            <span class="tl-dot"></span>
            <span>TraceLite</span>
        </div>
        <div class="tl-status">
            <span class="tl-status-dot"></span>
            <span>{html.escape(status_label)}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="tl-hero">
        <div class="tl-eyebrow">LLM Observability &amp; Trace Intelligence</div>
        <h1>Every prompt, <span class="tl-gradient-text">crystal clear.</span></h1>
        <p class="tl-subtitle">
            Monitor nested retrieval and LLM spans, compare prompt versions, score answers
            with an LLM judge, and catch cost or latency spikes automatically.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 5 KPI bento cards
quality_display = f"{m['avg_quality']:.2f}" if m.get("avg_quality") is not None else "Not scored"
k1, k2, k3, k4, k5 = st.columns(5, gap="medium")
cards = [
    (k1, "Traces", f"{m['traces']:,}", "End-to-end requests"),
    (k2, "Spans", f"{m['spans']:,}", "Retrieval & LLM steps"),
    (k3, "Total Cost", f"${m['total_cost_usd']:.6f}", "Estimated USD spend"),
    (k4, "Avg Latency", f"{m['avg_latency_ms']:.1f} ms", "Mean span duration"),
    (k5, "Avg Quality", quality_display, "Judge score (1–5)"),
]
for col, label, value, caption in cards:
    with col:
        st.markdown(
            f"""
            <div class="tl-kpi-card">
                <div class="tl-kpi-label">{html.escape(label)}</div>
                <div class="tl-kpi-value">{html.escape(value)}</div>
                <div class="tl-kpi-caption">{html.escape(caption)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Action buttons + controls
st.write("")
b1, b2, b3 = st.columns([1.4, 1.4, 0.8], gap="medium")
with b1:
    if st.button("Score unscored answers with the judge", width="stretch"):
        res = post("/judge/run")
        if res is not None:
            st.success(f"Scored {res.get('judged', 0)} span(s).")
with b2:
    if st.button("Check alerts now", width="stretch"):
        res = post("/alerts/check")
        if res is not None:
            st.success(
                f"Anomalies: {res.get('anomalies', 0)} · Webhook sent: {res.get('webhook_sent', False)}"
            )
with b3:
    if st.button("Refresh", width="stretch"):
        st.rerun()

# Latency & Cost charts per LLM call
spans_df = pd.DataFrame(get("/spans?limit=300"))
if spans_df.empty:
    st.markdown(
        '<div class="tl-empty-card">No spans logged yet. Run <code>python seed.py</code> or <code>python example_app.py</code> to populate telemetry.</div>',
        unsafe_allow_html=True,
    )
else:
    llm_df = spans_df[spans_df["kind"] == "llm"].sort_values("id")
    if not llm_df.empty:
        left_chart, right_chart = st.columns(2, gap="large")
        with left_chart:
            st.markdown(
                '<div class="tl-section-head"><h2 class="tl-section-title">Latency per LLM call (ms)</h2></div>',
                unsafe_allow_html=True,
            )
            st.line_chart(llm_df.set_index("id")["latency_ms"])
        with right_chart:
            st.markdown(
                '<div class="tl-section-head"><h2 class="tl-section-title">Cost per LLM call (USD)</h2></div>',
                unsafe_allow_html=True,
            )
            st.line_chart(llm_df.set_index("id")["cost_usd"])

# Prompt Versions + Anomaly Alerts
col_prompts, col_anomalies = st.columns([1.15, 1.0], gap="large")

with col_prompts:
    st.markdown(
        '<div class="tl-section-head"><h2 class="tl-section-title">Prompt Versions</h2><span class="tl-section-meta">LLM spans grouped by version</span></div>',
        unsafe_allow_html=True,
    )
    compare = get("/prompts/compare")
    if compare:
        st.dataframe(pd.DataFrame(compare), width="stretch", hide_index=True)
    else:
        st.markdown(
            '<div class="tl-empty-card">No prompt versions in use yet.</div>',
            unsafe_allow_html=True,
        )

with col_anomalies:
    z_threshold = st.slider(
        "Anomaly z-score threshold",
        min_value=1.0,
        max_value=4.0,
        value=2.0,
        step=0.25,
    )
    st.markdown(
        f"""
        <div class="tl-section-head" style="margin-top:0.5rem;">
            <h2 class="tl-section-title">Anomalies</h2>
            <span class="tl-section-meta">z &gt; {z_threshold:.2f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    found = get("/alerts/anomalies", params={"z": z_threshold})
    if found:
        for item in found:
            span_id = html.escape(str(item["span_id"]))
            kind = html.escape(str(item.get("kind", "llm")))
            metric = html.escape(str(item["metric"]))
            value = html.escape(str(item.get("value", "")))
            z_val = html.escape(str(item["z"]))
            st.markdown(
                f"""
                <div class="tl-anomaly-card">
                    <div>
                        <div style="font-weight:600; font-size:0.95rem;">Span #{span_id} · {kind}</div>
                        <div style="font-size:0.82rem; color:#6e6e73;"><code>{metric}</code> = {value}</div>
                    </div>
                    <span class="tl-badge-warn">z = {z_val}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="tl-empty-card"><strong>All systems nominal.</strong> No anomalies detected above the selected threshold.</div>',
            unsafe_allow_html=True,
        )

# Recent traces with live filter
st.markdown(
    '<div class="tl-section-head"><h2 class="tl-section-title">Recent Traces</h2><span class="tl-section-meta">Latest 20</span></div>',
    unsafe_allow_html=True,
)
search_query = st.text_input(
    "Filter traces",
    placeholder="Filter by trace name or prompt version...",
    label_visibility="collapsed",
)
traces = get("/traces?limit=20")
if search_query.strip():
    q = search_query.strip().lower()
    traces = [
        t
        for t in traces
        if q in str(t.get("name", "")).lower()
        or q in str(t.get("prompt_version") or "").lower()
    ]
if traces:
    st.dataframe(pd.DataFrame(traces), width="stretch", hide_index=True)
else:
    st.markdown(
        '<div class="tl-empty-card">No matching traces found.</div>',
        unsafe_allow_html=True,
    )
