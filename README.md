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
- **Student C:** Malhar Bhavik Brahmbhatt (ID: `26150110`) – Trend Detection Analytics (Target: TC; independent FastAPI service)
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
- **What-If Scenario Simulator:** Built an interactive sensitivity simulator supporting crypto macro presets (Bull Expansion, Bear Liquidation, Sideways Range, Volume Breakout) and custom parameter exploration. Clearly labeled as a **deterministic formula target calculation** exploring theoretical market regimes without unnecessary inference calls.
- **Multi-Model Benchmark Matrix:** Embeds an empirical evaluation table comparing the Champion Optuna-Tuned XGBoost model (Test RMSE: `14.640`, Test MAE: `10.469`, Test R²: `0.2274`) against Persistence, CarryAPI, and Ridge baselines.
- **Outage Resilience Matrix:** Formally evaluates graceful degradation under partial peer outages (Student D, Student C, Student B, and all peers offline) guaranteeing zero application crashes.
- **Data Export:** Provides authenticated CSV downloading for historical price series and computed performance indices.

### 2. Platform Architecture & Cold-Start Optimization (`app/main.py`)
Addressed frontend responsiveness and resolved slow loading caused by Render free-tier container sleep:
- **On-Demand Lazy View Navigation:** Replaced Streamlit's greedy `st.tabs` (which executed every student's backend queries simultaneously on every page load) with an active horizontal view selector (`st.radio(horizontal=True)`). Opening the app or viewing the Overview now renders **instantaneously in <0.5s** without waiting on sleeping backend containers.
- **Fast-Fail Cold-Start Handling:** Reduced health-check timeouts to 3.5s so sleeping containers fail fast rather than hanging the browser. Displays a clear "Service Waking Up" notification with a `🔄 Check Status` button.
- **Resilient Market Caching:** Extended `fetch_live_market_data` caching to 30 minutes (`ttl=1800`) with safe fallback buffers for 8 supported tokens.
- **Homepage Multi-Student Grid:** Synchronized 2x2 visual overview displaying feature ownership across Student A (`Return20`), Student B (`TrendStrength`), Student C (`Volatility20`), and Student D (`RelativeVolume`).

### 3. Automated Frontend Test Suite (`tests/test_student_a.py`)
Authored 8 specialized unit and integration tests executing under pytest (100% pass rate in 1.36s):
1. `test_student_a_view_renders_cleanly`: Validates headless Streamlit `AppTest` rendering with zero exceptions and verifies all section headers.
2. `test_student_a_predict_request_contract`: Validates exact payload matching (`{"token": "BTC", "forecast_horizon": 7}`) to `POST /predict`.
3. `test_student_a_features_request_contract`: Enforces schema integrity for `POST /features`.
4. `test_student_a_model_metadata_contract`: Verifies metadata, evaluation metrics, and feature importance retrieval from `GET /model-metadata`.
5. `test_student_a_api_health_check`: Validates latency measurement and graceful timeout degradation.
6. `test_student_a_historical_api_series_computation`: Ensures rolling calculations are bounded strictly within `[0.0, 100.0]`.
7. `test_student_a_what_if_simulator_deterministic_formula`: Numerically validates target formula clipping across extreme Bull (99.70) and Bear (22.80) market states.
8. `test_student_a_multi_asset_predictions_parallel`: Verifies non-blocking parallel HTTP dispatch via `ThreadPoolExecutor`.

### 4. Specification Compliance & Clean Dependencies
- **Removal of Invented Numbers on Failure:** Fully removed mock fallback dictionaries (`mock_map`) and random-walk simulation price feeds. On network outage, the UI gracefully renders standardized informational notices (`ℹ️ Unavailable`).
- **Frontend Dependency Decoupling:** Stripped heavy modeling packages (`xgboost`, `lightgbm`, `optuna`) from `requirements.txt`, reflecting that the Streamlit frontend serves purely as an HTTP client.

---

