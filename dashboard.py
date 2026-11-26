import httpx
import streamlit as st

BASE = "http://localhost:8000"


def fetch_json(path: str):
    """Fetch JSON from the TraceLite API, showing a friendly UI error if unreachable."""
    try:
        resp = httpx.get(BASE + path, timeout=5)
        resp.raise_for_status()
        return resp.json()
    except httpx.HTTPError as exc:
        st.error(
            f"Cannot reach TraceLite API at `{BASE}` ({exc}). "
            "Start the backend in another terminal with: "
            "`uvicorn app.main:app --reload`"
        )
        st.stop()


st.title("TraceLite")

m = fetch_json("/metrics")
c1, c2, c3 = st.columns(3)
c1.metric("Spans logged", m["spans"])
c2.metric("Total cost (USD)", m["total_cost_usd"])
c3.metric("Avg latency (ms)", m["avg_latency_ms"])

st.subheader("Recent traces")
st.table(fetch_json("/traces"))

st.subheader("Anomalies")
found = fetch_json("/alerts/anomalies")
if found:
    st.table(found)
else:
    st.write("No anomalies found.")
