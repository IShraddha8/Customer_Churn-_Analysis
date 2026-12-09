"""Churn risk explorer (Streamlit).

Run from the repo root:   streamlit run app/streamlit_app.py
Upload a customer CSV with the same columns as data/raw/Customer_Data.csv, or use the bundled sample.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from config import RAW_CSV, RISK_THRESHOLD  # noqa: E402
from scoring import load_model, score_customers  # noqa: E402

st.set_page_config(page_title="Churn Risk Explorer", page_icon="📉", layout="wide")
st.title("📉 Customer Churn Risk Explorer")
st.caption("Scores customers with the model trained in src/model.py. Probabilities come from a class-balanced model: "
           "use them to rank customers, not as exact likelihoods.")


@st.cache_resource
def _model():
    return load_model()


try:
    bundle = _model()
except FileNotFoundError:
    st.error("Model not found. Run `python src/data_prep.py && python src/model.py` first.")
    st.stop()

up = st.sidebar.file_uploader("Customer CSV", type="csv")
raw = pd.read_csv(up) if up else pd.read_csv(RAW_CSV)
only_unlabelled = st.sidebar.checkbox("Only customers with status 'Joined'", value=not up)
if only_unlabelled and "Customer_Status" in raw:
    raw = raw[raw["Customer_Status"] == "Joined"]

scored = score_customers(raw, bundle)
thr = st.sidebar.slider("Risk threshold", 0.1, 0.9, float(RISK_THRESHOLD), 0.05)
tiers = st.sidebar.multiselect("Risk tier", ["Critical", "High", "Medium", "Low"], default=["Critical", "High"])
view = scored[(scored.Churn_Probability >= thr) & scored.Risk_Tier.isin(tiers)]

c1, c2, c3 = st.columns(3)
c1.metric("Customers scored", f"{len(scored):,}")
c2.metric("Flagged", f"{len(view):,}", f"{len(view) / max(len(scored), 1):.0%} of scored", delta_color="off")
c3.metric("Monthly charges flagged", f"{view['Monthly_Charge'].sum():,.0f}")

st.subheader("At-risk customers")
cols = ["Customer_ID", "State", "Age", "Contract", "Internet_Type", "Payment_Method", "Monthly_Charge", "Churn_Probability", "Risk_Tier"]
st.dataframe(view[cols], use_container_width=True, hide_index=True)
st.download_button("Download list (CSV)", view[cols].to_csv(index=False), "at_risk_customers.csv", "text/csv")
col_a, col_b = st.columns(2)
col_a.bar_chart(view["Risk_Tier"].value_counts())
col_b.bar_chart(view["Contract"].value_counts())
