import html
import httpx
import streamlit as st

BASE = "http://localhost:8000"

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

/* Hide default Streamlit chrome for a cleaner product surface */
#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    max-width: 1120px !important;
    padding-top: 2rem !important;
    padding-bottom: 4rem !important;
}

/* Top navigation bar */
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

/* Hero section */
.tl-hero {
    text-align: center;
    padding: 1.5rem 1rem 2.25rem 1rem;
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
    font-size: clamp(2.2rem, 4.2vw, 3.35rem) !important;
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
    max-width: 620px;
    margin: 0 auto;
    font-size: 1.06rem;
    line-height: 1.5;
    color: var(--text-secondary);
    font-weight: 400;
}

/* Bento KPI cards */
.tl-kpi-card {
    position: relative;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 24px;
    padding: 1.5rem 1.6rem;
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
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--text-secondary);
    letter-spacing: 0.01em;
    margin-bottom: 0.45rem;
}

.tl-kpi-value {
    font-size: 2.25rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
    color: var(--text-primary);
    line-height: 1.15;
}

.tl-kpi-caption {
    margin-top: 0.45rem;
    font-size: 0.8rem;
    color: var(--text-secondary);
}

/* Section cards */
.tl-section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 2rem 0 0.85rem 0;
}

.tl-section-title {
    font-size: 1.45rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--text-primary);
    margin: 0;
}

.tl-section-meta {
    font-size: 0.85rem;
    color: var(--text-secondary);
}

.tl-empty-card {
    background: linear-gradient(135deg, rgba(52, 199, 89, 0.08), rgba(0, 113, 227, 0.06));
    border: 1px solid rgba(52, 199, 89, 0.22);
    border-radius: 20px;
    padding: 1.35rem 1.5rem;
    color: var(--text-primary);
    font-size: 0.95rem;
}

.tl-anomaly-card {
    background: linear-gradient(135deg, rgba(255, 59, 48, 0.07), rgba(255, 149, 0, 0.06));
    border: 1px solid rgba(255, 59, 48, 0.22);
    border-radius: 18px;
    padding: 1rem 1.25rem;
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

/* Restyle Streamlit dataframe & controls to match Apple surface */
div[data-testid="stDataFrame"], div[data-testid="stTable"] {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 20px;
    padding: 0.5rem;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.035);
}

div.stButton > button {
    background: var(--accent-blue) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 999px !important;
    padding: 0.45rem 1.15rem !important;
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


def fetch_json(path: str, params: dict | None = None):
    """Fetch JSON from the TraceLite API, showing a friendly UI error if unreachable."""
    try:
        resp = httpx.get(BASE + path, params=params, timeout=5)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPError as exc:
        st.error(
            f"Cannot reach TraceLite API at `{BASE}` ({exc}). "
            "Start the backend in another terminal with: "
            "`uvicorn app.main:app --reload`"
        )
        st.stop()


health = fetch_json("/health")
metrics = fetch_json("/metrics")
traces = fetch_json("/traces")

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
            Monitor span latency, token spend, and real-time cost or latency anomalies
            across your LLM pipelines in one calm workspace.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Top KPI bento row
c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    st.markdown(
        f"""
        <div class="tl-kpi-card">
            <div class="tl-kpi-label">Spans Logged</div>
            <div class="tl-kpi-value">{metrics["spans"]:,}</div>
            <div class="tl-kpi-caption">Individual LLM &amp; retrieval steps</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"""
        <div class="tl-kpi-card">
            <div class="tl-kpi-label">Total Spend (USD)</div>
            <div class="tl-kpi-value">${metrics["total_cost_usd"]:.6f}</div>
            <div class="tl-kpi-caption">Estimated from logged token usage</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"""
        <div class="tl-kpi-card">
            <div class="tl-kpi-label">Avg Latency</div>
            <div class="tl-kpi-value">{metrics["avg_latency_ms"]:.1f} ms</div>
            <div class="tl-kpi-caption">Mean execution time per span</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Controls bar
st.write("")
ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2.2, 2.0, 0.9], gap="medium")
with ctrl_col1:
    search_query = st.text_input(
        "Filter traces",
        placeholder="Search by trace name or prompt version...",
        label_visibility="collapsed",
    )
with ctrl_col2:
    z_threshold = st.slider(
        "Anomaly z-score threshold",
        min_value=1.0,
        max_value=4.0,
        value=2.0,
        step=0.25,
    )
with ctrl_col3:
    st.write("")
    if st.button("Refresh", use_container_width=True):
        st.rerun()

anomalies = fetch_json("/alerts/anomalies", params={"z": z_threshold})

filtered_traces = traces
if search_query.strip():
    q = search_query.strip().lower()
    filtered_traces = [
        t
        for t in traces
        if q in str(t.get("name", "")).lower()
        or q in str(t.get("prompt_version") or "").lower()
    ]

# Main bento content: Recent Traces + Anomaly Alerts
left_col, right_col = st.columns([1.45, 1.0], gap="large")

with left_col:
    st.markdown(
        f"""
        <div class="tl-section-head">
            <h2 class="tl-section-title">Recent Traces</h2>
            <span class="tl-section-meta">{len(filtered_traces)} shown</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if filtered_traces:
        st.dataframe(
            filtered_traces,
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "name": st.column_config.TextColumn("Trace Name"),
                "prompt_version": st.column_config.TextColumn("Prompt Version"),
            },
        )
    else:
        st.markdown(
            '<div class="tl-empty-card">No matching traces yet. Send a request via <code>POST /traces</code> or the Python SDK.</div>',
            unsafe_allow_html=True,
        )

with right_col:
    st.markdown(
        f"""
        <div class="tl-section-head">
            <h2 class="tl-section-title">Anomaly Alerts</h2>
            <span class="tl-section-meta">z &gt; {z_threshold:.2f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if anomalies:
        for item in anomalies:
            span_id = html.escape(str(item["span_id"]))
            metric = html.escape(str(item["metric"]))
            z_val = html.escape(str(item["z"]))
            st.markdown(
                f"""
                <div class="tl-anomaly-card">
                    <div>
                        <div style="font-weight:600; font-size:0.95rem;">Span #{span_id}</div>
                        <div style="font-size:0.82rem; color:#6e6e73;">Metric: <code>{metric}</code></div>
                    </div>
                    <span class="tl-badge-warn">z = {z_val}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="tl-empty-card"><strong>All systems nominal.</strong> No latency or cost spikes detected above the selected threshold.</div>',
            unsafe_allow_html=True,
        )
