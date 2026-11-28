import html
import os

import httpx
import pandas as pd
import streamlit as st

BASE = os.getenv("TRACELITE_API", "http://localhost:8000")

st.set_page_config(
    page_title="TraceLite — LLM Evaluation & Observability",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Confident AI–inspired design system ─────────────────────────────────────
# Dark obsidian canvas, electric-indigo accent, glassmorphism cards, neon glow
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    /* Canvas */
    --bg-canvas:   #09090b;
    --bg-surface:  #18181b;
    --bg-elevated: #27272a;
    /* Text */
    --text-primary:   #f4f4f5;
    --text-secondary: #a1a1aa;
    --text-muted:     #71717a;
    /* Accent */
    --indigo:      #6366f1;
    --indigo-glow: rgba(99, 102, 241, 0.25);
    --cyan:        #38bdf8;
    --emerald:     #34d399;
    --amber:       #fbbf24;
    --rose:        #f87171;
    /* Borders */
    --border:       rgba(255,255,255,0.08);
    --border-glow:  rgba(99,102,241,0.45);
    /* Gradients */
    --hero-grad: radial-gradient(ellipse 900px 420px at 50% -60px,
                   rgba(99,102,241,0.18) 0%,
                   rgba(56,189,248,0.07) 45%,
                   transparent 75%);
    --card-grad: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(56,189,248,0.04));
    --tag-grad:  linear-gradient(90deg, #6366f1, #38bdf8);
}

/* ── Base ─────────────────────────────────────────────────────────────────── */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: var(--bg-canvas) !important;
    color: var(--text-primary) !important;
    -webkit-font-smoothing: antialiased;
}
.stApp {
    background-image: var(--hero-grad) !important;
}
#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden; height: 0;
}
.block-container {
    max-width: 1200px !important;
    padding-top: 1.75rem !important;
    padding-bottom: 5rem !important;
}

/* ── Navbar ───────────────────────────────────────────────────────────────── */
.tl-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.7rem 1.4rem;
    margin-bottom: 2rem;
    background: rgba(24,24,27,0.75);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border);
    border-radius: 12px;
    box-shadow: 0 0 0 1px var(--border);
}
.tl-logo {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.tl-logo-icon {
    width: 28px;
    height: 28px;
    background: linear-gradient(135deg, #6366f1, #38bdf8);
    border-radius: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    line-height: 1;
    color: #fff;
    font-weight: 700;
    box-shadow: 0 0 12px rgba(99,102,241,0.5);
}
.tl-logo-text {
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text-primary);
}
.tl-logo-text span {
    color: var(--indigo);
}
.tl-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: var(--emerald);
    background: rgba(52,211,153,0.1);
    border: 1px solid rgba(52,211,153,0.25);
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
}
.tl-status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--emerald);
    box-shadow: 0 0 6px var(--emerald);
}

/* ── Hero ─────────────────────────────────────────────────────────────────── */
.tl-hero {
    text-align: center;
    padding: 2rem 1rem 2.5rem;
}
.tl-tag {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    background: var(--tag-grad);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    border: 1px solid rgba(99,102,241,0.3);
    padding: 0.25rem 0.8rem;
    border-radius: 999px;
    margin-bottom: 1rem;
}
.tl-h1 {
    font-size: clamp(2rem, 4vw, 3.4rem);
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1.08;
    margin: 0 0 1rem 0;
    color: var(--text-primary);
}
.tl-h1 .hi { color: var(--indigo); }
.tl-h1 .hc { color: var(--cyan); }
.tl-sub {
    max-width: 600px;
    margin: 0 auto;
    font-size: 1.02rem;
    line-height: 1.65;
    color: var(--text-secondary);
    font-weight: 400;
}

/* ── KPI Cards ────────────────────────────────────────────────────────────── */
.tl-kpi {
    background: var(--card-grad);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.25rem 1.4rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.tl-kpi:hover {
    border-color: rgba(99,102,241,0.4);
    box-shadow: 0 0 24px rgba(99,102,241,0.12);
}
.tl-kpi-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.4rem;
}
.tl-kpi-value {
    font-size: 1.9rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
    font-family: 'Inter', sans-serif;
    color: var(--text-primary);
}
.tl-kpi-value.accent { color: var(--indigo); }
.tl-kpi-value.cyan   { color: var(--cyan); }
.tl-kpi-value.emerald{ color: var(--emerald); }
.tl-kpi-sub {
    margin-top: 0.3rem;
    font-size: 0.74rem;
    color: var(--text-muted);
}
.tl-kpi-glow {
    position: absolute;
    top: -30px; right: -30px;
    width: 90px; height: 90px;
    border-radius: 50%;
    background: var(--indigo-glow);
    filter: blur(28px);
}

/* ── Section headers ──────────────────────────────────────────────────────── */
.tl-sec {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 2.25rem 0 0.9rem;
}
.tl-sec-title {
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text-primary);
}
.tl-sec-meta {
    font-size: 0.75rem;
    color: var(--text-muted);
    font-family: 'JetBrains Mono', monospace;
}

