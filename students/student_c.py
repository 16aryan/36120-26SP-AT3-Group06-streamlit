"""Student C: Trend Detection Analytics (TC).

Target: Trend Category (TC)
Model: XGBoost Classifier
Horizon: +7 Days
"""

import streamlit as st


def render_student_c_page(token: str):
    st.header(f"🟣 Trend Detection Analytics ({token})")
    st.markdown("**Assigned Student:** Student C | **Algorithm:** XGBoost Classifier | **Target:** Trend Category (TC)")

    st.info("Trend Detection module. Connects to Student C's FastAPI service on Render.")

    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Predicted Trend (t+7)", value="Pending API", delta=None)
    with col2:
        st.metric(label="Prediction Confidence", value="-- %", delta=None)

    st.subheader("Feature Importance")
    st.write("Exposes: `Volatility20`, `MaxPrice20`, `MaxDrawdown`, `GapRisk`.")
