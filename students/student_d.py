"""Student D TOR page: display-only client for the independent FastAPI service."""

from __future__ import annotations

import os

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

DEFAULT_API_URL = "https://three6120-26sp-at3-group06-studentd.onrender.com"
API_URL = (os.getenv("STUDENT_D_API_URL") or DEFAULT_API_URL).rstrip("/")
LABELS = ["Strong Sell", "Sell", "Hold", "Buy", "Strong Buy"]
COLORS = {"Strong Sell": "#b91c1c", "Sell": "#ea580c", "Hold": "#64748b",
          "Buy": "#059669", "Strong Buy": "#047857"}


def _get(path: str) -> dict:
    response = requests.get(f"{API_URL}{path}", timeout=60)
    response.raise_for_status()
    return response.json()


def _post(path: str, token: str) -> dict:
    payload = {"token": token, **({"forecast_horizon": 7} if path == "/predict" else {})}
    response = requests.post(f"{API_URL}{path}", json=payload, timeout=60)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=300, show_spinner=False)
def load_prediction(token: str) -> dict:
    return _post("/predict", token)


@st.cache_data(ttl=300, show_spinner=False)
def load_owned_features(token: str) -> dict:
    return _post("/features", token)


@st.cache_data(ttl=1800, show_spinner=False)
def load_metadata() -> dict:
    return _get("/model-metadata")


def _volume_chart(market: pd.DataFrame | None) -> None:
    """Descriptive historical volume only; no model prediction in Streamlit."""
    if market is None or market.empty or len(market) < 20:
        return
    df = market.sort_values("date").copy()
    df["date"] = pd.to_datetime(df["date"], utc=True)
    df = df[df.date + pd.Timedelta(days=1) <= pd.Timestamp.now(tz="UTC")]
    df["SMA20Volume"] = df.volume.rolling(20, min_periods=20).mean()
    df["RelativeVolume"] = df.volume / df.SMA20Volume.replace(0, float("nan"))
    fig = go.Figure()
    recent = df.tail(90)
    fig.add_trace(go.Bar(x=recent.date, y=recent.volume, name="Closed-day volume", marker_color="#bbf7d0"))
    fig.add_trace(go.Scatter(x=recent.date, y=recent.SMA20Volume, name="SMA20(Volume)",
                             line=dict(color="#047857", width=2)))
    fig.update_layout(title="Historical volume participation (descriptive, not forecast)",
                      height=340, margin=dict(l=15, r=15, t=45, b=15))
    st.plotly_chart(fig, use_container_width=True)


def render_student_d_page(token: str) -> None:
    st.header(f"🟩 Trading Opportunity Rating — {token}")
    st.caption("Kang Fu · 24998534 · Optuna-tuned LightGBM multiclass · forecast at t+7")
    st.write("The five classes summarize a formula-based market signal. They are not personalised buy/sell advice.")
    _volume_chart(st.session_state.get("df_market"))
    if not API_URL:
        st.warning("Student D API URL is not configured. Set `STUDENT_D_API_URL` in the Streamlit deployment. No forecast is shown.")
        return

    try:
        result = load_prediction(token)
    except (requests.RequestException, ValueError) as exc:
        st.error(f"Student D prediction service unavailable ({type(exc).__name__}). Historical chart remains available; no substitute prediction is shown.")
        return

    label = result.get("prediction")
    if label not in LABELS:
        st.error("The API returned an unrecognised TOR class; no forecast is shown.")
        return
    confidence = float(result.get("confidence", 0))
    col1, col2, col3 = st.columns(3)
    col1.metric("7-day recommendation", label)
    col2.metric("Model confidence", f"{confidence:.1%}")
    col3.metric("Target date (UTC)", result.get("forecast_date", "n/a"))
    st.caption(f"Input closed candle: {result.get('prediction_date', 'n/a')} UTC · Source: live Kraken + peer feature APIs")
    if result.get("degraded"):
        st.warning("Degraded forecast: one or more peer features were unavailable or stale. Confidence is not reliability-adjusted; treat this result cautiously.")
        for warning in result.get("warnings", []):
            st.caption(f"• {warning}")

    probabilities = result.get("class_probabilities", {})
    if probabilities:
        fig = go.Figure(go.Bar(x=LABELS, y=[probabilities.get(name, 0) for name in LABELS],
                               marker_color=[COLORS[name] for name in LABELS]))
        fig.update_layout(title="Predicted class probabilities", yaxis_title="Probability", yaxis_range=[0, 1],
                          height=310, margin=dict(l=15, r=15, t=45, b=15))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Inputs and ownership")
    features = result.get("features", {})
    sources = result.get("feature_sources", {})
    st.dataframe(pd.DataFrame([{"Feature": key, "Value": value, "Source": sources.get(key, "unknown")}
                               for key, value in features.items()]), hide_index=True, use_container_width=True)
    try:
        owned = load_owned_features(token)
        own = owned.get("features", {})
        st.caption(f"Student D-owned features: SMA20(Volume)={own.get('SMA20Volume', float('nan')):,.3f}; RelativeVolume={own.get('RelativeVolume', float('nan')):.3f}.")
    except (requests.RequestException, ValueError):
        st.info("Owned-feature endpoint is temporarily unavailable.")

    try:
        meta = load_metadata()
        gain = meta.get("feature_importance_gain", {})
        if gain:
            importance = pd.DataFrame({"Feature": list(gain), "Gain": list(gain.values())}).sort_values("Gain")
            fig = go.Figure(go.Bar(y=importance.Feature, x=importance.Gain, orientation="h",
                                   marker_color="#059669"))
            fig.update_layout(title="LightGBM feature importance (training gain, not causal effect)",
                              height=330, margin=dict(l=15, r=15, t=45, b=15))
            st.plotly_chart(fig, use_container_width=True)
        test = meta.get("test_metrics", {})
        if test:
            st.caption(f"Held-out 2026 macro-F1: {test.get('macro_f1', float('nan')):.3f}; persistence baseline: {test.get('persistence_macro_f1', float('nan')):.3f}. Interpret the signal with this limitation in mind.")
    except (requests.RequestException, ValueError):
        st.info("Model metadata and feature importance are temporarily unavailable.")
