"""Train, compare and evaluate churn models (scikit-learn only), then score the 'Joined' customers.

Run:  python src/model.py
Outputs: models/churn_model.joblib, reports/model_metrics.json, reports/at_risk_customers.csv,
         visualizations/13-17_*.png
"""
import json

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, PrecisionRecallDisplay, RocCurveDisplay, accuracy_score, average_precision_score,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config import (CLEAN_CSV, ID_COL, LEAKAGE_COLS, MODELS_DIR, RANDOM_STATE, REPORTS_DIR, RISK_THRESHOLD, VIS_DIR)
from scoring import risk_tier
from viz_style import AMBER, BLUE, GREY, NAVY, RED, TEAL, apply_style

# Cumulative billing totals grow with time-on-book and are NOT comparable for the 'Joined' customers
# (median Total_Charges is ~0.1x what tenure x monthly charge implies, vs ~2x for historical customers), so they are excluded
# to avoid scoring a shifted population. See reports/executive_summary.md ("Data limitations").
CUMULATIVE_COLS = ["Total_Charges", "Total_Revenue", "Total_Long_Distance_Charges", "Total_Extra_Data_Charges", "Total_Refunds"]
DROP = LEAKAGE_COLS + [ID_COL, "Population", "Age_Group", "Tenure_Group", "Negative_Monthly_Charge"] + CUMULATIVE_COLS


def build_pipeline(estimator, num_cols, cat_cols, scale=False):
    num = [("impute", SimpleImputer(strategy="median"))] + ([("scale", StandardScaler())] if scale else [])
    pre = ColumnTransformer([("num", Pipeline(num), num_cols),
                             ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols)])
    return Pipeline([("pre", pre), ("model", estimator)])


