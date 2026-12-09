"""Exploratory analysis: computes every headline metric and saves all EDA charts.

Run:  python src/eda.py      (needs data/processed/churn_clean.csv -> run data_prep.py first)
Outputs: visualizations/*.png, assets/dashboard_overview.png, reports/metrics.json
"""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from config import ASSETS_DIR, CLEAN_CSV, REPORTS_DIR, VIS_DIR
from data_prep import ADDON_COLS, AGE_LABELS, TENURE_LABELS
from viz_style import BLUE, CHURN_COLORS, GREY, NAVY, RED, TEAL, apply_style, rate_bar


def churn_table(df, col):
    """Customers, churners and churn rate (%) per level of `col`."""
    g = df.groupby(col, observed=True)["Churned"].agg(customers="count", churned="sum")
    g["churn_rate"] = g.churned / g.customers * 100
    return g


def save(fig, name):
    VIS_DIR.mkdir(exist_ok=True)
    fig.savefig(VIS_DIR / name)
    plt.close(fig)


def main():
    apply_style()
    df = pd.read_csv(CLEAN_CSV)
    df["Age_Group"] = pd.Categorical(df["Age_Group"], AGE_LABELS, ordered=True)
    df["Tenure_Group"] = pd.Categorical(df["Tenure_Group"], TENURE_LABELS, ordered=True)
    h = df[df.Population == "Historical"].copy()
    h["Status"] = h.Churned.map({1: "Churned", 0: "Stayed"})
    overall = h.Churned.mean() * 100
    M = {"total_records": len(df), "historical_customers": len(h), "joined_customers": int((df.Population != "Historical").sum()),
         "churned": int(h.Churned.sum()), "retained": int((1 - h.Churned).sum()), "churn_rate_pct": round(overall, 2),
         "revenue_churned_total": round(h.loc[h.Churned == 1, "Total_Revenue"].sum(), 2),
         "revenue_total": round(h.Total_Revenue.sum(), 2),
         "avg_monthly_charge_churned": round(h.loc[h.Churned == 1, "Monthly_Charge"].mean(), 2),
         "avg_monthly_charge_retained": round(h.loc[h.Churned == 0, "Monthly_Charge"].mean(), 2),
         "avg_tenure_churned": round(h.loc[h.Churned == 1, "Tenure_in_Months"].mean(), 1),
         "avg_tenure_retained": round(h.loc[h.Churned == 0, "Tenure_in_Months"].mean(), 1)}
    M["revenue_share_lost_pct"] = round(M["revenue_churned_total"] / M["revenue_total"] * 100, 1)

    tables = {c: churn_table(h, c) for c in ["Contract", "Payment_Method", "Tenure_Group", "Age_Group", "Internet_Type",
                                              "Gender", "Married", "Value_Deal", "State", "Paperless_Billing"]}
    for name in ["Contract", "Payment_Method", "Tenure_Group", "Age_Group", "Internet_Type", "Gender", "Married", "Paperless_Billing"]:
        M[f"churn_by_{name.lower()}"] = {str(k): {"customers": int(r.customers), "churned": int(r.churned), "rate_pct": round(r.churn_rate, 1)}
                                         for k, r in tables[name].iterrows()}
    states = tables["State"].query("customers >= 100").sort_values("churn_rate", ascending=False)
    M["top_states_by_churn_rate(min100)"] = {k: round(v, 1) for k, v in states.churn_rate.head(10).items()}

    # add-on services: churn rate with vs without
    addon = {}
    for c in ADDON_COLS + ["Multiple_Lines", "Phone_Service"]:
        sub = h[~h[c].isin(["No Internet Service", "No Phone Service"])]
        t = churn_table(sub, c)
        addon[c] = {"Yes": round(t.loc["Yes", "churn_rate"], 1), "No": round(t.loc["No", "churn_rate"], 1)}
    M["addon_churn_rate_yes_vs_no"] = addon

    ch = h[h.Churned == 1]
    M["churn_category_counts"] = ch.Churn_Category.value_counts().to_dict()
    M["top_churn_reasons"] = ch.Churn_Reason.value_counts().head(8).to_dict()

    # 1. Distribution ---------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.pie([M["retained"], M["churned"]], labels=["Retained", "Churned"], colors=[BLUE, RED], startangle=90,
           autopct="%1.1f%%", pctdistance=0.78, wedgeprops=dict(width=0.38, edgecolor="white"), textprops=dict(fontsize=11))
    ax.text(0, 0, f"{M['historical_customers']:,}\ncustomers", ha="center", va="center", fontsize=13, weight="bold", color=NAVY)
    ax.set_title("Customer churn distribution")
    save(fig, "01_churn_distribution.png")

    # 2-4 + age: rate bars -----------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6.5, 4))
    rate_bar(ax, tables["Contract"], "Contract", "Churn rate by contract type", ["Month-to-Month", "One Year", "Two Year"], overall=overall)
    save(fig, "02_churn_by_contract.png")
    fig, ax = plt.subplots(figsize=(7, 4))
    rate_bar(ax, tables["Tenure_Group"], "Tenure_Group", "Churn rate by customer tenure", overall=overall)
    save(fig, "03_churn_by_tenure.png")
    fig, ax = plt.subplots(figsize=(6.5, 4))
    rate_bar(ax, tables["Payment_Method"], "Payment_Method", "Churn rate by payment method", ["Mailed Check", "Bank Withdrawal", "Credit Card"], overall=overall)
    save(fig, "04_churn_by_payment_method.png")
    fig, ax = plt.subplots(figsize=(6.5, 4))
    rate_bar(ax, tables["Age_Group"], "Age_Group", "Churn rate by age group", overall=overall)
    save(fig, "05_churn_by_age_group.png")

    # 5. Monthly charge vs churn -----------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    sns.kdeplot(data=h.dropna(subset=["Monthly_Charge"]), x="Monthly_Charge", hue="Status", fill=True, common_norm=False,
                palette=CHURN_COLORS, alpha=0.35, ax=axes[0])
    axes[0].set_title("Monthly charge distribution by status")
    sns.boxplot(data=h, x="Status", y="Monthly_Charge", hue="Status", palette=CHURN_COLORS, legend=False, ax=axes[1], order=["Stayed", "Churned"])
    axes[1].set_title("Monthly charge: churned vs retained")
    save(fig, "06_monthly_charge_vs_churn.png")

    # 6. Internet type + add-ons -----------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1, 1.4], "wspace": 0.55})
    rate_bar(axes[0], tables["Internet_Type"], "Internet_Type", "Churn rate by internet type",
             ["Fiber Optic", "Cable", "DSL", "No Internet Service"], overall=overall)
    axes[0].set_xticks(range(4), ["Fiber\nOptic", "Cable", "DSL", "No Internet\nService"])
    ad = pd.DataFrame(addon).T.loc[ADDON_COLS[:4] + ["Streaming_TV", "Unlimited_Data"]]
    ad.index = ad.index.str.replace("_", " ")
    ad.plot.barh(ax=axes[1], color=[BLUE, RED], width=0.75)
    axes[1].invert_yaxis()
    axes[1].set_title("Churn rate (%) with vs without each add-on")
    axes[1].set_xlabel("Churn rate (%)")
    axes[1].legend(title="Has service", frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    save(fig, "07_internet_type_and_addons.png")

    # 7. States (min 100 customers) --------------------------------------------------------
    top = states.head(10)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    rate_bar(ax, top, "State", "Top 10 states by churn rate (states with 100+ customers)", horizontal=True, overall=overall)
    save(fig, "08_churn_by_state.png")

    # 8. Churn reasons ---------------------------------------------------------------------
    cc = ch.Churn_Category.value_counts()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(cc.index, cc.values, color=RED)
    ax.invert_yaxis()
    for i, v in enumerate(cc.values):
        ax.text(v + 8, i, f"{v} ({v / len(ch):.0%})", va="center", fontsize=9)
    ax.set_title("Why customers left (stated churn category)")
    ax.set_xlabel("Churned customers")
    save(fig, "09_churn_categories.png")

    # 9. Segmentation: contract x tenure heatmap -------------------------------------------
    seg = h.pivot_table(index="Contract", columns="Tenure_Group", values="Churned", aggfunc="mean", observed=True) * 100
    seg = seg.loc[["Month-to-Month", "One Year", "Two Year"]]
    cnt = h.pivot_table(index="Contract", columns="Tenure_Group", values="Churned", aggfunc="count", observed=True).loc[seg.index]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    sns.heatmap(seg, annot=True, fmt=".1f", cmap="RdYlBu_r", cbar_kws={"label": "Churn rate (%)"}, ax=ax, linewidths=1, vmin=0, vmax=60)
    ax.set_title("Segmentation: churn rate (%) by contract x tenure")
    ax.set_xlabel("")
    ax.set_ylabel("")
    save(fig, "10_segment_contract_tenure.png")
    M["segment_contract_x_tenure"] = {c: {t: {"churn_rate_pct": round(seg.loc[c, t], 1), "customers": int(cnt.loc[c, t])} for t in seg.columns} for c in seg.index}

    # 10. Correlation -------------------------------------------------------------------------
    num = ["Age", "Number_of_Referrals", "Tenure_in_Months", "Monthly_Charge", "Total_Charges", "Total_Refunds",
           "Total_Extra_Data_Charges", "Total_Long_Distance_Charges", "Total_Revenue", "Churned"]
    corr = h[num].corr()
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax, linewidths=0.5, cbar_kws={"shrink": 0.8})
    ax.set_title("Correlation of numeric features with churn")
    save(fig, "11_correlation_heatmap.png")
    M["correlation_with_churn"] = corr["Churned"].drop("Churned").round(3).to_dict()

    # 11. Value deals ----------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7, 4))
    rate_bar(ax, tables["Value_Deal"], "Value_Deal", "Churn rate by promotional value deal", ["Deal 1", "Deal 2", "Deal 3", "Deal 4", "Deal 5", "No Deal"], overall=overall)
    save(fig, "12_churn_by_value_deal.png")
    M["churn_by_value_deal"] = {str(k): {"customers": int(r.customers), "churned": int(r.churned), "rate_pct": round(r.churn_rate, 1)} for k, r in tables["Value_Deal"].iterrows()}
    top3 = h[(h.Contract == "Month-to-Month") & (h.Payment_Method == "Bank Withdrawal") & (h.Internet_Type == "Fiber Optic")]
    M["segment_mtm_bank_fiber"] = {"customers": len(top3), "churned": int(top3.Churned.sum()), "churn_rate_pct": round(top3.Churned.mean() * 100, 1),
                                   "share_of_all_churners_pct": round(top3.Churned.sum() / h.Churned.sum() * 100, 1), "share_of_customers_pct": round(len(top3) / len(h) * 100, 1)}
    mtm = h[h.Contract == "Month-to-Month"]
    M["month_to_month_share_of_churners_pct"] = round(mtm.Churned.sum() / h.Churned.sum() * 100, 1)

    # Summary dashboard (static, matplotlib) ------------------------------------------------
    fig = plt.figure(figsize=(16, 9.2), facecolor="white")
    gs = fig.add_gridspec(3, 4, height_ratios=[0.55, 1.5, 1.5], hspace=0.55, wspace=0.35)
    kpis = [("Customers analysed", f"{M['historical_customers']:,}", NAVY), ("Churned", f"{M['churned']:,}", RED),
            ("Retained", f"{M['retained']:,}", BLUE), ("Churn rate", f"{overall:.1f}%", RED)]
    for i, (lab, val, col) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor(col)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        ax.grid(False)
        ax.text(0.5, 0.60, val, ha="center", va="center", color="white", fontsize=26, weight="bold", transform=ax.transAxes)
        ax.text(0.5, 0.17, lab, ha="center", va="center", color="white", fontsize=12, transform=ax.transAxes)
    rate_bar(fig.add_subplot(gs[1, 0:2]), tables["Contract"], "Contract", "Churn rate by contract", ["Month-to-Month", "One Year", "Two Year"], overall=overall)
    rate_bar(fig.add_subplot(gs[1, 2:4]), tables["Tenure_Group"], "Tenure_Group", "Churn rate by tenure", overall=overall)
    rate_bar(fig.add_subplot(gs[2, 0:2]), tables["Payment_Method"], "Payment_Method", "Churn rate by payment method", ["Mailed Check", "Bank Withdrawal", "Credit Card"], overall=overall)
    rate_bar(fig.add_subplot(gs[2, 2:4]), tables["Internet_Type"], "Internet_Type", "Churn rate by internet type", ["Fiber Optic", "Cable", "DSL", "No Internet Service"], overall=overall)
    fig.suptitle("Customer Churn - Summary Dashboard (static, generated from Customer_Data.csv)", fontsize=15, weight="bold", color=NAVY, y=0.99)
    ASSETS_DIR.mkdir(exist_ok=True)
    fig.savefig(ASSETS_DIR / "dashboard_overview.png")
    plt.close(fig)

    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "metrics.json").write_text(json.dumps(M, indent=2, default=float))
    print(json.dumps({k: M[k] for k in ["historical_customers", "churned", "retained", "churn_rate_pct", "revenue_share_lost_pct"]}, indent=1))
    for k in ["churn_by_contract", "churn_by_tenure_group", "churn_by_payment_method", "churn_by_age_group", "churn_by_internet_type", "churn_by_gender", "churn_by_married", "churn_by_paperless_billing"]:
        print(k, {a: b["rate_pct"] for a, b in M[k].items()})
    print("states", M["top_states_by_churn_rate(min100)"])
    print("addons", addon)
    print("cats", M["churn_category_counts"]); print("corr", M["correlation_with_churn"])
    print("charge", M["avg_monthly_charge_churned"], M["avg_monthly_charge_retained"], "tenure", M["avg_tenure_churned"], M["avg_tenure_retained"])


if __name__ == "__main__":
    main()
