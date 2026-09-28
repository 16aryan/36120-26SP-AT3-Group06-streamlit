"""UTS 36120 Advanced Machine Learning Applications (Spring 2026)
Assessment Task 3: Cryptocurrency Financial Intelligence Platform
Student A: Asset Performance Analytics Frontend (Aryan Goel - 26040826)
"""

import os
import sys
from pathlib import Path

# Ensure root directory is on sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import urllib.request
import json
from datetime import datetime, timezone
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from students.student_a import render_student_a_page

# Graceful dynamic loading of peer student modules if merged in future
try:
    from students.student_b import render_student_b_page
except ImportError:
    render_student_b_page = None

try:
    from students.student_c import render_student_c_page
except ImportError:
    render_student_c_page = None

try:
    from students.student_d import render_student_d_page
except ImportError:
    render_student_d_page = None

# Page Configuration
st.set_page_config(
    page_title="Asset Performance Analytics | Student A (26040826)",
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
        key="main_crypto_token_selector",
    )

    st.markdown("---")
    st.markdown("### Student A Information")
    st.caption("• **Student:** Aryan Goel\n• **ID:** 26040826\n• **Role:** Asset Performance Analytics\n• **Model:** XGBoost Regressor (+7 Days)\n• **Backend:** Render FastAPI Microservice")
    st.caption(f"Last updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")


def render_metric_card(label: str, value: str, delta: str = None, delta_color: str = None):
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


# --- HOMEPAGE / OVERVIEW ---
def render_homepage(token: str, df: pd.DataFrame):
    st.title(f"📊 {SUPPORTED_TOKENS[token]['name']} ({token}) - Asset Performance Overview")
    st.markdown("Dynamic market intelligence and machine learning analytics developed by **Student A (Aryan Goel - 26040826)**.")

    latest = df.iloc[-1]
    prev = df.iloc[-2]
    day_change = ((latest["close"] - prev["close"]) / prev["close"]) * 100

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card(f"Current {token} Price", f"${latest['close']:,.2f}", f"{day_change:+.2f}% (24h)", "#10b981" if day_change >= 0 else "#ef4444")
    with col2:
        render_metric_card("24h High", f"${latest['high']:,.2f}")
    with col3:
        render_metric_card("24h Low", f"${latest['low']:,.2f}")
    with col4:
        render_metric_card("Trading Volume", f"{latest['volume']:,.0f}")

    st.markdown("---")
    st.subheader(f"📈 Student A Market Analytics: Price Dynamics & 20-Day Return Momentum")

    df["DailyReturn"] = df["close"].pct_change() * 100
    df["Return20"] = df["close"].pct_change(20) * 100

    v_col1, v_col2 = st.columns(2)
    with v_col1:
        st.markdown("#### Historical Price Action (Close)")
        fig_price = go.Figure()
        fig_price.add_trace(go.Scatter(x=df["date"], y=df["close"], name="Close Price", line=dict(color="#2563eb", width=2)))
        fig_price.update_layout(title=f"{token} Daily Close Price ($)", height=320, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_price, use_container_width=True)

    with v_col2:
        st.markdown("#### Student A Feature: 20-Day Return Momentum (Return20)")
        fig_ret = go.Figure()
        fig_ret.add_trace(go.Scatter(x=df["date"], y=df["Return20"], name="Return20 (%)", line=dict(color="#10b981", width=2)))
        fig_ret.add_hline(y=0.0, line_dash="dash", line_color="gray")
        fig_ret.update_layout(title=f"20-Day Return Momentum (%) [Owned by Student A]", height=320, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_ret, use_container_width=True)


# --- DYNAMIC TABS BASED ON AVAILABLE MODULES ---
tab_titles = ["🏠 Market Overview", "🟢 Asset Performance Index (Student A)"]
if render_student_b_page:
    tab_titles.append("🔴 Market Risk Index (Student B)")
if render_student_c_page:
    tab_titles.append("🟣 Trend Category (Student C)")
if render_student_d_page:
    tab_titles.append("🟩 Trading Opportunity Rating (Student D)")

tabs = st.tabs(tab_titles)
df_market = fetch_live_market_data(selected_token)
st.session_state["df_market"] = df_market

with tabs[0]:
    render_homepage(selected_token, df_market)

with tabs[1]:
    render_student_a_page(selected_token, df_market=df_market)

if render_student_b_page and len(tabs) > 2:
    with tabs[2]:
        render_student_b_page(selected_token)

if render_student_c_page and len(tabs) > 3:
    with tabs[3]:
        render_student_c_page(selected_token)

if render_student_d_page and len(tabs) > 4:
    with tabs[4]:
        render_student_d_page(selected_token)
