from __future__ import annotations

import json
import os
from urllib.request import urlopen

import pandas as pd
import streamlit as st


API_URL = os.getenv("SMARTGUARD_API_URL", "http://localhost:8000")


def fetch(path: str):
    with urlopen(f"{API_URL}{path}", timeout=5) as response:
        return json.load(response)


st.set_page_config(page_title="SmartGuard AI", page_icon="⚙️", layout="wide")
st.title("SmartGuard AI")
st.caption("Supervision explicable du moteur M-01")

try:
    stats = fetch("/summary")
    measurements = pd.DataFrame(fetch("/measurements?limit=600"))
    alerts = pd.DataFrame(fetch("/alerts?limit=100"))
except Exception as exc:
    st.error(f"API indisponible : {exc}")
    st.stop()

columns = st.columns(4)
columns[0].metric("Mesures récentes", stats["measurements"])
columns[1].metric("Alertes", stats["alerts"])
columns[2].metric("Critiques", stats["critical"])
columns[3].metric("Score maximal", stats["max_score"])

if not measurements.empty:
    measurements["timestamp"] = pd.to_datetime(measurements["timestamp"])
    measurements = measurements.sort_values("timestamp")
    st.subheader("Mesures et score d'anomalie")
    st.line_chart(measurements.set_index("timestamp")[["temperature_c", "vibration_mm_s", "anomaly_score"]])

st.subheader("Historique des alertes")
if alerts.empty:
    st.info("Aucune alerte enregistrée")
else:
    st.dataframe(
        alerts[["timestamp", "machine_id", "severity", "anomaly_score", "explanation"]],
        use_container_width=True,
        hide_index=True,
    )

