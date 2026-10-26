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
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from students.student_a import render_student_a_page

# Graceful dynamic loading of peer student modules if merged in future
try:
    from students.student_b import render_student_b_page
except ImportError:
    render_student_b_page = None

try:
    from students.student_c import render_student_c_page  # type: ignore
except ImportError:
    render_student_c_page = None

try:
    from students.student_d import render_student_d_page
except ImportError:
    render_student_d_page = None

# Platform View Navigation Titles
tab_titles = ["🏠 Market Overview", "🟢 Asset Performance Index (Student A)"]
if render_student_b_page:
    tab_titles.append("🔴 Market Risk Index (Student B)")
if render_student_c_page:
    tab_titles.append("🟣 Trend Category (Student C)")
if render_student_d_page:
    tab_titles.append("🟩 Trading Opportunity Rating (Student D)")

if "active_view_selector" not in st.session_state:
    st.session_state["active_view_selector"] = tab_titles[0]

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


@st.cache_data(ttl=1800)
def fetch_live_market_data(token: str) -> pd.DataFrame:
    """Dynamically fetch daily OHLCV from Kraken REST API with 30-minute caching."""
    pair = SUPPORTED_TOKENS.get(token, {}).get("kraken_pair", "XXBTZUSD")
    url = f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Streamlit-App/1.0)"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            keys = [k for k in data.get("result", {}).keys() if k != "last"]
            raw_candles = data["result"][keys[0]]
            df = pd.DataFrame(
                raw_candles,
                columns=["time", "open", "high", "low", "close", "vwap", "volume", "count"],  # type: ignore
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



def select_crypto_token(t: str):
    st.session_state["main_crypto_token_selector"] = t

def select_view_callback(v: str):
    st.session_state["active_view_selector"] = v


# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.title("🪙 Group 06 Platform")

    st.markdown("""
    <div style="background: #f1f5f9; border: 2px solid #cbd5e1; border-radius: 12px; padding: 12px 14px; margin-top: 8px; margin-bottom: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
        <div style="font-size: 0.88rem; font-weight: 800; color: #1e3a8a; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 2px;">
            🪙 Select Cryptocurrency
        </div>
        <div style="font-size: 0.78rem; color: #64748b;">
            Choose asset to update live forecasts:
        </div>
    </div>
    """, unsafe_allow_html=True)

    selected_token = st.selectbox(
        "Select Cryptocurrency:",
        options=list(SUPPORTED_TOKENS.keys()),
        format_func=lambda x: f"{x} — {SUPPORTED_TOKENS[x]['name']}",
        index=0,
        label_visibility="collapsed",
        key="main_crypto_token_selector",
    )

    # Quick Switch Pill Buttons
    st.caption("Quick Switch Top Assets:")
    q_col1, q_col2, q_col3, q_col4 = st.columns(4)
    quick_tokens = ["BTC", "ETH", "SOL", "DOGE"]
    for col, q_tok in zip([q_col1, q_col2, q_col3, q_col4], quick_tokens):
        with col:
            b_type = "primary" if selected_token == q_tok else "secondary"
            st.button(
                q_tok,
                key=f"quick_tok_{q_tok}",
                type=b_type,
                use_container_width=True,
                on_click=select_crypto_token,
                args=(q_tok,),
            )

    st.markdown("---")
    st.markdown("### 👤 Student A Information")
    st.caption("• **Student:** Aryan Goel\n• **ID:** 26040826\n• **Role:** Asset Performance Analytics\n• **Target:** Asset Performance Index (API)\n• **Model:** XGBoost Regressor (+7 Days)\n• **Backend:** Render FastAPI Microservice")

    # Direct button to jump to Student A's Asset Performance Index & Metrics
    st.button(
        "📊 View Student A Metrics (API)",
        use_container_width=True,
        type="primary",
        key="sidebar_student_a_metrics_btn",
        on_click=select_view_callback,
        args=(tab_titles[1],),
    )

    st.button(
        "🏠 Return to Market Overview",
        use_container_width=True,
        key="sidebar_home_btn",
        on_click=select_view_callback,
        args=(tab_titles[0],),
    )

    st.caption(f"Last updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")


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
    st.subheader(f"📈 Group 06 Financial Intelligence: Four Student Analytics Visualisations ({token})")
    st.caption("Each visualization corresponds to engineered features owned by a student within the distributed platform.")

    df["DailyReturn"] = df["close"].pct_change()
    df["Return20"] = df["close"].pct_change(20) * 100
    df["MA5"] = df["close"].rolling(5).mean()
    df["MA20"] = df["close"].rolling(20).mean()
    df["TrendStrength"] = ((df["MA5"] / df["MA20"]) - 1.0) * 100
    df["Volatility20"] = df["DailyReturn"].rolling(20).std() * 100
    df["SMA20_Volume"] = df["volume"].rolling(20).mean()
    df["RelativeVolume"] = np.where(df["SMA20_Volume"] > 0, df["volume"] / df["SMA20_Volume"], 1.0)

    # 2x2 Grid: 4 Visualisations (1 per student)
    row1_c1, row1_c2 = st.columns(2)
    with row1_c1:
        st.markdown("#### 🟢 Visualisation 1 (Student A): Price Action & Return Momentum (`Return20`)")
        fig_a = make_subplots(specs=[[{"secondary_y": True}]])
        fig_a.add_trace(go.Scatter(x=df["date"], y=df["close"], name="Close Price ($)", line=dict(color="#2563eb", width=2)), secondary_y=False)
        fig_a.add_trace(go.Scatter(x=df["date"], y=df["Return20"], name="Return20 (%)", line=dict(color="#10b981", width=1.8, dash="dot")), secondary_y=True)
        fig_a.add_hline(y=0.0, line_dash="dash", line_color="gray", secondary_y=True)
        fig_a.update_layout(title="Student A Feature: Price & 20-Day Momentum", height=320, margin=dict(l=20, r=20, t=35, b=20), hovermode="x unified")
        st.plotly_chart(fig_a, use_container_width=True)

    with row1_c2:
        st.markdown("#### 🔴 Visualisation 2 (Student B): Moving Averages & Trend Strength (`MA5`, `MA20`)")
        fig_b = make_subplots(specs=[[{"secondary_y": True}]])
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["close"], name="Close", line=dict(color="#64748b", width=1)), secondary_y=False)
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["MA5"], name="MA5", line=dict(color="#f97316", width=2)), secondary_y=False)
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["MA20"], name="MA20", line=dict(color="#dc2626", width=2)), secondary_y=False)
        fig_b.add_trace(go.Scatter(x=df["date"], y=df["TrendStrength"], name="TrendStrength (%)", line=dict(color="#e11d48", width=1.5, dash="dot")), secondary_y=True)
        fig_b.update_layout(title="Student B Feature: 5-Day vs 20-Day Trend Dynamics", height=320, margin=dict(l=20, r=20, t=35, b=20), hovermode="x unified")
        st.plotly_chart(fig_b, use_container_width=True)

    row2_c1, row2_c2 = st.columns(2)
    with row2_c1:
        st.markdown("#### 🟣 Visualisation 3 (Student C): 20-Day Rolling Volatility (`Volatility20`)")
        fig_c = go.Figure()
        fig_c.add_trace(go.Scatter(x=df["date"], y=df["Volatility20"], name="Volatility20 (%)", fill="tozeroy", line=dict(color="#8b5cf6", width=2)))
        fig_c.add_hline(y=5.0, line_dash="dash", line_color="#ef4444", annotation_text="High Volatility Threshold (5%)")
        fig_c.update_layout(title="Student C Feature: 20-Day Rolling Standard Deviation", height=320, margin=dict(l=20, r=20, t=35, b=20))
        st.plotly_chart(fig_c, use_container_width=True)

    with row2_c2:
        st.markdown("#### 🟩 Visualisation 4 (Student D): Daily Volume & 20-Day Volume SMA (`RelativeVolume`)")
        fig_d = make_subplots(specs=[[{"secondary_y": True}]])
        fig_d.add_trace(go.Bar(x=df["date"], y=df["volume"], name="Daily Volume", marker_color="#cbd5e1"), secondary_y=False)
        fig_d.add_trace(go.Scatter(x=df["date"], y=df["SMA20_Volume"], name="SMA20 Volume", line=dict(color="#059669", width=2)), secondary_y=False)
        fig_d.add_trace(go.Scatter(x=df["date"], y=df["RelativeVolume"], name="RelativeVolume Ratio", line=dict(color="#10b981", width=1.8, dash="dot")), secondary_y=True)
        fig_d.add_hline(y=1.0, line_dash="dash", line_color="gray", secondary_y=True)
        fig_d.update_layout(title="Student D Feature: Volume Participation & Moving Average", height=320, margin=dict(l=20, r=20, t=35, b=20), hovermode="x unified")
        st.plotly_chart(fig_d, use_container_width=True)


