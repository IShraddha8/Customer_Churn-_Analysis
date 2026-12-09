"""Reusable scoring helpers shared by model.py and the Streamlit app."""
import joblib
import numpy as np
import pandas as pd

from config import CRITICAL_THRESHOLD, MODELS_DIR, RISK_THRESHOLD
from data_prep import clean


def risk_tier(p):
    p = np.asarray(p)
    return np.where(p >= CRITICAL_THRESHOLD, "Critical", np.where(p >= RISK_THRESHOLD, "High", np.where(p >= 0.25, "Medium", "Low")))


def load_model(path=None):
    return joblib.load(path or MODELS_DIR / "churn_model.joblib")


def score_customers(raw: pd.DataFrame, bundle: dict) -> pd.DataFrame:
    """Clean a raw customer table (same schema as Customer_Data.csv) and return it with churn risk scores."""
    df = clean(raw)
    X = df[bundle["feature_columns"]]
    out = df.copy()
    out["Churn_Probability"] = bundle["pipeline"].predict_proba(X)[:, 1].round(4)
    out["Risk_Tier"] = risk_tier(out["Churn_Probability"])
    return out.sort_values("Churn_Probability", ascending=False)
