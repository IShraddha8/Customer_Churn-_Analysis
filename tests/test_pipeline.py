"""Sanity tests. Run:  python -m pytest -q     (or simply: python tests/test_pipeline.py)"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from config import RAW_CSV  # noqa: E402
from data_prep import clean  # noqa: E402
from scoring import load_model, risk_tier, score_customers  # noqa: E402


def test_cleaning_has_no_unexplained_nulls():
    out = clean(pd.read_csv(RAW_CSV))
    nulls = out.isna().sum()
    assert set(nulls[nulls > 0].index) <= {"Monthly_Charge", "Churned"}  # invalid charges + unlabelled 'Joined'
    assert out.Customer_ID.is_unique and (out.Monthly_Charge.dropna() >= 0).all()


def test_headline_numbers():
    M = json.loads((ROOT / "reports" / "metrics.json").read_text())
    assert M["churned"] + M["retained"] == M["historical_customers"] == 6007
    assert abs(M["churn_rate_pct"] - M["churned"] / M["historical_customers"] * 100) < 0.01


def test_risk_tiers():
    assert list(risk_tier([0.9, 0.6, 0.3, 0.1])) == ["Critical", "High", "Medium", "Low"]


def test_scoring_roundtrip():
    raw = pd.read_csv(RAW_CSV).head(50)
    s = score_customers(raw, load_model())
    assert len(s) == 50 and s.Churn_Probability.between(0, 1).all()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
