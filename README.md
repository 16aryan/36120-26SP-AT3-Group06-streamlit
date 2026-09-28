# UTS 36120 Advanced Machine Learning Applications (Spring 2026)
# Assessment Task 3: Cryptocurrency Financial Intelligence Platform
## Group 06 Streamlit Web Application

---

## 👥 Group Profile & Student Allocation

| Role | Student Name | Student ID | Domain / Target Variable | Algorithm | Cloud Backend Platform |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Student A** | **Aryan Goel** | **26040826** | **Asset Performance Index (API)** | **XGBoost Regressor** | **Render Web Service** |
| Student B | [Student B Name] | [ID] | Market Risk Index (MRI) | LightGBM Regressor | Render Web Service |
| Student C | [Student C Name] | [ID] | Trend Category (TC) | XGBoost Classifier | Render Web Service |
| Student D | [Student D Name] | [ID] | Trading Opportunity Rating (TOR) | LightGBM Classifier | Render Web Service |

---

## 🏗 Distributed Architecture Overview

This Streamlit application acts as the unified frontend interface for investor intelligence:
- **Frontend Layer:** Streamlit Web Application deployed on **Streamlit Community Cloud**.
- **Backend Microservices:** Four independent **FastAPI services** deployed on **Render**.
- **Communication Protocol:** JSON-over-HTTP REST calls (`POST /predict`, `GET /model-metadata`, `POST /features`).
- **Resilience Mandate:** The frontend employs robust timeout and fallback handling so the platform continues operating even if one or more backend microservices are sleeping or unavailable.

---

## 🚀 Local Installation & Execution

### 1. Clone Repository & Set Up Environment
```bash
git clone https://github.com/16aryan/36120-26SP-AT3-Group06-streamlit.git
cd 36120-26SP-AT3-Group06-streamlit
pip install -r requirements.txt
```

### 2. Launch Local Streamlit Application
```bash
streamlit run app/main.py
```
Open your browser to `http://localhost:8501`.

---

## ☁ Deployment to Streamlit Community Cloud

1. Log in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Click **New app**.
3. Select GitHub Repository: `16aryan/36120-26SP-AT3-Group06-streamlit`.
4. Branch: `main`.
5. Main file path: `app/main.py`.
6. Click **Deploy!**.

---

## 📁 Repository Structure
```
36120-26SP-AT3-Group06-streamlit/
├── app/
│   └── main.py              # Homepage (token selection & 4 student visualisations)
├── students/
│   ├── student_a.py         # Student A (Asset Performance Analytics)
│   ├── student_b.py         # Student B (Market Risk Analytics)
│   ├── student_c.py         # Student C (Trend Detection Analytics)
│   └── student_d.py         # Student D (Trading Opportunity Analytics)
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── github.txt
├── README.md
└── .gitignore
```
