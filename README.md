# UTS 36120 Advanced Machine Learning Applications (Spring 2026)
# Assessment Task 3: Cryptocurrency Financial Intelligence Platform
## Student A: Asset Performance Analytics Frontend (Aryan Goel - 26040826)

---

## 👥 Group 06 Team Profile & Task Allocation
- **Group:** Group 06 (UTS 36120 Spring 2026)
- **Runtime Environment:** Python 3.12.13 (`streamlit==1.59.0`, `pandas==2.2.2`)
- **Student A:** Aryan Goel (ID: `26040826`) – Asset Performance Analytics (Target: API)
- **Student B:** [Team Member B] (ID: [Student ID B]) – Market Risk Analytics (Target: MRI)
- **Student C:** [Team Member C] (ID: [Student ID C]) – Trend Detection Analytics (Target: TC)
- **Student D:** [Team Member D] (ID: [Student ID D]) – Trading Opportunity Analytics (Target: TOR)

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
