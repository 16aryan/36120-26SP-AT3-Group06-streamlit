"""UTS 36120 Advanced Machine Learning Applications (Spring 2026)
Assessment Task 3: Cryptocurrency Financial Intelligence Platform
Group 06 Streamlit Web Application
"""

import urllib.request
import json
from datetime import datetime, timezone
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from students.student_a import render_student_a_page
from students.student_b import render_student_b_page
from students.student_c import render_student_c_page
from students.student_d import render_student_d_page

# Page Configuration
st.set_page_config(
    page_title="Crypto Financial Intelligence Platform | Group 06",
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Supported Cryptocurrencies per Specification
SUPPORTED_TOKENS = {
    "BTC": {"name": "Bitcoin", "kraken_pair": "XXBTZUSD"},
    "ETH": {"name": "Ethereum", "kraken_pair": "XETHZUSD"},
    "SOL": {"name": "Solana", "kraken_pair": "SOLUSD"},
    "XRP": {"name": "Ripple", "kraken_pair": "XXRPZUSD"},
    "DOGE": {"name": "Dogecoin", "kraken_pair": "XDGUSD"},
    "XMR": {"name": "Monero", "kraken_pair": "XXMRZUSD"},
    "XLM": {"name": "Stellar", "kraken_pair": "XXLMZUSD"},
    "TRX": {"name": "Tron", "kraken_pair": "TRXUSD"},
}


@st.cache_data(ttl=600)
def fetch_live_market_data(token: str) -> pd.DataFrame:
    """Dynamically fetch daily OHLCV from Kraken REST API."""
    pair = SUPPORTED_TOKENS.get(token, {}).get("kraken_pair", "XXBTZUSD")
    url = f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Streamlit-App/1.0)"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            keys = [k for k in data.get("result", {}).keys() if k != "last"]
            raw_candles = data["result"][keys[0]]
            df = pd.DataFrame(
                raw_candles,
                columns=["time", "open", "high", "low", "close", "vwap", "volume", "count"],
            )
            df["date"] = pd.to_datetime(df["time"], unit="s", utc=True)
            for col in ["open", "high", "low", "close", "volume"]:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            return df.sort_values("date").reset_index(drop=True)
    except Exception as exc:
        st.warning(f"Could not retrieve dynamic API data: {exc}. Using simulated buffer.")
        # Fallback buffer if network issue
        dates = pd.date_range(end=datetime.now(timezone.utc), periods=90, freq="D")
        return pd.DataFrame({
            "date": dates,
            "open": 65000,
            "high": 66000,
            "low": 64000,
            "close": 65500,
            "volume": 12000,
        })


# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.title("🪙 Group 06 Platform")
    st.markdown("### Cryptocurrency Selection")
    selected_token = st.selectbox(
        "Select Cryptocurrency:",
        options=list(SUPPORTED_TOKENS.keys()),
        format_func=lambda x: f"{x} - {SUPPORTED_TOKENS[x]['name']}",
        index=0,
    )

    st.markdown("---")
    st.markdown("### System Architecture")
    st.caption("• **Frontend:** Streamlit Cloud\n• **Backend:** 4 Distributed FastAPI Microservices (Render)\n• **Forecast Horizon:** +7 Days Ahead")
    st.caption(f"Last updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")


# --- HOMEPAGE / OVERVIEW TAB ---
def render_homepage(token: str, df: pd.DataFrame):
    st.title(f"📊 {SUPPORTED_TOKENS[token]['name']} ({token}) - Financial Intelligence Overview")
    st.markdown("Real-time distributed analytics, market features, and machine learning forecasts across all 4 student analytical domains.")

    # High-level Metrics Header
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    day_change = ((latest["close"] - prev["close"]) / prev["close"]) * 100

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(f"Current {token} Price", f"${latest['close']:,.2f}", f"{day_change:+.2f}% (24h)")
    with col2:
        st.metric("24h High", f"${latest['high']:,.2f}")
    with col3:
        st.metric("24h Low", f"${latest['low']:,.2f}")
    with col4:
        st.metric("Trading Volume", f"{latest['volume']:,.0f}")

    st.markdown("---")
    st.subheader("📈 Four Analytical Dimensions (1 Visualisation per Student)")

    # 4 Visualizations Grid
    v_col1, v_col2 = st.columns(2)
    with v_col1:
        st.markdown("#### 🟢 Student A: Asset Performance & Return Momentum")
        df["Return20"] = df["close"].pct_change(20) * 100
        fig_a = go.Figure()
        fig_a.add_trace(go.Scatter(x=df["date"], y=df["Return20"], name="20-Day Return %", line=dict(color="#10b981", width=2)))
        fig_a.update_layout(title="Historical 20-Day Return Momentum (%)", height=300, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_a, use_container_width=True)

    with v_col2:
        st.markdown("#### 🔴 Student B: Moving Average Trend Structure")
        df["MA5"] = df["close"].rolling(5).mean()
        df["MA20"] = df["close"].rolling(20).mean()
        fig_b = go.Figure()
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["close"], name="Close Price", line=dict(color="#64748b", width=1)))
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["MA5"], name="MA5", line=dict(color="#f59e0b", width=1.5)))
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["MA20"], name="MA20", line=dict(color="#ef4444", width=2)))
        fig_b.update_layout(title="5-Day vs 20-Day Moving Average Structure", height=300, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_b, use_container_width=True)

    v_col3, v_col4 = st.columns(2)
    with v_col3:
        st.markdown("#### 🟣 Student C: 20-Day Rolling Volatility Risk")
        df["DailyReturn"] = df["close"].pct_change()
        df["Volatility20"] = df["DailyReturn"].rolling(20).std() * 100
        fig_c = go.Figure()
        fig_c.add_trace(go.Scatter(x=df["date"], y=df["Volatility20"], name="20-Day Volatility %", fill='tozeroy', line=dict(color="#8b5cf6", width=2)))
        fig_c.update_layout(title="Rolling Volatility Spectrum (%)", height=300, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_c, use_container_width=True)

    with v_col4:
        st.markdown("#### 🟩 Student D: Trading Volume & Relative Participation")
        df["SMA20_Vol"] = df["volume"].rolling(20).mean()
        df["RelVol"] = df["volume"] / df["SMA20_Vol"]
        fig_d = go.Figure()
        fig_d.add_trace(go.Bar(x=df["date"], y=df["RelVol"], name="Relative Volume", marker_color="#06b6d4"))
        fig_d.add_hline(y=1.0, line_dash="dash", line_color="red", annotation_text="Benchmark Baseline (1.0)")
        fig_d.update_layout(title="Relative Volume Participation Ratio", height=300, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_d, use_container_width=True)


# --- MAIN NAVIGATION TABS ---
tab_home, tab_a, tab_b, tab_c, tab_d = st.tabs([
    "🏠 Homepage Overview",
    "🟢 Asset Performance Index (Student A)",
    "🔴 Market Risk Index (Student B)",
    "🟣 Trend Category (Student C)",
    "🟩 Trading Opportunity Rating (Student D)",
])

df_market = fetch_live_market_data(selected_token)

with tab_home:
    render_homepage(selected_token, df_market)

with tab_a:
    render_student_a_page(selected_token)

with tab_b:
    render_student_b_page(selected_token)

with tab_c:
    render_student_c_page(selected_token)

with tab_d:
    render_student_d_page(selected_token)
