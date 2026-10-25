"""Student C display-only HTTP client. No model is loaded or evaluated here."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import math
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

DEFAULT_API_URL = "https://group06-studentc-api-test.onrender.com"
FEATURES = ["MA5", "MA20", "Return20"]
LABELS = ["Strong Downtrend", "Downtrend", "Sideways", "Uptrend", "Strong Uptrend"]
TOKENS = {"BTC", "ETH", "XRP", "SOL", "DOGE", "XMR", "XLM", "TRX"}


class APIError(ValueError):
    """A response cannot safely be displayed as a forecast."""


class DegradedResponse(Exception):
    def __init__(self, body):
        self.body = body


def api_url():
    return os.getenv("STUDENT_C_API_URL", DEFAULT_API_URL).strip().rstrip("/")


def request_timeout():
    try:
        value = float(os.getenv("STUDENT_C_REQUEST_TIMEOUT_SECONDS", "150"))
        if not math.isfinite(value) or not 5 <= value <= 180:
            raise ValueError
        return value
    except ValueError as exc:
        raise APIError("STUDENT_C_REQUEST_TIMEOUT_SECONDS must be between 5 and 180 seconds.") from exc


def utc_now():
    return datetime.now(timezone.utc)


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _request(base, path, token=None):
    if not base.startswith(("https://", "http://")):
        raise APIError("Configure STUDENT_C_API_URL with the Student C HTTP service URL.")
    timeout = request_timeout()
    try:
        if token is None:
            response = requests.get(base + path, timeout=(5, min(20, timeout)))
        else:
            response = requests.post(base + path, json={"token": token, "forecast_horizon": 7}, timeout=(5, timeout))
        response.raise_for_status()
        body = response.json()
    except requests.Timeout as exc:
        raise APIError("Student C request timed out. The service or its peers may be waking up; retry when ready. No substitute forecast is shown.") from exc
    except requests.HTTPError as exc:
        raise APIError(f"Student C returned HTTP {exc.response.status_code if exc.response is not None else 'error'}. Current market data or the service may be unavailable; no substitute forecast is shown.") from exc
    except (requests.RequestException, ValueError) as exc:
        raise APIError("Student C is unreachable or returned invalid JSON. Other student pages remain available.") from exc
    if not isinstance(body, dict):
        raise APIError("Student C returned an unexpected JSON schema.")
    return body


def validate_prediction(body, token):
    if body.get("token") != token or body.get("prediction") not in LABELS:
        raise APIError("Unexpected token or Trend Category in the API response.")
    if type(body.get("forecast_horizon")) is not int or body["forecast_horizon"] != 7:
        raise APIError("The API response is not a seven-calendar-day forecast.")
    if not _number(body.get("confidence")) or not 0 <= body["confidence"] <= 1:
        raise APIError("Invalid prediction confidence; no forecast is shown.")
    try:
        origin = date.fromisoformat(body["as_of_date"])
        target = date.fromisoformat(body["prediction_date"])
        generated = datetime.fromisoformat(body["generated_at"].replace("Z", "+00:00"))
        if generated.tzinfo is None or target != origin + timedelta(days=7):
            raise ValueError
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise APIError("Invalid observation, generation or forecast dates.") from exc
    values = body.get("features")
    if not isinstance(values, dict):
        raise APIError("Model input feature details are missing.")
    for name in FEATURES:
        value = values.get(name)
        if value is not None and (not _number(value) or (value <= 0 if name != "Return20" else value < -1)):
            raise APIError(f"Invalid {name} value in the API response.")
    for name in ("peer_services", "feature_sources", "market_data"):
        if body.get(name) is not None and not isinstance(body[name], dict):
            raise APIError(f"Invalid {name} provenance in the API response.")
    for peer in (body.get("peer_services") or {}).values():
        if not isinstance(peer, dict):
            raise APIError("Invalid peer status in the API response.")
    if body.get("warnings") is not None and (not isinstance(body["warnings"], list) or not all(isinstance(w,str) for w in body["warnings"])):
        raise APIError("Invalid warnings in the API response.")
    return body


def quality(body, now=None):
    now = now or utc_now()
    missing = [n for n in FEATURES if body["features"].get(n) is None]
    peers = body.get("peer_services") or {}
    misaligned = [name for name in ("student_a", "student_b") if isinstance(peers.get(name), dict) and peers[name].get("peer_date") not in (None, body["as_of_date"])]
    generated = datetime.fromisoformat(body["generated_at"].replace("Z", "+00:00"))
    age = (now - generated).total_seconds()
    stale = body["as_of_date"] != (now.date() - timedelta(days=1)).isoformat() or age > 300 or age < -60
    return {"missing": missing, "coverage": (3-len(missing))/3, "degraded": bool(body.get("degraded") or missing or misaligned), "severe": "Return20" in missing, "stale": stale, "misaligned_peers": misaligned, "age_seconds": age}


@st.cache_data(ttl=60, max_entries=64, show_spinner=False)
def _cached_prediction(base, token, utc_day, refresh):
    body = validate_prediction(_request(base, "/predict", token), token)
    state = quality(body)
    if state["degraded"] or state["stale"]:
        # Raising prevents caching a degraded or out-of-date result.
        raise DegradedResponse(body)
    return body


def load_prediction(token, refresh=0):
    if token not in TOKENS:
        raise APIError("Unsupported cryptocurrency.")
    try:
        return _cached_prediction(api_url(), token, utc_now().date().isoformat(), refresh)
    except DegradedResponse as exc:
        return exc.body


@st.cache_data(ttl=3600, max_entries=16, show_spinner=False)
def load_metadata(base):
    body = _request(base, "/model-metadata")
    importance = body.get("feature_importance")
    if (body.get("features") != FEATURES or body.get("labels") != LABELS
            or not isinstance(importance, dict) or set(importance) != set(FEATURES)
            or any(not _number(v) or v < 0 for v in importance.values()) or sum(importance.values()) <= 0):
        raise APIError("Student C metadata is missing the required feature importance or label mapping.")
    return body


def historical_context(market, now=None):
    """Descriptive closed-candle history only, never a model input/fallback."""
    if not isinstance(market, pd.DataFrame) or market.empty or not {"date", "close", "vwap"}.issubset(market.columns):
        return pd.DataFrame()  # The shared app's simulated buffer has no vwap.
    try:
        g = market[["date", "close"]].copy()
        g["date"] = pd.to_datetime(g.date, utc=True, errors="raise")
        # Midnight UTC candles are closed only before today's UTC date.
        g = g[g.date.dt.date < (now or utc_now()).date()]
        if g.date.duplicated().any() or not g.date.eq(g.date.dt.normalize()).all():
            return pd.DataFrame()
        g["close"] = pd.to_numeric(g.close, errors="raise")
        g["close"] = g.close.where(np.isfinite(g.close) & g.close.gt(0))
        g = g.sort_values("date").set_index("date")
        if g.empty:
            return pd.DataFrame()
        g = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="D")).rename_axis("date")
        daily = g.close / g.close.shift(1) - 1
        g["Volatility20"] = daily.rolling(20, min_periods=20).std(ddof=1)*100
        g["MA5"] = g.close.rolling(5, min_periods=5).mean()
        g["MA20"] = g.close.rolling(20, min_periods=20).mean()
        return g.reset_index()
    except (ValueError, TypeError, KeyError):
        return pd.DataFrame()


def render_student_c_home_visualisation(token, market):
    st.markdown("#### 🟣 Visualisation 3 (Student C): Closed-day rolling volatility")
    history = historical_context(market)
    if history.empty or history.Volatility20.notna().sum() == 0:
        st.info("Student C historical volatility unavailable: real closed Kraken candles are required. No simulated values are plotted.")
        return
    recent = history.tail(120)
    figure = go.Figure(go.Scatter(x=recent.date, y=recent.Volatility20, name="Volatility20 (%)", fill="tozeroy", line=dict(color="#7c3aed", width=2), hovertemplate="%{x|%Y-%m-%d}<br>Volatility20: %{y:.2f}%<extra></extra>"))
    figure.update_layout(title=f"{token}: trailing 20-day return volatility", yaxis_title="Sample standard deviation (%)", height=320, margin=dict(l=20,r=20,t=45,b=20))
    st.plotly_chart(figure, width="stretch")
    st.caption(f"Descriptive history through {history.date.max():%Y-%m-%d} UTC; ddof=1, complete calendar windows, no forward fill. This is not a trend prediction or a fixed risk threshold.")


def _render_result(body):
    state = quality(body)
    if state["stale"]:
        st.error("STALE forecast — not current. Observation date or generation time failed the freshness check. Refresh to request a new forecast.")
        st.caption(f"Returned observation: {body['as_of_date']} · generated: {body['generated_at']}")
        return
    if state["degraded"]:
        message = "DEGRADED prediction — missing or misaligned peer inputs. Treat the numerical result as unreliable."
        if state["severe"]:
            st.error("SEVERE RELIABILITY WARNING: Return20 from Student A is unavailable. Confidence can be misleadingly high; do not rely on this prediction.")
        else:
            st.warning(message)
        if len(state["missing"]) == 3:
            st.error("FEATURELESS MODEL RESPONSE: all three predictors are missing. This is not a market-informed forecast.")
        st.warning(f"{message} Missing: {', '.join(state['missing']) or 'none reported'}.")
    else:
        st.success("All three model inputs are available for the same closed candle. Confidence remains uncalibrated.")
    left, right = st.columns(2)
    left.metric("Observed trend at t", body.get("current_trend") if body.get("current_trend") in LABELS else "Unavailable")
    right.metric("Model output at t+7" if state["degraded"] else "Predicted trend at t+7", body["prediction"])
    st.caption(f"Observed: {body['as_of_date']} UTC · forecast target: {body['prediction_date']} UTC · seven calendar days apart. The predicted trend is not current observed behaviour.")
    c1,c2,c3 = st.columns(3)
    c1.metric("Uncalibrated confidence", f"{body['confidence']:.1%}")
    c2.metric("Feature coverage", f"{state['coverage']:.0%}")
    c3.metric("Forecast date (UTC)", body["prediction_date"])
    st.caption(f"Generated {body['generated_at']} · response age {max(0,state['age_seconds']):.0f}s · healthy responses may be cached for up to 60s. Missing/degraded responses are not cached.")
    st.subheader("Inputs, ownership and source dates")
    rows=[]
    for name in FEATURES:
        value=body["features"].get(name)
        owner="student_a" if name=="Return20" else "student_b"
        peer=(body.get("peer_services") or {}).get(owner) or {}
        rows.append({"Feature":name,"Value":"Missing (null)" if value is None else f"{value:.6f}","Unit":"fraction" if name=="Return20" else "USD","Source":(body.get("feature_sources") or {}).get(name,"Not reported"),"Peer date (UTC)":peer.get("peer_date") or "Unavailable","Peer status":peer.get("status","Not reported")})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    for warning in body.get("warnings") or []:
        st.warning(str(warning))
    with st.expander("Peer availability and response provenance"):
        st.json({"peer_services":body.get("peer_services",{}),"market_data":body.get("market_data",{}),"missing_features":state["missing"],"misaligned_peers":state["misaligned_peers"]})


def render_student_c_page(token, *args, **kwargs):
    st.header(f"🟣 Trend Category — {token}")
    st.caption("Malhar Bhavik Brahmbhatt · 26150110 · Group 06 · XGBoost multiclass · seven-day horizon")
    st.info("Confidence is uncalibrated: it is the selected class probability, not a guarantee of correctness. The selected XGBoost model underperformed the persistence baseline on held-out macro F1. These outputs are not dependable investment guidance.")
    st.caption(f"Prediction service: {api_url()} · all model inference runs in FastAPI.")
    refresh=st.button("Refresh Student C forecast", key="student_c_refresh")
    if refresh:
        st.session_state["student_c_refresh_count"]=st.session_state.get("student_c_refresh_count",0)+1
        load_metadata.clear()
    try:
        with st.spinner("Requesting the seven-day API forecast. Sleeping services and peer cold starts can take over a minute."):
            body=load_prediction(token,st.session_state.get("student_c_refresh_count",0))
        _render_result(body)
    except APIError as exc:
        st.error(str(exc))
        st.caption("Use Refresh Student C forecast to retry. No cached failure, local model prediction or fabricated fallback is shown.")
    st.subheader("What the model uses")
    try:
        meta=load_metadata(api_url())
        values=pd.Series(meta["feature_importance"]).sort_values()
        fig=go.Figure(go.Bar(x=values.values,y=values.index,orientation="h",marker_color="#7c3aed",text=[f"{x:.1%}" for x in values.values],textposition="auto"))
        fig.update_layout(title="Global feature importance — API model metadata",xaxis_title="Normalized average split gain",height=260,margin=dict(l=15,r=15,t=45,b=15))
        st.plotly_chart(fig,width="stretch")
        st.caption("Gain describes model split usage, not causal influence. Correlated moving averages can share importance. Labels: "+" · ".join(meta["labels"]))
    except APIError as exc:
        st.info(f"Feature importance unavailable. {exc}")
    st.subheader("Historical market context")
    market=st.session_state.get("df_market") if st.session_state.get("df_market_token",token)==token else None
    history=historical_context(market)
    if not history.empty:
        recent=history.tail(120)
        fig=go.Figure()
        for column,color in [("close","#475569"),("MA5","#7c3aed"),("MA20","#c2410c")]:
            fig.add_trace(go.Scatter(x=recent.date,y=recent[column],name=column,line=dict(color=color,width=2)))
        fig.update_layout(title=f"{token}: closed prices and moving averages (descriptive)",yaxis_title="USD",height=320,hovermode="x unified",margin=dict(l=15,r=15,t=45,b=15))
        st.plotly_chart(fig,width="stretch")
        st.caption(f"History ends {history.date.max():%Y-%m-%d} UTC. Shared Kraken data is cached up to 30 minutes and can lag a UTC day boundary; it never substitutes missing model predictors.")
    render_student_c_home_visualisation(token,market)
