<div align="center">

# 📉 Customer Churn Analysis & Prediction

**Which telecom customers leave, why they leave, and who is most at risk next.**
An end-to-end analytics project: SQL · Python · Machine Learning · Dashboard

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Pandas-data%20wrangling-150458?logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/NumPy-numerics-013243?logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/scikit--learn-modelling-F7931E?logo=scikitlearn&logoColor=white" alt="scikit-learn">
  <img src="https://img.shields.io/badge/Matplotlib-charts-11557C" alt="Matplotlib">
  <img src="https://img.shields.io/badge/Seaborn-charts-4C72B0" alt="Seaborn">
  <img src="https://img.shields.io/badge/SQL-analysis-336791?logo=postgresql&logoColor=white" alt="SQL">
  <img src="https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Power%20BI-build%20guide-F2C811?logo=powerbi&logoColor=black" alt="Power BI guide">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
</p>

<a href="assets/dashboard_overview.png">
  <img src="assets/dashboard_overview.png" alt="Customer churn summary dashboard" width="900">
</a>

<sub>Click any image in this README to open it full size.</sub>

</div>

---

## 📑 Table of contents
1. [Project overview](#-project-overview)
2. [Dashboard and visual gallery](#-dashboard-and-visual-gallery)
3. [Key insights](#-key-insights)
4. [Predictive model](#-predictive-model)
5. [Business recommendations](#-business-recommendations)
6. [Technical documentation](#-technical-documentation)
7. [Repository structure](#-repository-structure)
8. [How to run the project](#-how-to-run-the-project)
9. [Limitations, future work and conclusion](#-limitations-future-work-and-conclusion)
10. [Author](#-author)

---

## 🎯 Project overview

### Business problem
A subscription business loses revenue every time a customer cancels, and winning a new customer typically costs more than keeping an existing one.
Knowing *how many* customers left last quarter is not enough. The retention team needs to know **which customers are most likely to leave next and what is driving them out**, so limited outreach budget goes where it matters.

### Objectives
- Measure churn accurately and break it down by contract, tenure, payment method, services, demographics and geography.
- Find the customer segments where churn is concentrated.
- Build a model that ranks customers by churn risk, and test it honestly (cross-validation, held-out test set, no leakage).
- Turn the findings into specific, prioritised retention actions.

### Key business questions
1. What share of customers churn, and how much revenue do they represent?
2. Which contracts, payment methods, services and regions churn most?
3. Does tenure or price drive churn?
4. Why do customers say they leave?
5. Can we predict churn well enough to prioritise outreach?

### Analytical approach
`Raw CSV` → **profile & clean** (explicit handling of structural nulls and invalid values) → **SQL analysis** (cross-checked against pandas) → **EDA & segmentation** → **model comparison with cross-validation** → **risk scoring** → **recommendations**.

> **Dataset note.** The data is a public telecom churn dataset (6,418 customers, 32 columns), not data from a real company I worked with. Findings describe this dataset only. See [Dataset](#dataset).

---

## 🎨 Dashboard and visual gallery

All charts are generated from the data by [`src/eda.py`](src/eda.py) and [`src/model.py`](src/model.py), nothing is hand-drawn or stock imagery. The dashboard above is a static Python dashboard;
an interactive Power BI version can be built with the [guide](powerbi/README.md).

### Where does churn come from?
<table>
  <tr>
    <td align="center"><a href="visualizations/02_churn_by_contract.png"><img src="visualizations/02_churn_by_contract.png" width="430" alt="Churn by contract"></a><br><sub><b>Contract type.</b> Month-to-month customers churn at 52.4%, one-year 11.2%, two-year 2.8%.</sub></td>
    <td align="center"><a href="visualizations/04_churn_by_payment_method.png"><img src="visualizations/04_churn_by_payment_method.png" width="430" alt="Churn by payment method"></a><br><sub><b>Payment method.</b> Mailed check 42.9% and bank withdrawal 36.0% vs credit card 16.2%.</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="visualizations/07_internet_type_and_addons.png"><img src="visualizations/07_internet_type_and_addons.png" width="430" alt="Internet type and add-ons"></a><br><sub><b>Service mix.</b> Fiber optic churns at 42.5% (DSL 20.8%). Security and support add-ons cut churn to about a third.</sub></td>
    <td align="center"><a href="visualizations/12_churn_by_value_deal.png"><img src="visualizations/12_churn_by_value_deal.png" width="430" alt="Churn by value deal"></a><br><sub><b>Promotional deals.</b> Deal 5 customers churn at 68.7%; Deal 1 only 7.5%.</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="visualizations/03_churn_by_tenure.png"><img src="visualizations/03_churn_by_tenure.png" width="430" alt="Churn by tenure"></a><br><sub><b>Tenure.</b> Surprisingly flat (27-30% in every band): newer customers are <i>not</i> more likely to leave here.</sub></td>
    <td align="center"><a href="visualizations/10_segment_contract_tenure.png"><img src="visualizations/10_segment_contract_tenure.png" width="430" alt="Segmentation heatmap"></a><br><sub><b>Segmentation.</b> Contract, not tenure, sets the risk level in every tenure band.</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="visualizations/06_monthly_charge_vs_churn.png"><img src="visualizations/06_monthly_charge_vs_churn.png" width="430" alt="Monthly charge vs churn"></a><br><sub><b>Monthly charge.</b> Churners pay more on average (74.3 vs 63.0 units).</sub></td>
    <td align="center"><a href="visualizations/09_churn_categories.png"><img src="visualizations/09_churn_categories.png" width="430" alt="Churn reasons"></a><br><sub><b>Stated reasons.</b> Competitors account for 43.9% of exits.</sub></td>
  </tr>
</table>

<details>
<summary><b>More charts: age, geography, correlations</b></summary>
<br>
<table>
  <tr>
    <td align="center"><a href="visualizations/05_churn_by_age_group.png"><img src="visualizations/05_churn_by_age_group.png" width="430" alt="Churn by age"></a><br><sub>Customers aged 60+ churn at 37.5%; other bands are about 25-26%.</sub></td>
    <td align="center"><a href="visualizations/08_churn_by_state.png"><img src="visualizations/08_churn_by_state.png" width="430" alt="Churn by state"></a><br><sub>Top states by churn rate (100+ customers only, to avoid noisy small samples).</sub></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><a href="visualizations/11_correlation_heatmap.png"><img src="visualizations/11_correlation_heatmap.png" width="520" alt="Correlation heatmap"></a><br><sub>No numeric feature correlates strongly with churn on its own (|r| ≤ 0.28), so the signal is mostly in categorical features such as contract type.</sub></td>
  </tr>
</table>
</details>

### Model and scoring visuals
<table>
  <tr>
    <td align="center"><a href="visualizations/13_model_roc_pr.png"><img src="visualizations/13_model_roc_pr.png" width="430" alt="ROC and PR curves"></a><br><sub><b>Model comparison</b> on the held-out test set.</sub></td>
    <td align="center"><a href="visualizations/15_feature_importance.png"><img src="visualizations/15_feature_importance.png" width="430" alt="Feature importance"></a><br><sub><b>Top churn indicators.</b> Contract type dominates.</sub></td>
  </tr>
</table>

---

## 🔍 Key insights

All figures below are calculated from the dataset (see [`reports/metrics.json`](reports/metrics.json)).

| | |
|---|---|
| 👥 **Customers analysed** | **6,007** with a known outcome (plus 411 `Joined` customers with no outcome yet) |
| 🔴 **Churned** | **1,732** |
| 🟢 **Retained** | **4,275** |
| 📉 **Overall churn rate** | **28.8%** |
| 💰 **Revenue share of churners** | 17.6% of lifetime revenue |

> ### 🔥 Headline finding
> **Month-to-month + bank withdrawal + fiber optic** customers are **20.9% of the base but 47.0% of all churners**, with a **65.0% churn rate** (814 of 1,253).

<table>
<tr><th>Dimension</th><th>Finding</th></tr>
<tr><td><b>Contract</b></td><td>Month-to-month <b>52.4%</b> · One year 11.2% · Two year 2.8%. Month-to-month customers are 49% of the base but <b>88%</b> of churners.</td></tr>
<tr><td><b>Tenure</b></td><td>0-6 mo 28.0% · 7-12 mo 30.3% · 13-18 mo 27.0% · 19-24 mo 29.5% · 25-36 mo 29.0%. <b>No meaningful tenure effect.</b></td></tr>
<tr><td><b>Payment method</b></td><td>Mailed check <b>42.9%</b> · Bank withdrawal 36.0% · Credit card 16.2%.</td></tr>
<tr><td><b>Internet type</b></td><td>Fiber optic <b>42.5%</b> · Cable 27.6% · DSL 20.8% · No internet 8.9%.</td></tr>
<tr><td><b>Add-on services</b></td><td>Without online security 45.2% vs 14.9% with. Without premium support 45.0% vs 15.8% with.</td></tr>
<tr><td><b>Promotional deals</b></td><td>Deal 5 <b>68.7%</b> · Deal 4 27.2% · Deal 3 22.5% · Deal 2 12.9% · Deal 1 7.5% · No deal 29.5%.</td></tr>
<tr><td><b>Billing</b></td><td>Paperless billing 35.7% vs 18.4% for paper bills.</td></tr>
<tr><td><b>Monthly charge</b></td><td>Churners pay 74.3 on average vs 63.0 for retained customers.</td></tr>
<tr><td><b>Demographics</b></td><td>Age 60+ <b>37.5%</b> vs 25-26% for younger groups · Female 29.4% / Male 27.9% · Married 28.3% / Unmarried 29.3% (weak signals).</td></tr>
<tr><td><b>Geography</b></td><td>Jammu &amp; Kashmir 58.5%, Assam 41.1%, Jharkhand 37.1%, Delhi 31.9% (states with 100+ customers).</td></tr>
<tr><td><b>Stated reasons</b></td><td>Competitor 761 (43.9%) · Attitude 301 (17.4%) · Dissatisfaction 300 (17.3%) · Price 196 (11.3%) · Other 174 (10.0%).</td></tr>
</table>

---

## 🤖 Predictive model

Three classifiers were compared with stratified 5-fold cross-validation on an 80/20 train/test split (`random_state=42`). Outcome columns and IDs are excluded to prevent leakage.

| Model | CV ROC-AUC | Test ROC-AUC | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Logistic Regression | 0.880 ± 0.012 | 0.871 | 0.775 | 0.578 | 0.824 | 0.679 |
| **Random Forest (selected)** | **0.882 ± 0.011** | 0.873 | 0.801 | 0.625 | 0.778 | 0.693 |
| Gradient Boosting | 0.881 ± 0.011 | 0.877 | 0.800 | 0.617 | 0.804 | 0.698 |

- The three models are **statistically tied** (CV AUC ≈ 0.88), so I did not read anything into which one "won". The script picks the best CV score automatically.
- **Contract type is by far the most important feature** (permutation importance), followed by value deal, online security and premium support.
- The threshold is a business decision: at 0.40, recall is 83.6% (precision 56.5%); at 0.60, precision is 69.0% (recall 69.2%). See [`16_threshold_tradeoff.png`](visualizations/16_threshold_tradeoff.png).

### ⚠️ A data issue I found and handled
The 411 `Joined` customers are **not like the historical customers**: 89% are month-to-month (history: 49%) and their accumulated charges are only ~0.1× what tenure × monthly charge implies (history: ~2×).
A model that uses cumulative billing totals reads those low totals as churn signals and **flags 93% of them**, an artefact of distribution shift, not a real prediction. I excluded the cumulative columns from the model (CV AUC 0.882 instead of 0.903) and the model now flags
**250 of 411 (61%)**. That is still above the ~43% a calibrated model expects, so the scores should be used to **rank** customers, not as exact probabilities. Details in [`reports/executive_summary.md`](reports/executive_summary.md).

<details>
<summary><b>Risk tiers for the 411 Joined customers</b></summary>
<br>

| Tier | Score range | Customers |
|---|---|---|
| Critical | ≥ 0.80 | 61 |
| High | 0.50 - 0.79 | 189 |
| Medium | 0.25 - 0.49 | 118 |
| Low | < 0.25 | 43 |

Full ranked list: [`reports/at_risk_customers.csv`](reports/at_risk_customers.csv)
<br><br>
<a href="visualizations/17_joined_risk_tiers.png"><img src="visualizations/17_joined_risk_tiers.png" width="430" alt="Risk tiers"></a>
</details>

---

## 💡 Business recommendations

| Priority | Action | Evidence |
|---|---|---|
| 1 | **Move month-to-month customers onto 1-year contracts** with a discount or perk, starting with the fiber / bank-withdrawal segment (1,253 customers) | 52.4% → 11.2% churn; this one segment is 47% of churners |
| 2 | **Bundle online security and premium support** into fiber and month-to-month plans (e.g. free 3-month trial) | Churn ≈ 15% with vs ≈ 45% without |
| 3 | **Audit "Deal 5"**: who gets it, at what price, what happens when it ends | 68.7% churn, more than double the base rate |
| 4 | **Investigate the fiber tier** for quality or pricing issues, and prepare a competitor win-back / price-match offer | 42.5% vs 20.8% (DSL); competitors drive 43.9% of exits |
| 5 | **Nudge customers to card / auto-pay** and review the mailed-check and bank-withdrawal experience | 16.2% (card) vs 36.0-42.9% |
| 6 | **Targeted regional and age-60+ outreach** pilots | J&K 58.5%, Assam 41.1%; age 60+ 37.5% |
| 7 | **Use the risk ranking to order retention calls**, and A/B test offers to measure impact | Model ROC-AUC ≈ 0.87-0.88 |

> These are associations in a single snapshot, not proven causes. Each action should be A/B tested before a full rollout.

---

## 🔧 Technical documentation

### Tools and technologies
| Area | Tools |
|---|---|
| Language & data | Python 3.10+, pandas, NumPy |
| Visualisation | Matplotlib, Seaborn |
| Modelling | scikit-learn (Pipelines, ColumnTransformer, cross-validation, permutation importance) |
| SQL | Portable ANSI SQL (developed and verified on SQLite; runs on SQL Server / PostgreSQL with minor syntax changes) |
| App | Streamlit (optional risk explorer) |
| BI | Power BI build guide (no `.pbix` shipped) |

### Dataset
- **File:** [`data/raw/Customer_Data.csv`](data/raw/Customer_Data.csv): 6,418 rows × 32 columns. Public telecom churn dataset from Kaggle ("Telecom Churn Dataset"). **Check the licence on the dataset's Kaggle page before reuse**; the MIT licence in this repo covers the code only.
- **Status:** `Stayed` 4,275 · `Churned` 1,732 · `Joined` 411 (no outcome yet).
- **Dictionary:** [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md) documents every column and cleaning rule. The data carries no currency, so values are plain units.

### Data cleaning ([`src/data_prep.py`](src/data_prep.py))
| Issue | Treatment |
|---|---|
| Blank internet add-ons (1,390), `Multiple_Lines` (622), `Value_Deal` (3,548) | Structural, not missing at random → recoded to `No Internet Service` / `No Phone Service` / `No Deal` |
| Blank churn category / reason | `Not Churned` (only churners have a reason) |
| 107 negative `Monthly_Charge` values | Invalid → blanked, flagged, median-imputed in the model pipeline |
| Duplicates | None (checked by row and by `Customer_ID`; asserted in code) |
| Outliers in totals / refunds | Kept: genuine high-value profiles |
| Data types | Categoricals typed explicitly; target `Churned` derived (blank for `Joined`) |

### Exploratory data analysis ([`src/eda.py`](src/eda.py), [`notebooks/`](notebooks/01_customer_churn_analysis.ipynb))
Churn rate for every categorical dimension, add-on with/without comparison, monthly charge distribution, correlation matrix, state ranking (100+ customers),
churn reasons, contract × tenure heatmap, and a three-way segment search. Every statistic is written to `reports/metrics.json`.

### SQL analysis ([`sql/`](sql/))
- [`01_clean_view.sql`](sql/01_clean_view.sql) recreates the cleaning logic as a view.
- [`02_churn_analysis.sql`](sql/02_churn_analysis.sql) answers the business questions (overall rate, contract, payment, tenure, internet, states, reasons, segments using `HAVING`, CTEs and window functions).
- [`src/run_sql.py`](src/run_sql.py) executes them on an in-memory SQLite database and **asserts the results match the pandas numbers**.

### Modelling methodology ([`src/model.py`](src/model.py))
Stratified 80/20 split → `ColumnTransformer` (median-impute numerics, one-hot categoricals) inside a `Pipeline` (no leakage from preprocessing) → 5-fold CV on the training set → model selected by CV only → evaluated once on the test set →
permutation importance → refit on all labelled data → score `Joined` customers → tiers. Class imbalance (29% churn) is handled with `class_weight="balanced"`.

### Dashboard development
- **Static dashboard** (`assets/dashboard_overview.png`): generated by `src/eda.py`.
- **Streamlit app** ([`app/streamlit_app.py`](app/streamlit_app.py)): upload a customer CSV (same columns as the raw file), filter by threshold and risk tier, download the list.
- **Power BI:** step-by-step build guide with DAX measures in [`powerbi/README.md`](powerbi/README.md). A finished `.pbix` and its screenshots are a manual step.

---

## 📂 Repository structure

```text
Customer_Churn-_Analysis/
├── README.md                      ← you are here
├── requirements.txt               ← Python dependencies
├── LICENSE                        ← MIT (code)
├── .gitignore
├── app/
│   └── streamlit_app.py           ← interactive risk explorer
├── assets/
│   └── dashboard_overview.png     ← README header dashboard
├── data/
│   ├── DATA_DICTIONARY.md         ← column definitions + cleaning rules
│   ├── raw/Customer_Data.csv      ← original dataset (untouched)
│   └── processed/churn_clean.csv  ← cleaned dataset (from data_prep.py)
├── notebooks/
│   └── 01_customer_churn_analysis.ipynb   ← full walkthrough with outputs
├── powerbi/
│   └── README.md                  ← Power BI build guide + DAX
├── reports/
│   ├── executive_summary.md       ← findings, recommendations, limitations
│   ├── metrics.json               ← every EDA statistic used in this README
│   ├── model_metrics.json         ← model comparison and scoring summary
│   └── at_risk_customers.csv      ← ranked risk scores for Joined customers
├── sql/
│   ├── 01_clean_view.sql
│   └── 02_churn_analysis.sql
├── src/
│   ├── config.py                  ← paths and constants
│   ├── data_prep.py               ← cleaning
│   ├── eda.py                     ← metrics + charts
│   ├── model.py                   ← training, evaluation, scoring
│   ├── scoring.py                 ← reusable scoring helpers (used by the app)
│   ├── run_sql.py                 ← runs and verifies the SQL
│   └── viz_style.py               ← shared chart style
├── tests/
│   └── test_pipeline.py           ← sanity checks
└── visualizations/                ← 17 generated charts (01-17)
```
The trained model (`models/churn_model.joblib`, 26 MB) is git-ignored and rebuilt by `src/model.py`.

---

## 🚀 How to run the project

**1. Get the code**
```bash
git clone https://github.com/IShraddha8/Customer_Churn-_Analysis.git
cd Customer_Churn-_Analysis
```

**2. Create an environment and install dependencies** (Python 3.10+)
```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate        macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

**3. Rebuild everything** (≈ 1 minute)
```bash
python src/data_prep.py     # clean the raw CSV  → data/processed/churn_clean.csv
python src/eda.py           # metrics + charts   → visualizations/, assets/, reports/metrics.json
python src/model.py         # train, evaluate, score → models/, reports/
python src/run_sql.py       # run the SQL and verify it matches pandas
python tests/test_pipeline.py
```

**4. Explore**
```bash
jupyter lab notebooks/01_customer_churn_analysis.ipynb   # notebook
streamlit run app/streamlit_app.py                       # interactive risk explorer (needs step 3's model)
```

<details>
<summary><b>Troubleshooting</b></summary>

- `ModuleNotFoundError: config` → run scripts from the repo root as shown (`python src/xxx.py`).
- `Model not found` in the app → run `python src/model.py` first.
- Windows `python` not found → use `py` instead.
</details>

---

## 🧭 Limitations, future work and conclusion

### Limitations
- Single snapshot with no dates: no churn timing, trends or survival analysis; findings are **associations, not causes**.
- `Joined` customers differ from the historical base, so their scores are rankings rather than calibrated probabilities (see above).
- Public dataset: results should not be presented as findings about a real company. Monetary values have no stated currency.
- 107 negative monthly charges were treated as invalid; their true meaning is unknown.
- Small states give noisy rates (only 100+ customer states are ranked).

### Future improvements
- Add probability calibration and a cost-based threshold (cost of a retention offer vs value of a saved customer).
- Survival analysis (time-to-churn) if dated data becomes available.
- Add SHAP explanations and gradient-boosting libraries (XGBoost / LightGBM) for comparison.
- Publish the Power BI dashboard and host the Streamlit app.
- Automate retraining and run a retention A/B test to measure real impact.

### Conclusion
Churn in this dataset is a **contract and service-mix problem more than a customer-profile problem**: contract type, payment method, internet tier, security/support add-ons and one promotional deal explain most of the gap, while tenure, gender and marital status barely matter.
A simple, explainable model ranks customers well (ROC-AUC ≈ 0.88). The business value is a short, prioritised retention plan aimed at the segment that produces almost half of all churn, plus a documented caveat about where the scoring should and should not be trusted.

---

## 👤 Author

**IShraddha8**: Data Analyst portfolio project

[![GitHub](https://img.shields.io/badge/GitHub-IShraddha8-181717?logo=github)](https://github.com/IShraddha8)

If you found this project useful, feel free to ⭐ the repo. Feedback and suggestions are welcome via [issues](https://github.com/IShraddha8/Customer_Churn-_Analysis/issues).

<div align="right"><a href="#-table-of-contents">↑ back to top</a></div>
