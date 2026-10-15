"""Student B: Market Risk Analytics (MRI).

Analyst: Dhruv Sharma (25974991)
Target: Market Risk Index (MRI) at t+7, 0-100
Algorithm: LightGBM Regressor, served by an independent FastAPI service on Render

The page only displays data: forecasts, features and model metadata come from the
Student B API over HTTP. The historical MRI chart is computed from the Kraken candles
the home page already loads (a descriptive index, not model inference), so it still
renders when the API is unreachable.
"""

from __future__ import annotations

import os
import time

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

DEFAULT_API_URL = "https://at3-group06-studentb-mri-api.onrender.com"
API_URL = os.getenv("STUDENT_B_API_URL", DEFAULT_API_URL).rstrip("/")

TOKENS = ["BTC", "ETH", "XRP", "SOL", "DOGE", "XMR", "XLM", "TRX"]
BANDS = [(0, 20, "Low", "#dcfce7", "#16a34a"), (20, 40, "Moderate", "#fef9c3", "#ca8a04"),
         (40, 60, "High", "#fed7aa", "#ea580c"), (60, 100, "Extreme", "#fecaca", "#dc2626")]
COMPONENT_COLOURS = {"Volatility (40%)": "#4C72B0", "Drawdown (30%)": "#DD8452",
                     "Downside return (20%)": "#55A868", "Gap (10%)": "#C44E52"}
SOURCE_LABELS = {"student_a_api": "Student A API", "student_c_api": "Student C API",
                 "local_fallback": "Recomputed locally", "missing": "Missing (peer unavailable)",
                 "student_b": "Student B (own data)"}


# ----------------------------------------------------------------------------- UI helpers
def _band(mri: float) -> tuple[str, str]:
    for lo, hi, name, _, colour in BANDS:
        if mri < hi or hi == 100:
            return name, colour
    return BANDS[-1][2], BANDS[-1][4]


def _card(label: str, value: str, note: str = "", colour: str = "#64748b") -> None:
    note_html = f'<div style="font-size:0.85rem;font-weight:600;color:{colour};margin-top:4px;">{note}</div>' if note else ""
    st.markdown(
        f"""<div style="background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:14px 16px;margin-bottom:8px;">
        <div style="font-size:0.78rem;font-weight:600;color:#64748b;text-transform:uppercase;letter-spacing:0.03em;">{label}</div>
        <div style="font-size:1.55rem;font-weight:700;color:#0f172a;margin-top:2px;line-height:1.2;">{value}</div>{note_html}</div>""",
        unsafe_allow_html=True,
    )


