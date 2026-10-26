# UTS 36120 Advanced Machine Learning Applications (Spring 2026)
# Assessment Task 3: Cryptocurrency Financial Intelligence Platform
## Student A: Asset Performance Analytics Frontend (Aryan Goel - 26040826)

---

> 📄 **Comprehensive Contribution Log & Verification Matrix:** See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for Student A's full platform architecture breakdown, user experience design, and the complete integration checklist across Students A, B, C, and D.

## 👥 Group 06 Team Profile & Task Allocation
- **Group:** Group 06 (UTS 36120 Spring 2026)
- **Runtime Environment:** Python 3.12.13 (`streamlit==1.59.0`, `pandas==2.2.2`)
- **Student A:** Aryan Goel (ID: `26040826`) – Asset Performance Analytics (Target: API)
- **Student B:** Dhruv Sharma (ID: `25974991`) – Market Risk Analytics (Target: MRI)
- **Student C:** Unallocated – Trend Detection Analytics (Target: TC; Simulated Peer Service)
- **Student D:** Kang Fu (ID: `24998534`) – Trading Opportunity Analytics (Target: TOR)


### 👤 Student A Overview & Contribution Profile
- **Student Name:** Aryan Goel
- **Student ID:** 26040826
- **Assigned Role:** Student A – Asset Performance Analytics
- **Target Variable:** Asset Performance Index (API, 0.0 – 100.0) at $t+7$
- **Algorithm:** XGBoost Regressor (Optuna-tuned with 5-Fold `TimeSeriesSplit`)
- **Backend Service:** Render Cloud Native Web Service ([https://three6120-26sp-at3-group06-studenta.onrender.com](https://three6120-26sp-at3-group06-studenta.onrender.com))
- **Live Frontend App:** [https://36120-26sp-at3-group06-app-aml.streamlit.app/](https://36120-26sp-at3-group06-app-aml.streamlit.app/)

---

## 🛠 Student A Key Contributions & Engineering Log

### 1. Dedicated Analytics Dashboard (`students/student_a.py`)
Developed the full interactive frontend for Student A's Asset Performance Analytics:
- **Live Forecast Ingestion (`POST /predict`):** Dynamically retrieves 7-day API forecasts from the independent microservice, categorizing the asset outlook into High Outperformance ($\ge 70$), Moderate / Stable ($50-70$), or Risk / Underperformance ($< 50$).
- **Performance Gauge (Plotly):** Built an animated, multi-zone indicator gauge showing the model's forward-looking score relative to calibrated performance bands.
- **Concurrent Cross-Asset Forecasting:** Integrated a multi-asset comparative ranking across major cryptocurrencies (`BTC`, `ETH`, `SOL`, `XRP`, `DOGE`) using Python `ThreadPoolExecutor` to run API calls in parallel, cutting request latency by ~80%.
- **Dual-Axis Historical Trajectory:** Plotted 120-day price action against contemporaneous mathematical API scores with dual-axis hover synchronization.
- **Owned Features Telemetry (`POST /features`):** Built real-time monitoring cards and formulas for Student A's four owned features: `DailyReturn`, `Return5`, `Return20`, and `Momentum`.
- **Feature Provenance Matrix:** Inspects the technical source route of every input feature in production (`owned_student_a`, `peer_student_b_api`, or `fallback_local_calculation`).
- **Feature Importance Chart:** Displays normalized XGBoost gain contributions (`Return20`, `TrendStrength`, `Volatility20`, `RelativeVolume`) fetched dynamically via `GET /model-metadata`.
- **What-If Scenario Simulator:** Built an interactive sensitivity simulator supporting crypto macro presets (Bull Expansion, Bear Liquidation, Sideways Range, Volume Breakout) and custom sliders. Clearly labeled as a **deterministic formula target calculation** exploring theoretical market regimes without unnecessary inference calls.
- **Data Export:** Provided authenticated CSV downloading for historical price series and computed performance indices.

### 2. Platform Architecture & Cold-Start Optimization (`app/main.py`)
Addressed frontend responsiveness and resolved slow loading caused by Render free-tier container sleep:
- **On-Demand Lazy View Navigation:** Replaced Streamlit's greedy `st.tabs` (which executed every student's backend queries simultaneously on every page load) with an active horizontal view selector (`st.radio(horizontal=True)`). Opening the app or viewing the Overview now renders **instantaneously in <0.5s** without waiting on sleeping backend containers.
- **Fast-Fail Cold-Start Handling:** Reduced health-check timeouts to 3.5s so sleeping containers fail fast rather than hanging the browser. Displays a clear "Service Waking Up" notification with a `🔄 Check Status` button.
- **Resilient Market Caching:** Extended `fetch_live_market_data` caching to 30 minutes (`ttl=1800`) with safe fallback buffers for 8 supported tokens.

### 3. Specification Compliance & Clean Dependencies
- **Removal of Invented Numbers on Failure:** Fully removed mock fallback dictionaries (`mock_map`) and random-walk simulation price feeds. On network outage, the UI gracefully renders standardized informational notices (`ℹ️ Unavailable`).
- **Frontend Dependency Decoupling:** Stripped heavy modeling packages (`xgboost`, `lightgbm`, `optuna`) from `requirements.txt`, reflecting that the Streamlit frontend serves purely as an HTTP client.

---

## 🖥 Student A Frontend Visual Structure


---

## 🚀 Local Installation & Execution

```bash
git clone -b student_A_26040826 https://github.com/16aryan/36120-26SP-AT3-Group06-streamlit.git
cd 36120-26SP-AT3-Group06-streamlit
pip install -r requirements.txt
streamlit run app/main.py
```
Open your browser to `http://localhost:8501`.

---

## 📁 Branch Structure (`student_A_26040826`)
```
36120-26SP-AT3-Group06-streamlit/
├── app/
│   ├── main.py              # Main application entry point & routing
│   └── requirements.txt     # Container dependency constraints
├── students/
│   ├── student_a.py         # Student A dedicated analytics page
│   ├── student_b.py         # Student B dedicated analytics page
│   └── student_d.py         # Student D dedicated analytics page
├── tests/
│   ├── conftest.py          # Pytest path and runner configuration
│   ├── test_student_a.py    # Student A frontend automated tests (8 passed)
│   └── test_student_d.py    # Student D frontend automated tests (4 passed)
├── requirements.txt         # Production Streamlit Cloud wheel dependencies
├── pyproject.toml           # Project metadata and pytest configuration
├── Dockerfile               # Container deployment configuration
├── github.txt               # Group 06 repository & deployment registry
├── CONTRIBUTIONS.md         # Comprehensive contribution log & audit matrix
├── README.md                # Platform documentation & quickstart
└── .gitignore
```

---

## Student B: Market Risk Analytics Frontend (Dhruv Sharma - 25974991)

- **Page:** `students/student_b.py` (`render_student_b_page`); the home page's Visualisation 2 shows Student B's MA5, MA20 and TrendStrength
- **Backend:** Student B FastAPI service on Render (`https://at3-group06-studentb-mri-api.onrender.com`),
  overridable with the `STUDENT_B_API_URL` environment variable
- **Model:** LightGBM Regressor forecasting the Market Risk Index (0-100) 7 days ahead

What the page shows, and where each piece comes from:

| Element | Source |
|---|---|
| Forecast MRI (t+7), risk band, 80% interval, MRI today | `POST /predict` |
| Risk gauge | `POST /predict` |
| Realised MRI by component (volatility, drawdown, downside return, gap) with the forecast point | Kraken candles already loaded by the home page (descriptive formula, no model inference) |
| "Why this forecast": per-feature TreeSHAP contributions around the CarryMRI anchor | `POST /predict` → `explanation` |
| Global feature importance (normalised split gain) | `GET /model-metadata` |
| Model inputs with their source (Student A API, Student C API, missing) and peer status | `POST /predict` |
| Student B owned features: MA5, MA20, TrendStrength | `POST /features` |
| Forecast vs today across all 8 tokens (on demand) | `POST /predict` per token |
| Held-out test metrics against persistence and carry-forward baselines | `GET /model-metadata` |

**Failure handling.** If the API is asleep, the page waits up to 60 seconds and says so. If it is down, the
page shows a clear error and hides the forecast instead of showing invented numbers; the realised-risk chart
still renders from live Kraken data. If Student A or Student C is unavailable, the API still answers, and
the page lists which inputs were missing.

Run locally against a local API:

```bash
pip install -r requirements.txt
STUDENT_B_API_URL=http://localhost:8000 streamlit run app/main.py
```

---

## 🟩 Student D Integration (Kang Fu - 24998534)

The **Trading Opportunity Rating (TOR)** tab connects directly to Student D's independent FastAPI microservice on Render (`https://three6120-26sp-at3-group06-studentd.onrender.com`).
- The Streamlit frontend performs display-only consumption over HTTP without loading a local model or calculating TOR predictions.
- Base URL configurable via `STUDENT_D_API_URL`.
- If the service is offline or waking up, the page renders a descriptive volume participation chart (`SMA20(Volume)`, `RelativeVolume`) and clearly states that no forecast is available without inventing mock numbers.
