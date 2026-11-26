import httpx
import streamlit as st

BASE = "http://localhost:8000"

st.title("TraceLite")

m = httpx.get(BASE + "/metrics").json()
c1, c2, c3 = st.columns(3)
c1.metric("Spans logged", m["spans"])
c2.metric("Total cost (USD)", m["total_cost_usd"])
c3.metric("Avg latency (ms)", m["avg_latency_ms"])

st.subheader("Recent traces")
st.table(httpx.get(BASE + "/traces").json())

st.subheader("Anomalies")
found = httpx.get(BASE + "/alerts/anomalies").json()
if found:
    st.table(found)
else:
    st.write("No anomalies found.")