def _table(df: pd.DataFrame) -> None:
    head = "".join(f'<th style="padding:8px 12px;text-align:left;font-size:0.8rem;color:#475569;background:#f8fafc;'
                   f'border-bottom:2px solid #e2e8f0;">{c}</th>' for c in df.columns)
    rows = "".join(
        "<tr>" + "".join(f'<td style="padding:8px 12px;font-size:0.85rem;color:#1e293b;border-bottom:1px solid #f1f5f9;">{v}</td>'
                         for v in row) + "</tr>"
        for row in df.astype(str).itertuples(index=False)
    )
    st.markdown(f'<div style="border:1px solid #e2e8f0;border-radius:8px;overflow-x:auto;margin-bottom:12px;">'
                f'<table style="width:100%;border-collapse:collapse;"><thead><tr>{head}</tr></thead>'
                f'<tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)


def _fmt(value, spec: str = ".4f", none: str = "n/a") -> str:
    return none if value is None else format(value, spec)


# ----------------------------------------------------------------------------- API calls
def _get(path: str, timeout: float):
    resp = requests.get(f"{API_URL}{path}", timeout=timeout)
    return resp.status_code, resp.json()


def _post(path: str, payload: dict, timeout: float):
    resp = requests.post(f"{API_URL}{path}", json=payload, timeout=timeout)
    return resp.status_code, resp.json()


def check_health() -> tuple[bool, float | None, str]:
    try:
        start = time.perf_counter()
        status, body = _get("/health", timeout=60)  # Render free tier can take ~50 s to wake
        latency = (time.perf_counter() - start) * 1000
        return status == 200, latency, body.get("status", "")
    except (requests.RequestException, ValueError) as exc:
        return False, None, type(exc).__name__


@st.cache_data(ttl=300, show_spinner=False)
def fetch_prediction(token: str) -> tuple[dict | None, str | None]:
    try:
        status, body = _post("/predict", {"token": token, "forecast_horizon": 7}, timeout=60)
        return (body, None) if status == 200 else (None, body.get("error", f"HTTP {status}"))
    except (requests.RequestException, ValueError) as exc:
        return None, f"{type(exc).__name__}: service unreachable"


@st.cache_data(ttl=300, show_spinner=False)
def fetch_features(token: str) -> dict | None:
    try:
        status, body = _post("/features", {"token": token}, timeout=30)
        return body if status == 200 else None
    except (requests.RequestException, ValueError):
        return None


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_metadata() -> dict | None:
    try:
        status, body = _get("/model-metadata", timeout=30)
        return body if status == 200 else None
    except (requests.RequestException, ValueError):
        return None


# ----------------------------------------------------------------------------- descriptive MRI history
def realised_mri(df_market: pd.DataFrame | None) -> pd.DataFrame | None:
    """MRI and its weighted components from closed Kraken candles (same formula as the brief)."""
    if df_market is None or df_market.empty or "vwap" not in df_market.columns:  # no live data (home page fallback)
        return None
    df = df_market.sort_values("date").copy()
    now = pd.Timestamp.now(tz="UTC")
    dates = pd.to_datetime(df["date"], utc=True)
    df = df[dates + pd.Timedelta(days=1) <= now].copy()  # drop the candle still forming
    close, prev = df["close"], df["close"].shift(1)
    ret20 = close / close.shift(20) - 1
    vol20 = (close / prev - 1).rolling(20).std()
    max20 = df["high"].rolling(20).max()
    gr = ((df["open"] - prev).abs() / prev).rolling(20).mean()
    df["Volatility (40%)"] = 40 * np.minimum(vol20 / 0.10, 1)
    df["Drawdown (30%)"] = 30 * np.minimum((max20 - close) / max20 / 0.40, 1)
    df["Downside return (20%)"] = 20 * np.minimum(np.abs(np.minimum(ret20, 0)) / 0.30, 1)
    df["Gap (10%)"] = 10 * np.minimum(gr / 0.10, 1)
    df["MRI"] = df[list(COMPONENT_COLOURS)].sum(axis=1, min_count=4)
    return df.dropna(subset=["MRI"])


# ----------------------------------------------------------------------------- charts
def _gauge(value: float, token: str) -> go.Figure:
    _, colour = _band(value)
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number={"suffix": " / 100", "font": {"size": 30}},
        title={"text": f"{token} forecast MRI (t+7)", "font": {"size": 14}},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": colour, "thickness": 0.3},
               "steps": [{"range": [lo, hi], "color": fill} for lo, hi, _, fill, _ in BANDS]},
    ))
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=40, b=10))
    return fig


def _history_chart(hist: pd.DataFrame, pred: dict | None, token: str, days: int = 180) -> go.Figure:
    recent = hist.tail(days)
    fig = go.Figure()
    for lo, hi, name, fill, _ in BANDS:
        fig.add_hrect(y0=lo, y1=hi, fillcolor=fill, opacity=0.35, line_width=0, layer="below")
    for comp, colour in COMPONENT_COLOURS.items():
        fig.add_trace(go.Scatter(x=recent["date"], y=recent[comp], name=comp, stackgroup="mri",
                                 line=dict(width=0.5, color=colour)))
    if pred:
        interval = pred["prediction_interval"]
        fig.add_trace(go.Scatter(
            x=[pd.Timestamp(pred["prediction_date"])], y=[pred["prediction"]], mode="markers", name="Forecast (t+7)",
            marker=dict(size=12, color="#0f172a", symbol="diamond"),
            error_y=dict(type="data", symmetric=False, array=[interval["upper"] - pred["prediction"]],
                         arrayminus=[pred["prediction"] - interval["lower"]], color="#0f172a"),
        ))
    fig.update_layout(title=f"{token}: realised MRI by component (last {days} days) and the 7-day forecast",
                      yaxis=dict(title="MRI", range=[0, max(60, float(recent["MRI"].max()) + 10)]),
                      height=380, margin=dict(l=60, r=20, t=50, b=20), hovermode="x unified",
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0))
    return fig


def _contribution_chart(pred: dict) -> go.Figure:
    ex = pred["explanation"]
    contrib = pd.Series(ex["contributions"]).sort_values(key=abs)
    fig = go.Figure(go.Bar(
        x=contrib.values, y=contrib.index, orientation="h",
        marker_color=["#dc2626" if v > 0 else "#16a34a" for v in contrib.values],
        text=[f"{v:+.2f}" for v in contrib.values], textposition="outside", cliponaxis=False,
    ))
    span = max(0.5, float(contrib.abs().max()) * 1.35)
    fig.update_layout(
        title=dict(text=(f"Why this forecast: CarryMRI {ex['anchor_value']:.1f} + average correction "
                         f"{ex['base_value']:+.2f} + feature effects {contrib.sum():+.2f} = {pred['prediction']:.1f}"),
                   font=dict(size=13)),
        xaxis=dict(title="feature effect (MRI points; red raises risk, green lowers it)", range=[-span, span], zeroline=True),
        height=340, margin=dict(l=110, r=30, t=45, b=55), showlegend=False,
    )
    return fig


