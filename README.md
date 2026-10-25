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
│   └── main.py              # Main application entry point
├── students/
│   └── student_a.py         # Student A dedicated analytics page
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── github.txt
├── README.md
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


## Student C: Trend Detection Analytics — Stage 4

Malhar Bhavik Brahmbhatt · 26150110 · Group 06.
`students/student_c.py` implements `render_student_c_page(token)` using the
current shared radio navigation and named dispatch. No model is loaded or run
inside Streamlit. Predictions and global feature importance are obtained through
HTTP from the independent FastAPI service.

Default service: https://group06-studentc-api-test.onrender.com
Repository: https://github.com/Malhar-B/36120-26SP-AT3-Group06-StudentC-api
Set `STUDENT_C_API_URL` in the frontend process environment to override it.
`STUDENT_C_REQUEST_TIMEOUT_SECONDS` defaults to 150 (valid range 5–180); connect
timeout is 5 seconds, metadata read timeout is at most 20 seconds. The longer
prediction allowance accommodates the Student C container and peer cold starts;
it is a network-phase timeout, not a total response-time guarantee. This is a
frontend setting; it does not change Student C's peer-service timeout. Environment
example files are documentation and are not automatically loaded.

The page separates the observed trend at the latest closed UTC candle from the
predicted category seven calendar days later. It shows uncalibrated confidence,
forecast date, actual feature values/units, ownership, peer source dates, coverage,
provenance and all API reliability warnings. XGBoost's historical underperformance
against the persistence baseline is explicitly disclosed; no validation results
or missing inputs are invented. Gain importance is read from `/model-metadata`,
not hardcoded. Missing Return20 and featureless predictions receive prominent
severe warnings, even when a response incorrectly claims healthy coverage.

Healthy responses are cached for 60 seconds, keyed by service URL, token, UTC day
and refresh counter. Failed, degraded and stale responses are not cached. Each
render checks that the observation is yesterday's closed UTC candle, forecast
is exactly seven days later, generation time is timezone-aware and at most five
minutes old (with at most 60 seconds of clock lead). Stale forecasts are hidden;
Refresh Student C forecast bypasses the cache and refreshes metadata. Metadata is
cached for an hour by service URL. API errors affect only Student C; other pages
stay navigable and no local predictor substitutes missing peer inputs.

Student C's homepage visualisation replaces the previous placeholder volatility
chart. It shows descriptive Volatility20 from closed Kraken candles: twenty
fractional daily returns, sample standard deviation (`ddof=1`), displayed in
percent. Missing calendar days are inserted without filling. The arbitrary 5%
threshold was removed. The chart makes no API calls on the overview and is not a
trend prediction. Historical close/MA5/MA20 context is also shown on the C page.
Both charts reject the shared app's simulated fallback (which lacks Kraken's
`vwap` field), label the history date, and never populate missing model inputs.
The shared market acquisition/fallback behavior for A/B/D is unchanged.

### Run and verify Student C

From this repository root, using the pinned frontend requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/stage4-tests.xml
$env:STUDENT_C_API_URL = 'https://group06-studentc-api-test.onrender.com'
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Optional real-service verification (network requests, no deployment):
`python scripts/verify_student_c_live.py`. This records the actual prediction,
metadata, quality and AppTest rendering in `reports/stage4-live.json`.

Use the root `requirements.txt` for deployment. Community Cloud's main file path
is `streamlit_app.py`, which dispatches the shared `app/main.py` navigation.
`pyproject.toml` now matches the nine root pins; unused training-only packages
were removed. The legacy `app/requirements.txt` includes the root requirements,
so it cannot select a different dependency set. Existing A/B/D dependencies are
retained. This is an application deployed with `pip install -r requirements.txt`;
building/installing the repository as a Python distribution is not required.

Set `STUDENT_C_API_URL` and `STUDENT_C_REQUEST_TIMEOUT_SECONDS` in the deployment
environment (or retain the verified default URL and 150-second read timeout).
No API credentials are required for Student C. `.env.example` is safe to track;
local environment files, Streamlit secrets, private keys and generated JSON/XML
verification reports are ignored. Curated Markdown reports remain reviewable.
Local verification uses Python 3.12.14; exact Python 3.12.13 reproduction and
Cloud's selected interpreter must be checked on the deployment platform.
No commit, push or deployment is performed by this reconciliation.
