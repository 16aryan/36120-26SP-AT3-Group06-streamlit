"""Student A: Asset Performance Analytics (API).

Target: Asset Performance Index (API)
Algorithm: XGBoost Regressor
Forecast Horizon: +7 Days
API Service: Render Deployed FastAPI (https://three6120-26sp-at3-group06-studenta.onrender.com)
"""

import os
import time
import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# Deployed Render Backend URL (configurable via environment variable)
DEFAULT_API_URL = "https://three6120-26sp-at3-group06-studenta.onrender.com"
API_URL = os.getenv("STUDENT_A_API_URL", DEFAULT_API_URL).rstrip("/")


def render_metric_card(label: str, value: str, delta: str | None = None, delta_color: str | None = None):
    delta_html = ""
    if delta:
        color = delta_color or ("#10b981" if not str(delta).startswith("-") else "#ef4444")
        delta_html = f'<div style="font-size: 0.85rem; font-weight: 600; color: {color}; margin-top: 4px;">{delta}</div>'
    html = f"""
    <div style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px 16px; margin-bottom: 8px; box-shadow: 0 1px 2px rgba(0,0,0,0.05);">
        <div style="font-size: 0.78rem; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.03em;">{label}</div>
        <div style="font-size: 1.55rem; font-weight: 700; color: #0f172a; margin-top: 2px; line-height: 1.2;">{value}</div>
        {delta_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_html_table(df: pd.DataFrame):
    headers = "".join([f'<th style="padding: 10px 14px; text-align: left; font-size: 0.82rem; font-weight: 600; color: #475569; background: #f8fafc; border-bottom: 2px solid #e2e8f0;">{col}</th>' for col in df.columns])
    rows = []
    for _, row in df.iterrows():
        cells = "".join([f'<td style="padding: 10px 14px; font-size: 0.85rem; color: #1e293b; border-bottom: 1px solid #f1f5f9;">{val}</td>' for val in row])
        rows.append(f'<tr style="background: #ffffff;">{cells}</tr>')
    table_html = f"""
    <div style="border: 1px solid #e2e8f0; border-radius: 8px; overflow-x: auto; margin-bottom: 16px; box-shadow: 0 1px 2px rgba(0,0,0,0.04);">
        <table style="width: 100%; border-collapse: collapse; text-align: left;">
            <thead><tr>{headers}</tr></thead>
            <tbody>{"".join(rows)}</tbody>
        </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)


def check_api_health(base_url: str):
    """Check if the backend FastAPI microservice is live and operational."""
    try:
        start_time = time.time()
        resp = requests.get(f"{base_url}/health", timeout=6.0)
        latency = round((time.time() - start_time) * 1000, 1)
        if resp.status_code == 200:
            return True, latency, resp.json()
        return False, latency, None
    except Exception:
        return False, None, None


