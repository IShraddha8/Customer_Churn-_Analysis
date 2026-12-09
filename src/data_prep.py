"""Load the raw telecom CSV, clean it and write data/processed/churn_clean.csv.

Run:  python src/data_prep.py
"""
import numpy as np
import pandas as pd

from config import CLEAN_CSV, RAW_CSV

ADDON_COLS = [
    "Online_Security", "Online_Backup", "Device_Protection_Plan", "Premium_Support",
    "Streaming_TV", "Streaming_Movies", "Streaming_Music", "Unlimited_Data",
]
AGE_BINS, AGE_LABELS = [0, 29, 39, 49, 59, 200], ["<30", "30-39", "40-49", "50-59", "60+"]
TENURE_BINS = [0, 6, 12, 18, 24, 36]
TENURE_LABELS = ["0-6 mo", "7-12 mo", "13-18 mo", "19-24 mo", "25-36 mo"]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Integrity checks -----------------------------------------------------------
    assert not df[["Customer_ID"]].duplicated().any(), "duplicate Customer_ID"
    df = df.drop_duplicates()

    # 2. Structural missing values: blank means "service not applicable", not "unknown".
    no_internet = df["Internet_Service"].eq("No")
    for col in ["Internet_Type", *ADDON_COLS]:
        df.loc[no_internet & df[col].isna(), col] = "No Internet Service"
    df["Multiple_Lines"] = df["Multiple_Lines"].fillna("No Phone Service")
    df["Value_Deal"] = df["Value_Deal"].fillna("No Deal")

    # 3. Outcome fields: reasons only exist for churners.
    df["Churn_Category"] = df["Churn_Category"].fillna("Not Churned")
    df["Churn_Reason"] = df["Churn_Reason"].fillna("Not Churned")

    # 4. Invalid values: a negative monthly charge is not a valid plan price.
    df["Negative_Monthly_Charge"] = (df["Monthly_Charge"] < 0).astype(int)
    df.loc[df["Monthly_Charge"] < 0, "Monthly_Charge"] = np.nan  # imputed later in the model pipeline

    # 5. Target + population split (labelled history vs. newly joined, unlabelled).
    df["Churned"] = df["Customer_Status"].map({"Churned": 1, "Stayed": 0})  # NaN for 'Joined'
    df["Population"] = np.where(df["Customer_Status"].eq("Joined"), "New Joiner", "Historical")

    # 6. Analysis buckets (used for EDA only, the model keeps the raw numeric columns).
    df["Age_Group"] = pd.cut(df["Age"], AGE_BINS, labels=AGE_LABELS)
    df["Tenure_Group"] = pd.cut(df["Tenure_in_Months"], TENURE_BINS, labels=TENURE_LABELS)

    # 7. Type hygiene
    cat_cols = df.select_dtypes(include=["object", "string"]).columns.difference(["Customer_ID"])
    df[cat_cols] = df[cat_cols].astype("category")
    return df


def main() -> pd.DataFrame:
    raw = pd.read_csv(RAW_CSV)
    out = clean(raw)
    CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(CLEAN_CSV, index=False)
    hist = out[out.Population == "Historical"]
    print(f"raw rows={len(raw):,} | clean rows={len(out):,} | historical={len(hist):,} | "
          f"new joiners={(out.Population == 'New Joiner').sum():,}")
    print(f"negative monthly charges blanked: {int(out.Negative_Monthly_Charge.sum())}")
    print(f"remaining nulls: {out.isna().sum()[out.isna().sum() > 0].to_dict()}")
    print(f"historical churn rate: {hist.Churned.mean():.2%}")
    return out


if __name__ == "__main__":
    main()