def _importance_chart(importance: dict) -> go.Figure:
    s = pd.Series(importance).sort_values()
    fig = go.Figure(go.Bar(x=s.values * 100, y=s.index, orientation="h", marker_color="#4C72B0",
                           text=[f"{v * 100:.1f}%" for v in s.values], textposition="auto"))
    fig.update_layout(title="Global feature importance (normalised LightGBM split gain)",
                      xaxis_title="share of total gain (%)", height=340, margin=dict(l=110, r=20, t=45, b=55))
    return fig


# ----------------------------------------------------------------------------- page
def render_student_b_page(token: str, *args, **kwargs) -> None:
    df_market = kwargs.get("df_market", args[0] if args else st.session_state.get("df_market"))
    st.header(f"🔴 Student B: Market Risk Analytics ({token})")
    st.markdown("**Analyst:** Dhruv Sharma (ID `25974991`) | **Model:** LightGBM Regressor | "
                "**Target:** Market Risk Index (MRI, 0-100) | **Horizon:** +7 days")

    with st.spinner("Contacting the Market Risk service (a sleeping Render instance can take up to a minute)..."):
        live, latency, status = check_health()
        pred, error = fetch_prediction(token) if live else (None, "service unreachable")
    col_status, col_refresh = st.columns([4, 1])
    with col_status:
        if live:
            st.success(f"Market Risk API online at `{API_URL}` ({latency:.0f} ms)")
        else:
            st.error(f"Market Risk API is unavailable (`{API_URL}`). Forecasts are hidden rather than guessed; "
                     "the historical risk chart below still uses live Kraken data.")
    with col_refresh:
        if st.button("🔄 Retry", key="student_b_refresh"):
            fetch_prediction.clear()
            fetch_features.clear()
            st.rerun()

    # --- headline numbers
    hist = realised_mri(df_market)
    c1, c2, c3, c4 = st.columns(4)
    if pred:
        band, colour = _band(pred["prediction"])
        iv = pred["prediction_interval"]
        with c1:
            _card("Forecast MRI (t+7)", f"{pred['prediction']:.1f}", f"{band} risk", colour)
        with c2:
            _card(f"{iv['coverage']:.0%} interval", f"{iv['lower']:.1f} – {iv['upper']:.1f}", "from out-of-sample errors")
        with c3:
            current = pred.get("current_mri")
            delta = pred["prediction"] - current if current is not None else None
            _card("MRI today", _fmt(current, ".1f"),
                  "" if delta is None else f"{delta:+.1f} expected change", "#dc2626" if (delta or 0) > 0 else "#16a34a")
        with c4:
            _card("Forecast for", pred["prediction_date"], f"data as of {pred['as_of_date']}")
    else:
        with c1:
            _card("Forecast MRI (t+7)", "unavailable", error or "", "#dc2626")
        with c2:
            last = hist["MRI"].iloc[-1] if hist is not None and not hist.empty else None
            _card("MRI today (from Kraken)", _fmt(last, ".1f"), _band(last)[0] if last is not None else "")

    for warning in (pred or {}).get("warnings", []):
        st.warning(f"Degraded input: {warning}. LightGBM handles the missing values natively.")

    # --- gauge + history
    g_col, h_col = st.columns([1, 2])
    with g_col:
        if pred:
            st.plotly_chart(_gauge(pred["prediction"], token), width="stretch")
            st.caption("Bands: Low under 20, Moderate 20-40, High 40-60, Extreme 60+.")
        else:
            st.info("The gauge appears when the forecast service responds.")
    with h_col:
        if hist is not None and not hist.empty:
            st.plotly_chart(_history_chart(hist, pred, token), width="stretch")
        else:
            st.info("Live market data is unavailable, so the historical index cannot be drawn.")

    # --- explanation + importance
    meta = fetch_metadata() if live else None
    e_col, i_col = st.columns(2)
    with e_col:
        if pred:
            st.plotly_chart(_contribution_chart(pred), width="stretch")
        else:
            st.info("Per-forecast explanation needs the API.")
    with i_col:
        if meta and meta.get("feature_importance"):
            st.plotly_chart(_importance_chart(meta["feature_importance"]), width="stretch")
        else:
            st.info("Feature importance is served by `/model-metadata` and needs the API.")

    # --- inputs and provenance
    st.subheader("Model inputs and where they came from")
    if pred:
        rows = []
        for name, value in pred["features"].items():
            source = pred["feature_sources"].get(name, "")
            rows.append({"Feature": name, "Value": _fmt(value, ".4f", "missing"),
                         "Source": SOURCE_LABELS.get(source, source)})
        _table(pd.DataFrame(rows))
        peers = pd.DataFrame([{"Peer service": p.replace("_", " ").title(), "Status": v["status"].replace("_", " "),
                               "Peer data date": v.get("peer_date") or "-"} for p, v in pred["peer_services"].items()])
        _table(peers)
    else:
        st.info("Input values are shown when the forecast service responds.")

    # --- owned features
    st.subheader("Student B features (served to the other services)")
    owned = fetch_features(token) if live else None
    if owned:
        f = owned["features"]
        _table(pd.DataFrame([
            {"Feature": "MA5", "Formula": "mean(Close<sub>t</sub> … Close<sub>t-4</sub>)", "Value": _fmt(f.get("MA5"), ",.4f")},
            {"Feature": "MA20", "Formula": "mean(Close<sub>t</sub> … Close<sub>t-19</sub>)", "Value": _fmt(f.get("MA20"), ",.4f")},
            {"Feature": "TrendStrength", "Formula": "MA5 / MA20 − 1", "Value": _fmt(f.get("TrendStrength"), "+.4f")},
        ]))
        st.caption(f"As of {owned['date']} (last closed daily candle). Student A's model consumes TrendStrength.")
    else:
        st.info("Owned features are served by `/features` and need the API.")

    # --- cross-asset comparison (on demand: one forecast call per token)
    st.subheader("Compare forecast risk across all tokens")
    if st.button("Load forecasts for all 8 tokens", key="student_b_compare", disabled=not live):
        with st.spinner("Requesting 8 forecasts..."):
            results = {t: fetch_prediction(t)[0] for t in TOKENS}
        comp = pd.DataFrame([{"token": t, "forecast": r["prediction"], "today": r.get("current_mri")}
                             for t, r in results.items() if r]).sort_values("forecast")
        if not comp.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(y=comp["token"], x=comp["forecast"], orientation="h", name="Forecast t+7",
                                 marker_color=[_band(v)[1] for v in comp["forecast"]]))
            fig.add_trace(go.Scatter(y=comp["token"], x=comp["today"], mode="markers", name="Today",
                                     marker=dict(color="#0f172a", symbol="line-ns-open", size=16)))
            fig.update_layout(title="Forecast MRI (bars) vs MRI today (markers)", xaxis=dict(range=[0, 100]),
                              height=340, margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig, width="stretch")

    # --- model governance
    if meta:
        st.subheader("Model evaluation (held-out test period)")
        ev = meta.get("evaluation", {})
        test_rows = [("LightGBM (deployed)", ev.get("test_metrics", {}))] + [
            (name.replace("_", " ").title(), m) for name, m in ev.get("baselines_test", {}).items()]
        _table(pd.DataFrame([{"Model": n, "MAE": _fmt(m.get("MAE"), ".2f"), "RMSE": _fmt(m.get("RMSE"), ".2f"),
                              "R²": _fmt(m.get("R2"), ".3f"), "Bias": _fmt(m.get("Bias"), "+.2f"),
                              "Band accuracy": _fmt(m.get("BandAccuracy"), ".1%")} for n, m in test_rows]))
        t = ev.get("test", {})
        st.caption(f"Test period {t.get('start')} to {t.get('end')} ({t.get('rows')} token-days), scored once after "
                   f"tuning. Optuna: {meta.get('hyperparameter_search', {}).get('n_trials')} trials, "
                   f"best CV MAE {meta.get('hyperparameter_search', {}).get('best_cv_mae')}.")

    with st.expander("📐 How the Market Risk Index and the forecast are built"):
        st.markdown(r"""
**Index (brief formula).** $\text{MRI} = 100\,(0.40\,\text{VRN} + 0.30\,\text{DRN} + 0.20\,\text{RRN} + 0.10\,\text{GRN})$ with
VRN $=\min(\text{Volatility20}/0.10, 1)$, DRN $=\min(\text{DR}/0.40, 1)$, RRN $=\min(|\min(\text{Return20},0)|/0.30, 1)$,
GRN $=\min(\text{GR}/0.10, 1)$ and DR $=(\text{MaxPrice20}-\text{Close})/\text{MaxPrice20}$.

**Forecast.** MRI at $t+7$ is computed over days $t-12 \ldots t+7$, so 13 of its 20 days are already known.
*CarryMRI* is the index of those 13 days; LightGBM learns the correction for the 7 unseen days from
Return20 (Student A), Volatility20, MaxPrice20 and GR (Student C), today's MRI and the carry-window features.
If a peer service is down its inputs are sent as missing values, which LightGBM routes natively.

**Use with care.** This is general information, not financial advice. Sudden news-driven moves cannot be
seen in past prices, so treat the forecast as an expected level with the uncertainty band shown.
""")
