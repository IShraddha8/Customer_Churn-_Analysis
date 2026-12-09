# Power BI dashboard: build guide

This repository does **not** include a `.pbix` file or Power BI screenshots (they must be produced in Power BI Desktop, which runs on Windows). The static Python
dashboard in `assets/dashboard_overview.png` shows the same KPIs. Follow the steps below to build the interactive version; the DAX below is a starting point and has not been run in this repo, so check the numbers against `reports/metrics.json`.

## 1. Load data
1. Power BI Desktop -> **Get data -> Text/CSV** -> `data/processed/churn_clean.csv` -> **Transform data**.
2. Check types: `Age`, `Tenure_in_Months`, `Churned` = whole number; `Monthly_Charge`, `Total_*` = decimal; the rest = text.
3. Close & Apply. Create a column to sort tenure and age groups correctly (Column tools -> *Sort by column*): add `Tenure_Sort = SWITCH([Tenure_Group],"0-6 mo",1,"7-12 mo",2,"13-18 mo",3,"19-24 mo",4,5)`.

## 2. Measures (table `churn_clean`)
```DAX
Customers (labelled) = CALCULATE ( COUNTROWS ( churn_clean ), churn_clean[Population] = "Historical" )
Churned Customers    = CALCULATE ( COUNTROWS ( churn_clean ), churn_clean[Customer_Status] = "Churned" )
Retained Customers   = CALCULATE ( COUNTROWS ( churn_clean ), churn_clean[Customer_Status] = "Stayed" )
Churn Rate           = DIVIDE ( [Churned Customers], [Customers (labelled)] )
Avg Monthly Charge   = AVERAGE ( churn_clean[Monthly_Charge] )
```
Expected values with no filters: 6,007 / 1,732 / 4,275 / 28.8%.

## 3. Page layout
| Visual | Fields |
|---|---|
| 4 KPI cards | the four measures above |
| Clustered bar: churn rate by contract | Axis `Contract`, Values `[Churn Rate]` |
| Column: churn rate by tenure | Axis `Tenure_Group` (sort by `Tenure_Sort`), Values `[Churn Rate]` |
| Bar: churn rate by payment method / internet type | Axis the field, Values `[Churn Rate]` |
| Bar: churn reasons | Axis `Churn_Category` (filter out "Not Churned"), Values `[Churned Customers]` |
| Filled map or bar: churn by state | Location `State`, Values `[Churn Rate]` (filter visual to states with 100+ customers) |
| Slicers | `Contract`, `Internet_Type`, `Married`, `Age_Group`, `Population` |

Set a **page-level filter `Population` = Historical** so `Joined` customers do not distort the rates. Use the colours from `src/viz_style.py` (red `#E4572E` = churn, blue `#2F80ED` = retained, navy `#1F3A5F` = titles).

## 4. Prediction page (optional)
Import `reports/at_risk_customers.csv` (columns: `Customer_ID, State, Age, Contract, Internet_Type, Payment_Method, Tenure_in_Months, Monthly_Charge, Total_Revenue, Churn_Probability, Risk_Tier`).
Add cards for count of customers by `Risk_Tier`, a table sorted by `Churn_Probability`, and bars by `Contract` and `State`. Note that `Total_Revenue` is cumulative to date and is not "revenue at risk"; use `Monthly_Charge` for that.

## 5. Finish
Take screenshots (View -> Full screen, or File -> Export -> PDF), save them to `assets/` as `powerbi_summary.png` and `powerbi_prediction.png`, and add them to the README gallery. Save the `.pbix` to `powerbi/` (check its size; it embeds the data).