# --- DYNAMIC NAVIGATION (LAZY-LOADED FOR INSTANT APP STARTUP) ---

# Prominent marker navigation header banner
st.markdown("""
<div style="background: linear-gradient(90deg, #0f172a 0%, #1e3a8a 50%, #2563eb 100%); padding: 12px 20px; border-radius: 12px; margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 4px 6px rgba(15, 23, 42, 0.15);">
    <div style="color: #ffffff; font-weight: 700; font-size: 1.12rem; letter-spacing: 0.01em;">
        🧭 Assessment Platform Navigation &mdash; Select Student Module
    </div>
    <div style="background: rgba(255,255,255,0.22); color: #ffffff; padding: 5px 14px; border-radius: 7px; font-size: 0.85rem; font-weight: 700; letter-spacing: 0.02em;">
        UTS 36120 AT3 Group 06
    </div>
</div>
<style>
div[data-testid="stSegmentedControl"] {
    width: 100% !important;
    margin-bottom: 20px !important;
}
div[data-testid="stSegmentedControl"] > div {
    display: flex !important;
    width: 100% !important;
    gap: 10px !important;
    background: #f8fafc !important;
    padding: 6px !important;
    border-radius: 12px !important;
    border: 1.5px solid #cbd5e1 !important;
    box-sizing: border-box !important;
}
div[data-testid="stSegmentedControl"] button {
    flex: 1 1 0 !important;
    min-height: 52px !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    border-radius: 9px !important;
    padding: 10px 16px !important;
    background: #ffffff !important;
    color: #1e293b !important;
    border: 1.5px solid #cbd5e1 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06) !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-sizing: border-box !important;
}
div[data-testid="stSegmentedControl"] button:hover {
    background: #f1f5f9 !important;
    border-color: #2563eb !important;
    box-shadow: 0 3px 8px rgba(37, 99, 235, 0.15) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stSegmentedControl"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    border-color: #1d4ed8 !important;
    box-shadow: 0 3px 10px rgba(37, 99, 235, 0.35) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stSegmentedControl"] button[aria-selected="true"] p,
div[data-testid="stSegmentedControl"] button[aria-selected="true"] span,
div[data-testid="stSegmentedControl"] button[aria-selected="true"] div {
    color: #ffffff !important;
    font-weight: 700 !important;
}
div[data-testid="stRadio"] {
    width: 100% !important;
    margin-bottom: 20px !important;
}
div[data-testid="stRadio"] > label,
div[data-testid="stRadio"] label[data-testid="stWidgetLabel"] {
    display: none !important;
    height: 0 !important;
    min-height: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
    box-shadow: none !important;
}
div[data-testid="stRadio"] > div,
div[data-testid="stRadio"] div[data-testid="stRadioGroup"],
div[data-testid="stRadio"] div[role="radiogroup"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 10px !important;
    width: 100% !important;
    max-width: 100% !important;
    background: #f8fafc !important;
    padding: 6px !important;
    border-radius: 12px !important;
    border: 1.5px solid #cbd5e1 !important;
    box-sizing: border-box !important;
    overflow-x: auto !important;
}
div[data-testid="stRadio"] label,
div[data-testid="stRadio"] [data-baseweb="radio"] {
    flex: 1 1 0px !important;
    min-width: 0 !important;
    min-height: 52px !important;
    max-height: 58px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    background: #ffffff !important;
    padding: 10px 16px !important;
    border-radius: 9px !important;
    border: 1.5px solid #cbd5e1 !important;
    cursor: pointer !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06) !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    margin: 0 !important;
    box-sizing: border-box !important;
}
div[data-testid="stRadio"] label:hover,
div[data-testid="stRadio"] [data-baseweb="radio"]:hover {
    background: #f1f5f9 !important;
    border-color: #2563eb !important;
    box-shadow: 0 3px 8px rgba(37, 99, 235, 0.15) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stRadio"] label div:empty,
div[data-testid="stRadio"] label span:empty,
div[data-testid="stRadio"] label > div:first-child,
div[data-testid="stRadio"] label > span:first-child,
div[data-testid="stRadio"] label > div:not(:has([data-testid="stMarkdownContainer"])),
div[data-testid="stRadio"] [data-baseweb="radio"] div:empty,
div[data-testid="stRadio"] [data-baseweb="radio"] span:empty,
div[data-testid="stRadio"] [data-baseweb="radio"] > div:first-child,
div[data-testid="stRadio"] [data-baseweb="radio"] > span:first-child,
div[data-testid="stRadio"] [data-baseweb="radio"] > div:not(:has([data-testid="stMarkdownContainer"])),
div[data-testid="stRadio"] input,
div[data-testid="stRadio"] svg {
    display: none !important;
    visibility: hidden !important;
    width: 0 !important;
    height: 0 !important;
    min-width: 0 !important;
    max-width: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    opacity: 0 !important;
    position: absolute !important;
    pointer-events: none !important;
}
div[data-testid="stRadio"] [data-testid="stMarkdownContainer"] {
    width: 100% !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
}
div[data-testid="stRadio"] label p,
div[data-testid="stRadio"] label span,
div[data-testid="stRadio"] [data-baseweb="radio"] p,
div[data-testid="stRadio"] [data-baseweb="radio"] span {
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: #1e293b !important;
    text-align: center !important;
    line-height: 1.25 !important;
    margin: 0 !important;
    white-space: nowrap !important;
}
div[data-testid="stRadio"] label:has(input:checked),
div[data-testid="stRadio"] label[aria-checked="true"],
div[data-testid="stRadio"] label[data-checked="true"],
div[data-testid="stRadio"] [data-baseweb="radio"]:has(input:checked),
div[data-testid="stRadio"] [data-baseweb="radio"][aria-checked="true"] {
    background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%) !important;
    border-color: #1d4ed8 !important;
    box-shadow: 0 3px 10px rgba(37, 99, 235, 0.35) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stRadio"] label:has(input:checked) p,
div[data-testid="stRadio"] label:has(input:checked) span,
div[data-testid="stRadio"] label[aria-checked="true"] p,
div[data-testid="stRadio"] label[aria-checked="true"] span,
div[data-testid="stRadio"] label[data-checked="true"] p,
div[data-testid="stRadio"] label[data-checked="true"] span,
div[data-testid="stRadio"] [data-baseweb="radio"]:has(input:checked) p,
div[data-testid="stRadio"] [data-baseweb="radio"]:has(input:checked) span {
    color: #ffffff !important;
    font-weight: 700 !important;
}
div[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    border: 2px solid #2563eb !important;
    border-radius: 10px !important;
    background-color: #ffffff !important;
    min-height: 48px !important;
}
div[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
div[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[data-baseweb="select"] div {
    font-size: 1.12rem !important;
    font-weight: 700 !important;
    color: #0f172a !important;
}
</style>
""", unsafe_allow_html=True)

# Modern horizontal navigation tabs (styled as large interactive button cards via CSS)
active_view = st.radio(
    "Select Platform View:",
    options=tab_titles,
    horizontal=True,
    label_visibility="collapsed",
    key="active_view_selector",
)

df_market = fetch_live_market_data(selected_token)
st.session_state["df_market"] = df_market

# Safe named view dispatch for all allocated student modules
view_dispatch = {
    tab_titles[0]: lambda t: render_homepage(t, df_market),
    tab_titles[1]: render_student_a_page,
}
if render_student_b_page:
    view_dispatch["🔴 Market Risk Index (Student B)"] = render_student_b_page
if render_student_c_page:
    view_dispatch["🟣 Trend Category (Student C)"] = render_student_c_page
if render_student_d_page:
    view_dispatch["🟩 Trading Opportunity Rating (Student D)"] = render_student_d_page

if active_view in view_dispatch:
    view_dispatch[active_view](selected_token)