/* ── Anomaly cards ────────────────────────────────────────────────────────── */
.tl-anom {
    background: rgba(248,113,113,0.06);
    border: 1px solid rgba(248,113,113,0.2);
    border-radius: 10px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.tl-anom-title {
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--text-primary);
}
.tl-anom-meta {
    font-size: 0.75rem;
    color: var(--text-muted);
    font-family: 'JetBrains Mono', monospace;
    margin-top: 0.1rem;
}
.tl-badge-warn {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--rose);
    background: rgba(248,113,113,0.12);
    border: 1px solid rgba(248,113,113,0.25);
    padding: 0.22rem 0.6rem;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    white-space: nowrap;
}
.tl-ok {
    background: rgba(52,211,153,0.07);
    border: 1px solid rgba(52,211,153,0.2);
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    font-size: 0.88rem;
    color: var(--emerald);
}

/* ── Buttons ──────────────────────────────────────────────────────────────── */
div.stButton > button {
    background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.5rem 1.1rem !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 0 16px rgba(99,102,241,0.3) !important;
    transition: box-shadow 0.2s !important;
}
div.stButton > button:hover {
    box-shadow: 0 0 24px rgba(99,102,241,0.5) !important;
}

/* ── Inputs / Sliders ─────────────────────────────────────────────────────── */
div[data-baseweb="input"] > div {
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
}
div[data-baseweb="input"] input {
    color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.84rem !important;
}
div[data-baseweb="slider"] div[role="slider"] {
    background: var(--indigo) !important;
}

/* ── Dataframes / charts ──────────────────────────────────────────────────── */
div[data-testid="stDataFrame"],
div[data-testid="stTable"],
div[data-testid="stVegaLiteChart"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    overflow: hidden;
}

