"""Build a throw-away SQLite DB from the raw CSV, run sql/*.sql and cross-check against reports/metrics.json.

Run:  python src/run_sql.py        (uses only the Python standard library + pandas)
"""
import json
import re
import sqlite3

import pandas as pd

from config import RAW_CSV, REPORTS_DIR, ROOT


def run_blocks(con, text):
    out = {}
    for name, body in re.findall(r"-- @(\w+)[^\n]*\n(.*?)(?=\n-- @|\Z)", text, flags=re.S):
        out[name] = pd.read_sql_query(body.strip().rstrip(";"), con)
    return out


def main():
    con = sqlite3.connect(":memory:")
    pd.read_csv(RAW_CSV).to_sql("customer_raw", con, index=False)
    con.executescript((ROOT / "sql" / "01_clean_view.sql").read_text())
    res = run_blocks(con, (ROOT / "sql" / "02_churn_analysis.sql").read_text())
    for k, v in res.items():
        print(f"\n== {k} ==\n{v.to_string(index=False)}")

    M = json.loads((REPORTS_DIR / "metrics.json").read_text())
    ov = res["overall"].iloc[0]
    assert (ov.customers, ov.churned) == (M["historical_customers"], M["churned"]), "overall mismatch"
    assert round(ov.churn_rate_pct, 2) == M["churn_rate_pct"]
    for key, col, name in [("churn_by_contract", "Contract", "by_contract"), ("churn_by_payment_method", "Payment_Method", "by_payment_method"),
                           ("churn_by_tenure_group", "Tenure_Group", "by_tenure_group"), ("churn_by_internet_type", "Internet_Type", "by_internet_type")]:
        for _, r in res[name].iterrows():
            assert abs(r.churn_rate_pct - M[key][r[col]]["rate_pct"]) < 0.051, f"{name}:{r[col]}"
    print("\nOK: SQL results match the pandas metrics.")


if __name__ == "__main__":
    main()
