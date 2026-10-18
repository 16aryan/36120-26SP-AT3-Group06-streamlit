# UTS 36120 Advanced Machine Learning Applications (Spring 2026)
# Assessment Task 3: Cryptocurrency Financial Intelligence Platform
## Student A: Asset Performance Analytics Frontend (Aryan Goel - 26040826)

---

## 👥 Group 06 Team Profile & Task Allocation
- **Group:** Group 06 (UTS 36120 Spring 2026)
- **Runtime Environment:** Python 3.12.13 (`streamlit==1.59.0`, `pandas==2.2.2`)
- **Student A:** Aryan Goel (ID: `26040826`) – Asset Performance Analytics (Target: API)
- **Student B:** Dhruv Sharma (ID: `25974991`) – Market Risk Analytics (Target: MRI)
- **Student C:** [Team Member C] (ID: [Student ID C]) – Trend Detection Analytics (Target: TC)
- **Student D:** Kang Fu (ID: `24998534`) – Trading Opportunity Analytics (Target: TOR)

### 👤 Student A Frontend Details
- **Student Name:** Aryan Goel
- **Student ID:** 26040826
- **Assigned Role:** Student A – Asset Performance Analytics
- **Assigned Target:** Asset Performance Index (API)
- **Primary Algorithm:** XGBoost Regressor
- **Forecast Horizon:** +7 Days Ahead ($t+7$)
- **Backend Microservice:** Deployed on Render (`https://three6120-26sp-at3-group06-studenta.onrender.com`)

---

## 🖥 Student A Frontend Features & Capabilities

Student A's dashboard page (`students/student_a.py`) communicates with the independent FastAPI microservice via HTTP requests:

1. **Live Prediction Ingestion (`POST /predict`):**
   - Retrieves real-time 7-day Asset Performance Index predictions.
   - Categorizes cryptocurrency outlook into High Outperformance (Score $\ge 70$), Moderate / Stable ($50 \le \text{Score} < 70$), or Underperformance Risk ($\text{Score} < 50$).
2. **Interactive Performance Gauge:**
   - Animated Plotly gauge visualization displaying the current performance index within calibrated risk bands.
3. **Cross-Service Feature Provenance Matrix:**
   - Dynamically inspects and displays where each model feature was sourced from across the microservice mesh (`owned_student_a`, `peer_student_b_api`, or `fallback_local_calculation`).
4. **Live Feature Importance Breakdown (`GET /model-metadata`):**
   - Renders a horizontal bar chart of normalized XGBoost gain importances (`Return20`, `TrendStrength`, `Volatility20`, `RelativeVolume`).
5. **Student A Owned Features Monitor (`POST /features`):**
   - Displays real-time values and mathematical formulas for `DailyReturn`, `Return5`, `Return20`, and `Momentum`.
6. **Model Governance & Evaluation Metrics:**
   - Out-of-sample metrics ($R^2 = 0.3837$, $\text{RMSE} = 13.740$, $\text{MAE} = 10.259$), optimal Optuna hyperparameters, and time-series cross-validation details.
7. **Resilient Offline Fallback:**
   - Implements robust error handling and cached prediction buffers if the backend service is spinning up or offline, ensuring zero UI downtime.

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

# Student D integration (24998534)

The Trading Opportunity Rating tab calls Student D's independent FastAPI service only; the Streamlit app does not load a model or compute TOR predictions. It defaults to the [deployed Student D API](https://three6120-26sp-at3-group06-studentd.onrender.com); set `STUDENT_D_API_URL` to override that base URL in another environment. If the API is unavailable, the page retains a descriptive volume chart and clearly states that no forecast is available. The homepage already includes Student D's `SMA20(Volume)` and `RelativeVolume` visualization.