@st.cache_data(ttl=300, show_spinner=False)
def _call_predict_api(base_url: str, token: str):
    """Call backend /predict endpoint, caching only successful 200 responses."""
    try:
        resp = requests.post(
            f"{base_url}/predict",
            json={"token": token, "forecast_horizon": 7},
            timeout=12.0,
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return None


def fetch_api_prediction(base_url: str, token: str):
    """Retrieve 7-day Asset Performance Index forecast with automatic un-cached retry."""
    data = _call_predict_api(base_url, token)
    if data and "prediction" in data:
        return data, None
    # Live retry without caching if cache had None
    try:
        resp = requests.post(
            f"{base_url}/predict",
            json={"token": token, "forecast_horizon": 7},
            timeout=12.0,
        )
        if resp.status_code == 200:
            return resp.json(), None
        return None, f"HTTP {resp.status_code}: {resp.text}"
    except Exception as exc:
        return None, str(exc)


@st.cache_data(ttl=600, show_spinner=False)
def fetch_multi_asset_predictions(base_url: str, tokens: tuple):
    """Fetch 7-day forecasts for multiple assets with limited concurrency."""
    import concurrent.futures
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        future_map = {
            executor.submit(_call_predict_api, base_url, tok): tok
            for tok in tokens
        }
        for future in concurrent.futures.as_completed(future_map):
            tok = future_map[future]
            try:
                data = future.result()
                if data and "prediction" in data:
                    results[tok] = float(data["prediction"])
            except Exception:
                pass
    return results


@st.cache_data(ttl=300, show_spinner=False)
def fetch_model_metadata(base_url: str):
    """Fetch model architecture, feature importances, and validation metrics."""
    try:
        resp = requests.get(f"{base_url}/model-metadata", timeout=8)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None


@st.cache_data(ttl=120, show_spinner=False)
def fetch_student_a_features(base_url: str, token: str):
    """Fetch live engineered features owned by Student A."""
    try:
        resp = requests.post(f"{base_url}/features", json={"token": token}, timeout=8.0)
        if resp.status_code == 200:
            return resp.json().get("features", {})
        return {}
    except Exception:
        return {}


def compute_historical_api_series(df: pd.DataFrame) -> pd.DataFrame:
    """Compute historical Asset Performance Index series for visualization."""
    df = df.copy()
    close = df["close"]
    volume = df["volume"]

    # Student A: Return20
    df["Return20"] = close.pct_change(20)
    # Student B: TrendStrength
    ma5 = close.rolling(5).mean()
    ma20 = close.rolling(20).mean()
    df["TrendStrength"] = (ma5 / ma20) - 1.0
    # Student C: Volatility20
    daily_ret = close.pct_change()
    df["Volatility20"] = daily_ret.rolling(20).std()
    # Student D: RelativeVolume
    sma_vol = volume.rolling(20).mean()
    df["RelativeVolume"] = np.where(sma_vol > 0, volume / sma_vol, 1.0)

    # API Formula
    rs = np.clip((df["Return20"] + 0.20) / 0.40, 0.0, 1.0)
    ts = np.clip((df["TrendStrength"] + 0.10) / 0.20, 0.0, 1.0)
    rv = np.clip(df["RelativeVolume"], 0.0, 2.0) / 2.0
    ps = 1.0 - df["Volatility20"]

    df["Historical_API"] = 100.0 * (0.40 * rs + 0.30 * ts + 0.20 * rv + 0.10 * ps)
    return df


def render_student_a_page(token: str, *args, **kwargs):
    df_market = kwargs.get("df_market", args[0] if args else None)
    st.header(f"🟢 Student A: Asset Performance Analytics ({token})")
    st.markdown(
        "**Analyst:** Aryan Goel (ID: `26040826`) | **Model:** XGBoost Regressor | "
        "**Target:** Asset Performance Index (API) | **Horizon:** +7 Days ($t+7$)"
    )

    # In-Page Asset Switcher Bar for Student A
    st.markdown("""
    <div style="background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 10px 16px; margin-top: 10px; margin-bottom: 12px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 1px 2px rgba(0,0,0,0.04);">
        <span style="font-size: 0.88rem; font-weight: 800; color: #1e3a8a; text-transform: uppercase; letter-spacing: 0.04em;">
            🪙 Select Asset for Student A Analytics:
        </span>
        <span style="font-size: 0.84rem; font-weight: 700; color: #475569;">
            Active Asset: <strong style="color: #2563eb; font-size: 0.95rem;">""" + token + """</strong>
        </span>
    </div>
    """, unsafe_allow_html=True)

    def _set_active_token(t: str):
        st.session_state["main_crypto_token_selector"] = t

    all_tokens = ["BTC", "ETH", "SOL", "XRP", "DOGE", "XMR", "XLM", "TRX"]
    tok_cols = st.columns(len(all_tokens))
    for i, t in enumerate(all_tokens):
        with tok_cols[i]:
            is_active = (t == token)
            btn_label = f"🪙 {t}" if is_active else t
            btn_type = "primary" if is_active else "secondary"
            st.button(
                btn_label,
                key=f"student_a_token_btn_{t}",
                type=btn_type,
                use_container_width=True,
                on_click=_set_active_token,
                args=(t,),
            )

    # Status Bar & Latency Check
    is_live, latency, health_info = check_api_health(API_URL)
    status_col1, status_col2 = st.columns([3, 1])
    with status_col1:
        if is_live:
            st.success(f"🟢 Live FastAPI Microservice connected on Render (`{API_URL}`) — Latency: {latency} ms")
        else:
            st.warning(
                f"🟡 Backend service is waking up on Render free tier (`{API_URL}`). "
                "Free tier instances automatically spin down after inactivity and take ~30–45s to wake. "
                "A wake-up request has been dispatched. Please click '🔄 Check Status' in a moment."
            )
    with status_col2:
        if st.button("🔄 Check Status", key="refresh_pred_btn"):
            _call_predict_api.clear()
            fetch_multi_asset_predictions.clear()
            fetch_student_a_features.clear()
            st.rerun()

    # Retrieve Live Prediction from API only if service is live
    if is_live:
        pred_data, error_msg = fetch_api_prediction(API_URL, token)
    else:
        pred_data, error_msg = None, "Service waking up on Render free tier"

    if pred_data and "prediction" in pred_data:
        pred_value = float(pred_data["prediction"])
        pred_date = str(pred_data.get("prediction_date", "Latest"))
        model_name = str(pred_data.get("model_used", "XGBoost Regressor"))
        provenance = pred_data.get("feature_sources", {})
    else:
        # Resilient client fallback: compute target index directly from market candles
        df_candles = df_market if (df_market is not None and not df_market.empty) else None
        if df_candles is None and "df_market" in st.session_state and not st.session_state["df_market"].empty:
            df_candles = st.session_state["df_market"]

        if df_candles is not None and not df_candles.empty and len(df_candles) >= 20 and "close" in df_candles.columns and "volume" in df_candles.columns:
            c = df_candles["close"]
            v = df_candles["volume"]
            ret20 = float(c.pct_change(20).iloc[-1])
            ma5 = float(c.rolling(5).mean().iloc[-1])
            ma20 = float(c.rolling(20).mean().iloc[-1])
            trend = float((ma5 / ma20) - 1.0)
            vol20 = float(c.pct_change().rolling(20).std().iloc[-1])
            sma20_v = float(v.rolling(20).mean().iloc[-1])
            rel_vol = float(v.iloc[-1] / sma20_v) if sma20_v > 0 else 1.0

            rs = np.clip((ret20 + 0.20) / 0.40, 0.0, 1.0)
            ts = np.clip((trend + 0.10) / 0.20, 0.0, 1.0)
            rv = np.clip(rel_vol, 0.0, 2.0) / 2.0
            ps = 1.0 - vol20
            fallback_score = round(float(100.0 * (0.40 * rs + 0.30 * ts + 0.20 * rv + 0.10 * ps)), 2)

            pred_value = fallback_score
            pred_date = str(df_candles["date"].iloc[-1].date()) if "date" in df_candles.columns else "Latest"
            model_name = "Target Formula (Client Resilient Fallback)"
            provenance = {
                "Return20": "owned_student_a",
                "TrendStrength": "fallback_local_calculation",
                "RelativeVolume": "fallback_local_calculation",
                "Volatility20": "fallback_local_calculation",
            }
        else:
            pred_value = None
            pred_date = "Unavailable"
            model_name = "Service Waking Up (Render)" if not is_live else "Inference Unavailable"
            provenance = {}

    # Top Metrics Bar
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        if pred_value is not None:
            if pred_value >= 70:
                rating_label = "🟢 High Outperformance Expected"
                color_hex = "#10b981"
            elif pred_value >= 50:
                rating_label = "🟡 Moderate / Stable Outlook"
                color_hex = "#f59e0b"
            else:
                rating_label = "🔴 Weak / Underperformance Risk"
                color_hex = "#ef4444"

            render_metric_card(
                label=f"7-Day Forecast: Asset Performance Index ({token})",
                value=f"{pred_value:.1f} / 100",
                delta=rating_label,
                delta_color=color_hex,
            )
        else:
            color_hex = "#ea580c"
            render_metric_card(
                label=f"7-Day Forecast: Asset Performance Index ({token})",
                value="Unavailable",
                delta="Service Waking Up" if not is_live else "Forecast Offline",
                delta_color="#ea580c",
            )

    with m_col2:
        render_metric_card(
            label="Forecast Horizon",
            value="+7 Days Ahead",
            delta="Strict Leakage Prevention",
            delta_color="#2563eb",
        )

    with m_col3:
        render_metric_card(
            label="Inference Date",
            value=f"{pred_date}",
            delta=f"Engine: {model_name}",
            delta_color="#64748b",
        )

    st.markdown("---")

    # ROW 1: Visual Gauge & Multi-Asset Market Comparison
    viz_col1, viz_col2 = st.columns([1, 2])

    with viz_col1:
        st.subheader("🎯 Performance Gauge")
        if pred_value is not None:
            gauge_fig = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=pred_value,
                    domain={"x": [0, 1], "y": [0, 1]},
                    title={"text": f"{token} 7-Day Performance Index", "font": {"size": 15}},
                    gauge={
                        "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "darkblue"},
                        "bar": {"color": color_hex},
                        "bgcolor": "white",
                        "borderwidth": 2,
                        "bordercolor": "gray",
                        "steps": [
                            {"range": [0, 45], "color": "#fee2e2"},
                            {"range": [45, 65], "color": "#fef3c7"},
                            {"range": [65, 100], "color": "#dcfce7"},
                        ],
                        "threshold": {
                            "line": {"color": "black", "width": 4},
                            "thickness": 0.8,
                            "value": pred_value,
                        },
                    },
                )
            )
            gauge_fig.update_layout(height=290, margin=dict(l=20, r=20, t=30, b=20))
            st.plotly_chart(gauge_fig, use_container_width=True)
        else:
            st.info("ℹ️ Performance gauge unavailable while service is waking up.")

    with viz_col2:
        st.subheader("📊 Cross-Asset 7-Day Performance Ranking")
        comparison_tokens = ("BTC", "ETH", "SOL", "XRP", "DOGE")
        if is_live:
            preds_dict = fetch_multi_asset_predictions(API_URL, comparison_tokens)
        else:
            preds_dict = {}


        if preds_dict:
            comp_df = pd.DataFrame(list(preds_dict.items()), columns=["Asset", "Predicted_API"]).sort_values("Predicted_API", ascending=False)  # type: ignore
            colors = ["#10b981" if v >= 65 else "#f59e0b" if v >= 50 else "#ef4444" for v in comp_df["Predicted_API"]]

            fig_comp = go.Figure(
                go.Bar(
                    x=comp_df["Asset"],
                    y=comp_df["Predicted_API"],
                    marker_color=colors,
                    text=[f"{v:.1f}" for v in comp_df["Predicted_API"]],
                    textposition="auto",
                )
            )
            fig_comp.add_hline(y=70, line_dash="dash", line_color="#10b981", annotation_text="Outperformance (70)")
            fig_comp.add_hline(y=50, line_dash="dash", line_color="#ef4444", annotation_text="Baseline (50)")
            fig_comp.update_layout(
                title="7-Day Forward Forecast API Across Major Crypto Assets",
                yaxis_title="Asset Performance Index (0-100)",
                yaxis_range=[0, 100],
                height=290,
                margin=dict(l=20, r=20, t=35, b=20),
            )
            st.plotly_chart(fig_comp, use_container_width=True)
        else:
            st.info("ℹ️ Peer comparative forecasts currently unavailable.")

    st.markdown("---")

    # ROW 2: Interactive Historical Price Action & API Trajectory
    st.subheader(f"📈 Historical Price Dynamics & Asset Performance Index Trajectory ({token})")

    # Ingest data from passed argument or session cache
    if df_market is not None and not df_market.empty:
        df_hist = df_market.copy()
    elif "df_market" in st.session_state and not st.session_state["df_market"].empty:
        df_hist = st.session_state["df_market"].copy()
    else:
        df_hist = None

    if df_hist is not None and not df_hist.empty and "close" in df_hist.columns and "volume" in df_hist.columns:
        df_enhanced = compute_historical_api_series(df_hist)
        recent_df = df_enhanced.tail(120).copy()

        # Dual-axis Plotly Chart
        fig_dual = make_subplots(specs=[[{"secondary_y": True}]])

        # Trace 1: Close Price Candlestick / Line
        fig_dual.add_trace(
            go.Scatter(
                x=recent_df["date"],
                y=recent_df["close"],
                name=f"{token} Close Price ($)",
                line=dict(color="#2563eb", width=2),
            ),
            secondary_y=False,
        )

        # Trace 2: Historical Asset Performance Index
        fig_dual.add_trace(
            go.Scatter(
                x=recent_df["date"],
                y=recent_df["Historical_API"],
                name="Asset Performance Index (Historical)",
                line=dict(color="#10b981", width=2.2, dash="solid"),
            ),
            secondary_y=True,
        )

        # Reference Thresholds
        fig_dual.add_hline(y=70, line_dash="dot", line_color="#10b981", secondary_y=True)
        fig_dual.add_hline(y=50, line_dash="dot", line_color="#f59e0b", secondary_y=True)

        fig_dual.update_layout(
            title=f"Price Trajectory vs. Contemporaneous Asset Performance Index (Last 120 Days)",
            height=380,
            margin=dict(l=20, r=20, t=40, b=20),
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        fig_dual.update_yaxes(title_text=f"{token} Price (USD)", secondary_y=False)
        fig_dual.update_yaxes(title_text="Asset Performance Index (0-100)", secondary_y=True, range=[0, 100])
        st.plotly_chart(fig_dual, use_container_width=True)
    else:
        recent_df = None
        st.info(f"ℹ️ Historical price dynamics and contemporaneous performance series currently unavailable for {token}.")

    st.markdown("---")

    # ROW 3: Feature Importance & Student A Owned Features Monitor
    f_col1, f_col2 = st.columns(2)

    with f_col1:
        st.subheader("📊 Normalized Feature Importance (XGBoost Gain)")
        meta = fetch_model_metadata(API_URL)
        if meta and "feature_importance" in meta:
            feat_imp = meta["feature_importance"]
        else:
            feat_imp = {"TrendStrength": 0.4107, "Return20": 0.3842, "Volatility20": 0.1195, "RelativeVolume": 0.0856}

        df_imp = pd.DataFrame(list(feat_imp.items()), columns=["Feature", "Contribution"]).sort_values("Contribution", ascending=True)  # type: ignore
        fig_bar = go.Figure(
            go.Bar(
                x=df_imp["Contribution"] * 100,
                y=df_imp["Feature"],
                orientation="h",
                marker=dict(color="#10b981", line=dict(color="#047857", width=1.5)),
                text=[f"{v * 100:.1f}%" for v in df_imp["Contribution"]],
                textposition="auto",
            )
        )
        fig_bar.update_layout(
            xaxis_title="Relative Contribution (%)",
            height=260,
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with f_col2:
        st.subheader("🧮 Student A Owned Features (Live Values)")
        owned_feats = fetch_student_a_features(API_URL, token)
        if not owned_feats and df_hist is not None and not df_hist.empty and len(df_hist) >= 20 and "close" in df_hist.columns:
            c = df_hist["close"]
            owned_feats = {
                "DailyReturn": round(float(c.pct_change().iloc[-1]), 6),
                "Return5": round(float(c.pct_change(5).iloc[-1]), 6),
                "Return20": round(float(c.pct_change(20).iloc[-1]), 6),
                "Momentum": round(float((c - c.shift(20)).iloc[-1]), 2),
            }

        if owned_feats:
            f_table = [
                {"Feature": "Daily Return", "Formula": "(Close<sub>t</sub> - Close<sub>t-1</sub>) / Close<sub>t-1</sub>", "Value": f"{owned_feats.get('DailyReturn', 0):+.4f}"},
                {"Feature": "5-Day Return", "Formula": "(Close<sub>t</sub> - Close<sub>t-5</sub>) / Close<sub>t-5</sub>", "Value": f"{owned_feats.get('Return5', 0):+.4f}"},
                {"Feature": "20-Day Return", "Formula": "(Close<sub>t</sub> - Close<sub>t-20</sub>) / Close<sub>t-20</sub>", "Value": f"{owned_feats.get('Return20', 0):+.4f}"},
                {"Feature": "Momentum Indicator", "Formula": "Close<sub>t</sub> - Close<sub>t-20</sub>", "Value": f"${owned_feats.get('Momentum', 0):+,.2f}"},
            ]
        else:
            f_table = [
                {"Feature": "Daily Return", "Formula": "(Close<sub>t</sub> - Close<sub>t-1</sub>) / Close<sub>t-1</sub>", "Value": "n/a"},
                {"Feature": "5-Day Return", "Formula": "(Close<sub>t</sub> - Close<sub>t-5</sub>) / Close<sub>t-5</sub>", "Value": "n/a"},
                {"Feature": "20-Day Return", "Formula": "(Close<sub>t</sub> - Close<sub>t-20</sub>) / Close<sub>t-20</sub>", "Value": "n/a"},
                {"Feature": "Momentum Indicator", "Formula": "Close<sub>t</sub> - Close<sub>t-20</sub>", "Value": "n/a"},
            ]
        render_html_table(pd.DataFrame(f_table))

    # ROW 4: Provenance Matrix & Model Governance
    prov_col, gov_col = st.columns([1, 1])

    with prov_col:
        st.subheader("🌐 Feature Provenance Across Microservices")
        st.write("Dynamic routing showing origin of each feature used in live inference:")
        prov_items = []
        for feat, src in provenance.items():
            if "peer" in src:
                badge = "🌐 Peer Service (Live HTTP)"
            elif "owned" in src:
                badge = "🟢 Student A (Owned)"
            else:
                badge = "🛡 Resilient Local Fallback"
            prov_items.append({"Feature": feat, "Source": badge, "Technical Route": src})
        render_html_table(pd.DataFrame(prov_items))

    with gov_col:
        st.subheader("🔍 Model Governance & Performance")
        eval_metrics = (meta.get("evaluation_metrics", {}) if meta else {})
        st.markdown(f"""
        - **Algorithm:** XGBoost Regressor (`xgboost==3.3.0`)
        - **Search Space Tuning:** Optuna with 7-Day Embargo (40 trials)
        - **Optimal Parameters:** `max_depth=2`, `n_estimators=150`, `learning_rate=0.0189`, `subsample=0.6`, `colsample_bytree=0.9`, `min_child_weight=4`
        """)
        m1, m2, m3 = st.columns(3)
        with m1:
            render_metric_card("Test RMSE", f"{eval_metrics.get('test_rmse', 14.640):.3f}", "-1.79 vs Naive Baseline", "#10b981")
        with m2:
            render_metric_card("Test MAE", f"{eval_metrics.get('test_mae', 10.469):.3f}", "-1.28 vs Naive Baseline", "#10b981")
        with m3:
            render_metric_card("Test R² Score", f"{eval_metrics.get('test_r2', 0.2274):.4f}", "+0.201 vs Baseline", "#10b981")

    # ROW 5: Interactive What-If Sensitivity Simulator (Formula Calculation)
    st.markdown("---")
    st.subheader("🧪 Interactive What-If Scenario Simulator (Formula Target Calculation)")
    st.markdown(
        "Evaluate component contribution and sensitivity of the mathematical **Asset Performance Index (API) target formula** "
        "across simulated market regimes (deterministic formula calculation, no live model inference called)."
    )

    st.caption("ℹ️ Note: This simulator calculates the target formula directly to explore theoretical market states:")

    preset = st.selectbox(
        "Select Scenario Preset:",
        options=[
            "Current Live Market Baseline",
            "🚀 Strong Bull Expansion (+25% Return, +0.10 Trend, 2.0x Vol)",
            "📉 Bear Liquidation (-20% Return, -0.15 Trend, High Volatility)",
            "🦀 Sideways Range Consolidation (Flat Return, Low Vol)",
            "⚡ Volume Spike Breakout (2.8x Vol Participation)",
        ],
        key="whatif_preset_choice",
    )

    if "Bull" in preset:
        def_ret, def_trend, def_vol, def_rel = 0.25, 0.10, 0.03, 2.0
    elif "Bear" in preset:
        def_ret, def_trend, def_vol, def_rel = -0.20, -0.15, 0.12, 1.4
    elif "Sideways" in preset:
        def_ret, def_trend, def_vol, def_rel = 0.01, 0.01, 0.025, 0.8
    elif "Volume" in preset:
        def_ret, def_trend, def_vol, def_rel = 0.08, 0.05, 0.05, 2.8
    else:
        def_ret = round(float(owned_feats.get("Return20", 0.064)) if owned_feats else 0.064, 3)
        def_trend = 0.03
        def_vol = 0.04
        def_rel = 1.1

    sim_col1, sim_col2, sim_col3, sim_col4 = st.columns(4)
    with sim_col1:
        ret_opts = [-0.30, -0.20, -0.10, 0.0, 0.05, 0.10, 0.20, 0.30, 0.50]
        if def_ret not in ret_opts:
            ret_opts.append(def_ret)
            ret_opts.sort()
        sim_ret20 = st.selectbox("Return20 (Student A)", options=ret_opts, index=ret_opts.index(def_ret), format_func=lambda x: f"{x*100:+.1f}%", key="sel_sim_ret20")
    with sim_col2:
        trend_opts = [-0.20, -0.15, -0.08, 0.0, 0.03, 0.08, 0.15, 0.20]
        if def_trend not in trend_opts:
            trend_opts.append(def_trend)
            trend_opts.sort()
        sim_trend = st.selectbox("TrendStrength (Student B)", options=trend_opts, index=trend_opts.index(def_trend), format_func=lambda x: f"{x:+.2f}", key="sel_sim_trend")
    with sim_col3:
        vol_opts = [0.015, 0.025, 0.04, 0.06, 0.09, 0.12, 0.15]
        if def_vol not in vol_opts:
            vol_opts.append(def_vol)
            vol_opts.sort()
        sim_vol = st.selectbox("Volatility20 (Student C)", options=vol_opts, index=vol_opts.index(def_vol), format_func=lambda x: f"{x:.3f}", key="sel_sim_vol")
    with sim_col4:
        rel_opts = [0.4, 0.8, 1.1, 1.5, 2.0, 2.8]
        if def_rel not in rel_opts:
            rel_opts.append(def_rel)
            rel_opts.sort()
        sim_relvol = st.selectbox("RelativeVolume (Student D)", options=rel_opts, index=rel_opts.index(def_rel), format_func=lambda x: f"{x:.1f}x", key="sel_sim_rel")

    # Simulated API Score computation (Formula target calculation)
    sim_rs = np.clip((sim_ret20 + 0.20) / 0.40, 0.0, 1.0)
    sim_ts = np.clip((sim_trend + 0.10) / 0.20, 0.0, 1.0)
    sim_rv = np.clip(sim_relvol, 0.0, 2.0) / 2.0
    sim_ps = 1.0 - sim_vol
    simulated_api = 100.0 * (0.40 * sim_rs + 0.30 * sim_ts + 0.20 * sim_rv + 0.10 * sim_ps)
    delta_vs_pred = simulated_api - pred_value if pred_value is not None else 0.0

    res_col1, res_col2 = st.columns([1, 2])
    with res_col1:
        render_metric_card(
            label="Simulated Target API (Formula)",
            value=f"{simulated_api:.1f} / 100",
            delta=f"{delta_vs_pred:+.1f} vs Current Forecast" if pred_value is not None else "Formula Calculation",
            delta_color=("#10b981" if delta_vs_pred >= 0 else "#ef4444") if pred_value is not None else "#2563eb",
        )
    with res_col2:
        regime_note = "🟢 High bullish continuation regime." if simulated_api >= 65 else ("🟡 Neutral consolidation regime." if simulated_api >= 50 else "🔴 Defensive risk regime.")
        st.info(
            f"**Formula Target Calculation:** Under these simulated parameters ({sim_ret20:+.1%} momentum, "
            f"{sim_trend:+.2f} trend strength, and {sim_relvol:.1f}x volume participation), the mathematical target "
            f"formula evaluates to **{simulated_api:.1f} / 100**."
            + (f" (A shift of **{delta_vs_pred:+.1f} points** vs the current forecast). " if pred_value is not None else " ")
            + f"{regime_note}"
        )

    # ROW 6: Multi-Model Benchmark Comparison Table
    st.markdown("---")
    st.subheader("📋 Empirical Model Evaluation & Multi-Model Benchmarks")
    st.markdown(
        "Chronological hold-out evaluation on **832 unseen test observations** (8 cryptocurrencies, June–October 2026) "
        "with a 7-day chronological embargo. Tuned via 40 Optuna TPE validation trials."
    )

    benchmark_records = [
        {"Model Architecture": "Naive Persistence Baseline", "Test RMSE": "16.434", "Test MAE": "11.751", "Test R²": "0.0265", "Benchmark Role": "Baseline (ŷ<sub>t+7</sub> = API<sub>t</sub>)"},
        {"Model Architecture": "Structural Carry-Forward (CarryAPI)", "Test RMSE": "14.925", "Test MAE": "10.446", "Test R²": "0.1971", "Benchmark Role": "Structural overlap baseline (65% known data)"},
        {"Model Architecture": "Ridge Regression (L2)", "Test RMSE": "15.368", "Test MAE": "11.199", "Test R²": "0.1487", "Benchmark Role": "Linear Regularized Baseline"},
        {"Model Architecture": "Default XGBoost (Untuned)", "Test RMSE": "16.994", "Test MAE": "12.456", "Test R²": "-0.0409", "Benchmark Role": "Untuned Hyperparameters (Overfit)"},
        {"Model Architecture": "Optuna-Tuned XGBoost (150 trees)", "Test RMSE": "14.640", "Test MAE": "10.469", "Test R²": "0.2274", "Benchmark Role": "🏆 Production Champion (Lowest RMSE & Highest R²)"},
    ]
    render_html_table(pd.DataFrame(benchmark_records))

    st.markdown("##### 🛡️ Peer Microservice Outage Resilience & Graceful Degradation")
    outage_records = [
        {"Outage Scenario": "All Peers Operational (Normal)", "Test RMSE": "14.64", "Test MAE": "10.47", "Test R²": "0.227", "System Degradation State": "Full Feature Precision"},
        {"Outage Scenario": "Student D Offline (RelativeVolume=NaN)", "Test RMSE": "14.60", "Test MAE": "10.58", "Test R²": "0.232", "System Degradation State": "Negligible Impact (+0.11 MAE)"},
        {"Outage Scenario": "Student C Offline (Volatility20=NaN)", "Test RMSE": "15.81", "Test MAE": "11.10", "Test R²": "0.099", "System Degradation State": "Graceful Degradation (+0.63 MAE)"},
        {"Outage Scenario": "Student B Offline (TrendStrength=NaN)", "Test RMSE": "19.22", "Test MAE": "16.54", "Test R²": "-0.331", "System Degradation State": "Operational via Native NaN Routing"},
        {"Outage Scenario": "All Peer APIs Offline (Cold-Start)", "Test RMSE": "20.83", "Test MAE": "18.04", "Test R²": "-0.565", "System Degradation State": "Zero Crashes / HTTP 200 via Fallback"},
    ]
    render_html_table(pd.DataFrame(outage_records))

    st.caption(
        "ℹ️ **Platform Reproducibility:** Under pinned environment dependencies (NumPy 2.5.4, XGBoost 3.3.0, Optuna 4.9.0), "
        "underlying OS math libraries (macOS Darwin vs Linux) may guide Optuna into slightly different candidate trees "
        "(e.g., Linux 550 trees, test RMSE 14.32, R² 0.261 vs macOS 150 trees, RMSE 14.64, R² 0.227) within the same high-performing basin."
    )

    # ROW 7: Mathematical Formulation Expander
    with st.expander("📐 Mathematical Target Formulation & Leakage Prevention Architecture"):
        st.markdown(r"""
        ### 1. Asset Performance Index (API) Formulation
        The Asset Performance Index evaluates multi-dimensional crypto market dynamics at time $t$:
        $$\text{API}_t = 100 \times \left(0.40 \cdot \text{RS}_t + 0.30 \cdot \text{TS}_t + 0.20 \cdot \text{RV}_t + 0.10 \cdot \text{PS}_t\right)$$

        Where:
        - **$\text{RS}_t$ (Return Strength, 40%):** $\text{clip}\left(\frac{\text{Return20}_t + 0.20}{0.40}, 0, 1\right)$
        - **$\text{TS}_t$ (Trend Strength, 30%):** $\text{clip}\left(\frac{\text{TrendStrength}_t + 0.10}{0.20}, 0, 1\right)$
        - **$\text{RV}_t$ (Relative Volume, 20%):** $\frac{\min(\text{RelativeVolume}_t, 2)}{2}$
        - **$\text{PS}_t$ (Price Stability, 10%):** $1 - \text{Volatility20}_t$

        ### 2. +7-Day Predictive Horizon ($t+7$)
        To guarantee **zero data leakage** and solve a true predictive problem:
        $$\text{Target}_t = \text{API}_{t+7}$$
        The model inputs only use information up to time $t$. The final 7 days of historical observations are held out during training since their future ground truth is not yet realized.
        """)

    # ROW 8: Export Research Dataset
    st.markdown("---")
    if recent_df is not None and not recent_df.empty:
        csv_data = recent_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"📥 Download {token} Historical & Computed API Dataset (CSV)",
            data=csv_data,
            file_name=f"{token}_asset_performance_data.csv",
            mime="text/csv",
            key=f"download_{token}_csv",
        )
    else:
        st.caption(f"ℹ️ Historical dataset download unavailable for {token}.")