/* ── Divider ──────────────────────────────────────────────────────────────── */
.tl-divider {
    height: 1px;
    background: var(--border);
    margin: 1.5rem 0;
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ─── Helpers ─────────────────────────────────────────────────────────────────
def api_get(path: str, params: dict | None = None):
    try:
        r = httpx.get(BASE + path, params=params, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception:
        st.error(
            f"**Cannot reach TraceLite API** at `{BASE}`.\n\n"
            "Start the backend first:\n```bash\nuvicorn app.main:app --reload\n```"
        )
        st.stop()


def api_post(path: str, params: dict | None = None):
    try:
        r = httpx.post(BASE + path, params=params, timeout=60)
        r.raise_for_status()
        return r.json()
    except Exception as exc:
        st.error(f"Request failed: `{exc}`")
        return None


# ─── Fetch data ───────────────────────────────────────────────────────────────
health = api_get("/health")
m      = api_get("/metrics")

# ─── Navbar ───────────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <div class="tl-nav">
        <div class="tl-logo">
            <div class="tl-logo-icon">⬡</div>
            <div class="tl-logo-text">Trace<span>Lite</span></div>
        </div>
        <div class="tl-status-pill">
            <span class="tl-status-dot"></span>
            {"API Online" if health.get("status") == "ok" else "API Degraded"}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="tl-hero">
        <div class="tl-tag">LLM Evaluation &amp; Observability · YC W25</div>
        <div class="tl-h1">
            Catch every <span class="hi">failure.</span><br>
            Ship <span class="hc">better</span> AI.
        </div>
        <p class="tl-sub">
            TraceLite tracks every retrieval and LLM span across your pipeline—latency,
            token spend, quality scores, and anomalies—so your team can compare prompt
            versions and fix regressions before they reach production.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── 5 KPI bento cards ────────────────────────────────────────────────────────
quality_val = f"{m['avg_quality']:.2f} / 5" if m.get("avg_quality") is not None else "—"
kpis = [
    ("Traces",        f"{m['traces']:,}",             "",       "End-to-end requests"),
    ("Spans",         f"{m['spans']:,}",              "accent", "Retrieval + LLM steps"),
    ("Total Spend",   f"${m['total_cost_usd']:.6f}",  "cyan",   "Estimated USD cost"),
    ("Avg Latency",   f"{m['avg_latency_ms']:.1f} ms","",       "Mean span duration"),
    ("Avg Quality",   quality_val,                    "emerald","Judge score (1–5)"),
]
cols = st.columns(5, gap="medium")
for col, (label, value, cls, caption) in zip(cols, kpis):
    with col:
        st.markdown(
            f"""
            <div class="tl-kpi">
                <div class="tl-kpi-glow"></div>
                <div class="tl-kpi-label">{html.escape(label)}</div>
                <div class="tl-kpi-value {cls}">{html.escape(value)}</div>
                <div class="tl-kpi-sub">{html.escape(caption)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown('<div class="tl-divider"></div>', unsafe_allow_html=True)

# ─── Action buttons ───────────────────────────────────────────────────────────
b1, b2, b3, _ = st.columns([1.5, 1.5, 1, 2.5], gap="small")
with b1:
    if st.button("▶  Run judge on unscored spans", width="stretch"):
        res = api_post("/judge/run")
        if res:
            st.success(f"Scored **{res.get('judged', 0)}** span(s) with the judge.")
with b2:
    if st.button("⚡  Check anomaly alerts", width="stretch"):
        res = api_post("/alerts/check")
        if res:
            st.success(
                f"**{res.get('anomalies', 0)}** anomaly/anomalies · "
                f"Webhook sent: `{res.get('webhook_sent', False)}`"
            )
with b3:
    if st.button("↺  Refresh", width="stretch"):
        st.rerun()

st.markdown('<div class="tl-divider"></div>', unsafe_allow_html=True)

# ─── Latency + cost charts ────────────────────────────────────────────────────
spans_raw = api_get("/spans?limit=300")
spans_df  = pd.DataFrame(spans_raw) if spans_raw else pd.DataFrame()

if not spans_df.empty:
    llm_df = spans_df[spans_df["kind"] == "llm"].sort_values("id")
    if not llm_df.empty:
        st.markdown(
            '<div class="tl-sec"><span class="tl-sec-title">Latency &amp; Cost — LLM spans</span>'
            '<span class="tl-sec-meta">last 300 spans</span></div>',
            unsafe_allow_html=True,
        )
        ch1, ch2 = st.columns(2, gap="large")
        with ch1:
            st.line_chart(
                llm_df.set_index("id")["latency_ms"],
                color="#6366f1",
            )
        with ch2:
            st.line_chart(
                llm_df.set_index("id")["cost_usd"],
                color="#38bdf8",
            )

st.markdown('<div class="tl-divider"></div>', unsafe_allow_html=True)

# ─── Prompt version comparison + anomalies ────────────────────────────────────
left, right = st.columns([1.2, 1.0], gap="large")

with left:
    st.markdown(
        '<div class="tl-sec">'
        '<span class="tl-sec-title">Prompt Version Comparison</span>'
        '<span class="tl-sec-meta">GET /prompts/compare</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    compare = api_get("/prompts/compare")
    if compare:
        df_cmp = pd.DataFrame(compare)
        st.dataframe(
            df_cmp,
            width="stretch",
            hide_index=True,
            column_config={
                "prompt_version":  st.column_config.TextColumn("Version"),
                "spans":           st.column_config.NumberColumn("Spans"),
                "avg_latency_ms":  st.column_config.NumberColumn("Avg Latency (ms)", format="%.1f"),
                "avg_cost_usd":    st.column_config.NumberColumn("Avg Cost ($)", format="%.6f"),
                "avg_quality":     st.column_config.NumberColumn("Avg Quality", format="%.2f"),
            },
        )
    else:
        st.markdown(
            '<div class="tl-ok">No prompt versions logged yet — run <code>python seed.py</code> to populate demo data.</div>',
            unsafe_allow_html=True,
        )

with right:
    z_threshold = st.slider(
        "Anomaly z-score threshold", min_value=1.0, max_value=4.0, value=2.0, step=0.25
    )
    st.markdown(
        f'<div class="tl-sec" style="margin-top:0.6rem;">'
        f'<span class="tl-sec-title">Anomaly Alerts</span>'
        f'<span class="tl-sec-meta">z &gt; {z_threshold:.2f}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    found = api_get("/alerts/anomalies", params={"z": z_threshold})
    if found:
        for item in found:
            sid     = html.escape(str(item["span_id"]))
            kind    = html.escape(str(item.get("kind", "llm")))
            metric  = html.escape(str(item["metric"]))
            value   = html.escape(str(item.get("value", "")))
            z_val   = html.escape(str(item["z"]))
            st.markdown(
                f"""
                <div class="tl-anom">
                    <div>
                        <div class="tl-anom-title">Span #{sid} · {kind}</div>
                        <div class="tl-anom-meta">{metric} = {value}</div>
                    </div>
                    <span class="tl-badge-warn">z = {z_val}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            '<div class="tl-ok">✓ All clear — no anomalies above the threshold.</div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="tl-divider"></div>', unsafe_allow_html=True)

# ─── Recent traces with filter ────────────────────────────────────────────────
st.markdown(
    '<div class="tl-sec">'
    '<span class="tl-sec-title">Recent Traces</span>'
    '<span class="tl-sec-meta">GET /traces?limit=20</span>'
    '</div>',
    unsafe_allow_html=True,
)
query = st.text_input(
    "Filter", placeholder="Filter by trace name or prompt version…",
    label_visibility="collapsed"
)
traces = api_get("/traces?limit=20")
if query.strip():
    q = query.strip().lower()
    traces = [
        t for t in traces
        if q in str(t.get("name", "")).lower()
        or q in str(t.get("prompt_version") or "").lower()
    ]
if traces:
    st.dataframe(
        pd.DataFrame(traces),
        width="stretch",
        hide_index=True,
        column_config={
            "id":             st.column_config.NumberColumn("ID", width="small"),
            "name":           st.column_config.TextColumn("Trace Name"),
            "prompt_version": st.column_config.TextColumn("Version"),
            "created_at":     st.column_config.TextColumn("Created At"),
        },
    )
else:
    st.markdown(
        '<div class="tl-ok">No matching traces. Try <code>python seed.py</code> or <code>python example_app.py</code>.</div>',
        unsafe_allow_html=True,
    )