def main():
    apply_style()
    df = pd.read_csv(CLEAN_CSV)
    hist, joined = df[df.Population == "Historical"].copy(), df[df.Population != "Historical"].copy()
    X, y = hist.drop(columns=DROP), hist["Churned"].astype(int)

    # Benchmark: same boosting model WITH cumulative totals (shows what excluding them costs).
    Xb = hist.drop(columns=[c for c in DROP if c not in CUMULATIVE_COLS])
    bench = build_pipeline(HistGradientBoostingClassifier(learning_rate=0.06, max_depth=4, max_iter=250, l2_regularization=1.0, class_weight="balanced",
                                                          random_state=RANDOM_STATE), Xb.select_dtypes(include="number").columns.tolist(),
                           Xb.select_dtypes(exclude="number").columns.tolist())
    bench_auc = cross_val_score(bench, Xb, y, cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), scoring="roc_auc", n_jobs=-1).mean()
    bench.fit(Xb, y)
    bench_flag = float((bench.predict_proba(joined.drop(columns=[c for c in DROP if c not in CUMULATIVE_COLS]))[:, 1] >= RISK_THRESHOLD).mean())
    cat_cols = X.select_dtypes(exclude="number").columns.tolist()
    num_cols = X.select_dtypes(include="number").columns.tolist()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)

    candidates = {
        "Logistic Regression": build_pipeline(LogisticRegression(max_iter=2000, class_weight="balanced"), num_cols, cat_cols, scale=True),
        "Random Forest": build_pipeline(RandomForestClassifier(n_estimators=300, min_samples_leaf=3, class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1), num_cols, cat_cols),
        "Gradient Boosting": build_pipeline(HistGradientBoostingClassifier(learning_rate=0.06, max_depth=4, max_iter=250, l2_regularization=1.0,
                                                                           class_weight="balanced", random_state=RANDOM_STATE), num_cols, cat_cols),
    }
    cv = StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE)
    rows, fitted = [], {}
    for name, pipe in candidates.items():
        cv_auc = cross_val_score(pipe, Xtr, ytr, cv=cv, scoring="roc_auc", n_jobs=-1)
        pipe.fit(Xtr, ytr)
        proba, pred = pipe.predict_proba(Xte)[:, 1], pipe.predict(Xte)
        rows.append({"model": name, "cv_roc_auc_mean": cv_auc.mean(), "cv_roc_auc_std": cv_auc.std(), "test_roc_auc": roc_auc_score(yte, proba),
                     "test_pr_auc": average_precision_score(yte, proba), "accuracy": accuracy_score(yte, pred), "precision": precision_score(yte, pred),
                     "recall": recall_score(yte, pred), "f1": f1_score(yte, pred)})
        fitted[name] = pipe
        print(f"{name:20s} cvAUC={cv_auc.mean():.4f}  testAUC={rows[-1]['test_roc_auc']:.4f}  acc={rows[-1]['accuracy']:.3f}  "
              f"P={rows[-1]['precision']:.3f}  R={rows[-1]['recall']:.3f}  F1={rows[-1]['f1']:.3f}")
    res = pd.DataFrame(rows).round(4)
    best = res.sort_values("cv_roc_auc_mean", ascending=False).iloc[0]["model"]  # selected on CV only, not on the test set
    final = fitted[best]
    print("selected (by CV ROC-AUC):", best)

    # Evaluation plots ---------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    for (name, pipe), col in zip(fitted.items(), [GREY, TEAL, RED]):
        RocCurveDisplay.from_estimator(pipe, Xte, yte, ax=axes[0], name=name, curve_kwargs={"color": col})
        PrecisionRecallDisplay.from_estimator(pipe, Xte, yte, ax=axes[1], name=name, curve_kwargs={"color": col})
    axes[0].plot([0, 1], [0, 1], ls="--", color="#bbb")
    axes[0].set_title("ROC curves (held-out test set)")
    axes[1].set_title("Precision-recall curves (held-out test set)")
    fig.savefig(VIS_DIR / "13_model_roc_pr.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.8, 4.2))
    ConfusionMatrixDisplay.from_estimator(final, Xte, yte, display_labels=["Stayed", "Churned"], cmap="Blues", colorbar=False, ax=ax)
    ax.grid(False); ax.set_title(f"Confusion matrix - {best}")
    fig.savefig(VIS_DIR / "14_confusion_matrix.png"); plt.close(fig)

    pi = permutation_importance(final, Xte, yte, scoring="roc_auc", n_repeats=15, random_state=RANDOM_STATE, n_jobs=-1)
    imp = pd.Series(pi.importances_mean, index=Xte.columns).sort_values(ascending=False)
    imp_std = pd.Series(pi.importances_std, index=Xte.columns)[imp.index]
    top = imp.head(12)[::-1]
    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.barh(top.index.str.replace("_", " "), top.values, xerr=imp_std[top.index].values, color=BLUE, ecolor=GREY)
    ax.set_title("Top churn indicators (permutation importance)")
    ax.set_xlabel("Drop in test ROC-AUC when feature is shuffled")
    fig.savefig(VIS_DIR / "15_feature_importance.png"); plt.close(fig)

    # Threshold trade-off ------------------------------------------------------------------
    proba_te = final.predict_proba(Xte)[:, 1]
    thr = np.linspace(0.1, 0.9, 33)
    tt = pd.DataFrame({"threshold": thr, "precision": [precision_score(yte, proba_te >= t, zero_division=0) for t in thr],
                       "recall": [recall_score(yte, proba_te >= t) for t in thr]})
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(tt.threshold, tt.precision, color=BLUE, label="Precision"); ax.plot(tt.threshold, tt.recall, color=RED, label="Recall")
    ax.axvline(RISK_THRESHOLD, color=GREY, ls="--"); ax.set_xlabel("Decision threshold"); ax.set_title("Precision vs recall by threshold"); ax.legend(frameon=False)
    fig.savefig(VIS_DIR / "16_threshold_tradeoff.png"); plt.close(fig)

    # Refit on all labelled data, then score the Joined customers ---------------------------
    final.fit(X, y)
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump({"pipeline": final, "feature_columns": X.columns.tolist(), "model_name": best}, MODELS_DIR / "churn_model.joblib")
    jp = final.predict_proba(joined.drop(columns=DROP))[:, 1]
    scored = joined[[ID_COL, "State", "Age", "Contract", "Internet_Type", "Payment_Method", "Tenure_in_Months", "Monthly_Charge", "Total_Revenue"]].copy()
    scored["Churn_Probability"] = jp.round(4)
    scored["Risk_Tier"] = risk_tier(jp)
    scored = scored.sort_values("Churn_Probability", ascending=False)
    scored.to_csv(REPORTS_DIR / "at_risk_customers.csv", index=False)
    tiers = scored.Risk_Tier.value_counts().reindex(["Critical", "High", "Medium", "Low"], fill_value=0)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(tiers.index, tiers.values, color=[RED, AMBER, BLUE, TEAL])
    for i, v in enumerate(tiers.values):
        ax.text(i, v + 2, str(v), ha="center", fontsize=10)
    ax.set_title("Risk-score tiers of the 411 'Joined' customers"); ax.set_ylabel("Customers")
    fig.savefig(VIS_DIR / "17_joined_risk_tiers.png"); plt.close(fig)

    # Calibrated expected churn rate (unweighted model) - class-balanced probabilities run high, so this is the sanity check.
    plain = build_pipeline(HistGradientBoostingClassifier(learning_rate=0.06, max_depth=4, max_iter=250, l2_regularization=1.0, random_state=RANDOM_STATE),
                           num_cols, cat_cols).fit(X, y)
    expected_rate = float(plain.predict_proba(joined.drop(columns=DROP))[:, 1].mean())

    out = {"selected_model": best, "benchmark_with_cumulative_totals": {"cv_roc_auc": round(bench_auc, 4), "share_of_joined_flagged": round(bench_flag, 3)},
           "joined_expected_churn_rate_calibrated": round(expected_rate, 3), "split": f"stratified 80/20, random_state={RANDOM_STATE}", "train_rows": len(Xtr), "test_rows": len(Xte),
           "comparison": res.to_dict("records"), "top_features": imp.head(10).round(4).to_dict(),
           "features_used": X.columns.tolist(), "joined_scoring": {"customers": len(scored), "flagged_at_threshold": int((jp >= RISK_THRESHOLD).sum()), "tiers": tiers.to_dict(),
                              "monthly_recurring_charge_of_flagged": round(float(scored.loc[scored.Churn_Probability >= RISK_THRESHOLD, "Monthly_Charge"].sum()), 2)},
           "threshold_table": tt.round(3).iloc[::4].to_dict("records")}
    (REPORTS_DIR / "model_metrics.json").write_text(json.dumps(out, indent=2, default=float))
    print("benchmark", bench_auc, bench_flag, "expected", expected_rate); print(res.to_string(index=False)); print(imp.head(10).round(4).to_string()); print(out["joined_scoring"])


if __name__ == "__main__":
    main()
