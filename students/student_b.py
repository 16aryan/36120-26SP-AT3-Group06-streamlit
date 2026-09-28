"""Student B: Market Risk Analytics (MRI).

Target: Market Risk Index (MRI)
Model: LightGBM Regressor
Horizon: +7 Days
"""

import streamlit as st


def render_student_b_page(token: str):
    st.header(f"🔴 Market Risk Analytics ({token})")
    st.markdown("**Assigned Student:** Student B | **Algorithm:** LightGBM Regressor | **Target:** Market Risk Index (MRI)")

    st.info("Market Risk Analytics module. Connects to Student B's FastAPI service on Render.")

    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Predicted Market Risk Index (t+7)", value="Pending API", delta=None)
    with col2:
        st.metric(label="Risk Category", value="Normal / Moderate", delta=None)

    st.subheader("Feature Importance")
    st.write("Exposes: `MA5`, `MA20`, `TrendStrength`.")