## 🖥 Student A Frontend Visual Layout & Wireframe

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ 🪙 Group 06 Cryptocurrency Financial Intelligence Platform                             │
│ 🧭 Assessment Navigation: [🏠 Overview] [🟢 Student A (API)] [🔴 Student B] [🟩 Student D]│
├────────────────────────────────────────────────────────────────────────────────────────┤
│ 🟢 Student A: Asset Performance Analytics (BTC)                                        │
│ Analyst: Aryan Goel (26040826) | Model: XGBoost Regressor | Horizon: +7 Days ($t+7$)   │
│ In-Page Quick Switch: [🪙 BTC] [ETH] [SOL] [XRP] [DOGE] [XMR] [XLM] [TRX]               │
│ 🟢 Live FastAPI Service connected on Render — Latency: 45.2 ms       [🔄 Check Status] │
├──────────────────────────┬──────────────────────────┬──────────────────────────────────┤
│ 7-Day Forecast (API)     │ Forecast Horizon         │ Inference Date & Engine          │
│ 50.9 / 100               │ +7 Days Ahead            │ 2026-10-25                       │
│ 🟡 Moderate / Stable     │ Strict Leakage Guard     │ XGBoost Regressor (150 Trees)    │
├──────────────────────────┴──────────────────────────┴──────────────────────────────────┤
│ 🎯 Performance Gauge                     │ 📊 Cross-Asset 7-Day Performance Ranking    │
│    Plotly Multi-Zone Gauge [0 - 100]     │    Horizontal Bar Chart (BTC, ETH, SOL...)  │
├──────────────────────────────────────────┴─────────────────────────────────────────────┤
│ 📈 Historical Price Dynamics & Asset Performance Index Trajectory (Last 120 Days)      │
│    Dual-Axis Plotly: Left Axis = Close Price ($), Right Axis = Calculated API Score    │
├──────────────────────────────────────────┬─────────────────────────────────────────────┤
│ 📊 Feature Importance (XGBoost Gain)     │ 🧮 Student A Owned Features (Live Telemetry)│
│    Return20: 38.4%, TrendStrength: 41.1% │    DailyReturn, Return5, Return20, Momentum │
├──────────────────────────────────────────┼─────────────────────────────────────────────┤
│ 🌐 Feature Provenance Across Services    │ 🔍 Model Governance & Performance           │
│    Route: Owned vs Peer HTTP vs Fallback │    Test RMSE: 14.640, MAE: 10.469, R²: 0.227│
├──────────────────────────────────────────┴─────────────────────────────────────────────┤
│ 🧪 Interactive What-If Scenario Simulator (Formula Target Calculation)                 │
│    Presets: [🚀 Bull Expansion] [📉 Bear Liquidation] [🦀 Sideways] [⚡ Volume Breakout] │
│    Simulated Score: 100 * (0.40*RS + 0.30*TS + 0.20*RV + 0.10*PS)                      │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ 📋 Empirical Model Evaluation & Multi-Model Benchmarks                                 │
│    Comparison: Naive Baseline, CarryAPI, Ridge Regression, Default vs Tuned XGBoost    │
│ 🛡️ Peer Microservice Outage Resilience & Graceful Degradation Table                    │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ 📥 Download Historical & Computed API Dataset (CSV)                                    │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Local Installation & Execution

```bash
# 1. Clone repository branch
git clone -b student_A_26040826 https://github.com/16aryan/36120-26SP-AT3-Group06-streamlit.git
cd 36120-26SP-AT3-Group06-streamlit

# 2. Install lightweight frontend requirements
pip install -r requirements.txt

# 3. Run automated test suite (12/12 passing)
pytest -v

# 4. Launch Streamlit application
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

## Student C: Trend Detection Analytics (Malhar Bhavik Brahmbhatt - 26150110)

`students/student_c.py` supplies `render_student_c_page(token)` to the existing
navigation. All forecasts come over HTTP from
`https://group06-studentc-api-test.onrender.com`; Streamlit does not load a model.
The page distinguishes the observed trend from the seven-calendar-day forecast,
shows input values and source dates, and loads feature importance from actual
API metadata. Confidence is uncalibrated. The frozen XGBoost model underperformed
the persistence baseline on held-out macro F1 (approximately 0.387 versus 0.455).

The only Student C integration in `app/main.py` is its optional helper import,
the Visualisation 3 helper call, and the selected market-token provenance.
The homepage chart uses real, closed Kraken candles and a trailing 20-day sample
standard deviation (`ddof=1`). Missing days are not filled. A market-data outage
hides Student C's chart with an explanation; it never plots the shared simulated
buffer. A/B/D pages, their tests and the lead's navigation remain intact.

Optional environment settings are listed in `.env.example`:

- `STUDENT_C_API_URL`: the verified URL above by default.
- `STUDENT_C_REQUEST_TIMEOUT_SECONDS`: 150 by default, valid range 5–180 seconds.
  This accommodates the API's 75-second peer timeout, but is not a guaranteed
  total cold-start deadline. Export these variables explicitly; `.env` is not
  automatically loaded.

Healthy responses are cached for up to 60 seconds and metadata for one hour.
Missing, degraded and stale predictions are not cached. The page checks freshness
on display, warns prominently about missing Return20 or all missing predictors,
and offers a refresh button. A C outage leaves the other student views available.

Use the root pinned `requirements.txt` and `streamlit_app.py` entrypoint:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m streamlit run streamlit_app.py
```

The complete suite includes the current main branch's A/D tests, Student C's
HTTP/degradation/freshness tests, all four navigation routes, a healthy B view,
token switching and four homepage charts. For a separate real-service check:

```powershell
python scripts/verify_student_c_live.py
```

This requests a real BTC forecast, metadata and Kraken candles, then renders those
exact responses in Streamlit AppTest without duplicate API calls. It writes local
evidence to the ignored `reports/student-c-main-live.json`. This check can report
external-service failures; the automated regression tests use controlled fixtures.
The restored C page needs no additional production dependency. The lead's existing
`pyproject.toml` and `app/requirements.txt` differ from the root pins and have been
left unchanged; use the root requirements for this integration.
