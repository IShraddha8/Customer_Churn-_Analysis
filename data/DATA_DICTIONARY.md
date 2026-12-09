# Data dictionary

Source file: `data/raw/Customer_Data.csv`, 6,418 rows x 32 columns, one row per customer. Cleaned output: `data/processed/churn_clean.csv`
(created by `src/data_prep.py`, adds the derived columns at the bottom). The file contains no currency information, so monetary values are reported as plain units.

## Raw columns

| Column | Type | Description | Missing in raw file? |
|---|---|---|---|
| `Customer_ID` | text | Unique customer identifier (suffix = state code) | no |
| `Gender` | Male / Female | | no |
| `Age` | int | Age in years (18-85) | no |
| `Married` | Yes / No | | no |
| `State` | text | Indian state / union territory | no |
| `Number_of_Referrals` | int | Customers referred (0-15) | no |
| `Tenure_in_Months` | int | Months with the company (1-36) | no |
| `Value_Deal` | Deal 1-5 | Promotional deal, if any | yes (3,548): no deal |
| `Phone_Service` | Yes / No | | no |
| `Multiple_Lines` | Yes / No | | yes (622): customer has no phone service |
| `Internet_Service` | Yes / No | | no |
| `Internet_Type` | Fiber Optic / Cable / DSL | | yes (1,390): no internet service |
| `Online_Security`, `Online_Backup`, `Device_Protection_Plan`, `Premium_Support` | Yes / No | Add-on services | yes (1,390 each): no internet service |
| `Streaming_TV`, `Streaming_Movies`, `Streaming_Music`, `Unlimited_Data` | Yes / No | Add-on services | yes (1,390 each): no internet service |
| `Contract` | Month-to-Month / One Year / Two Year | | no |
| `Paperless_Billing` | Yes / No | | no |
| `Payment_Method` | Bank Withdrawal / Credit Card / Mailed Check | | no |
| `Monthly_Charge` | float | Current monthly charge. **107 rows are negative (invalid), see cleaning** | no |
| `Total_Charges` | float | Cumulative charges to date | no |
| `Total_Refunds` | float | Cumulative refunds | no |
| `Total_Extra_Data_Charges` | int | Cumulative extra-data charges | no |
| `Total_Long_Distance_Charges` | float | Cumulative long-distance charges | no |
| `Total_Revenue` | float | Charges - refunds + extra data + long distance (verified to hold to rounding) | no |
| `Customer_Status` | Stayed / Churned / Joined | Outcome. `Joined` = no outcome yet (411 customers) | no |
| `Churn_Category` | Competitor / Attitude / Dissatisfaction / Price / Other | Stated reason group | yes (4,686): not churned |
| `Churn_Reason` | text | Detailed stated reason | yes (4,686): not churned |

## Derived columns (added by `src/data_prep.py`)

| Column | Definition |
|---|---|
| `Churned` | 1 = Churned, 0 = Stayed, blank = Joined (unlabelled) |
| `Population` | `Historical` (Stayed + Churned, 6,007) or `New Joiner` (Joined, 411) |
| `Negative_Monthly_Charge` | 1 if the raw `Monthly_Charge` was negative |
| `Age_Group` | <30, 30-39, 40-49, 50-59, 60+ |
| `Tenure_Group` | 0-6, 7-12, 13-18, 19-24, 25-36 months |

## Cleaning rules

| Issue | Treatment | Why |
|---|---|---|
| Blank add-on / internet type | `No Internet Service` | Blank means "not applicable", not "unknown" |
| Blank `Multiple_Lines` | `No Phone Service` | Same |
| Blank `Value_Deal` | `No Deal` | No promotion applied |
| Blank churn category / reason | `Not Churned` | Only churners have a reason |
| Negative `Monthly_Charge` (107 rows) | Set to blank, median-imputed inside the model pipeline; flagged in `Negative_Monthly_Charge` | Not a valid price; excluding the rows would discard otherwise good records |
| Duplicates | None found (rows and IDs) | Checked, asserted in code |
| Outliers in totals / refunds | Kept | Genuine high-value billing profiles |

## Leakage columns (never used as model inputs)
`Customer_Status`, `Churned`, `Churn_Category`, `Churn_Reason` describe the outcome; `Customer_ID` is an identifier.

## Cumulative columns excluded from the model
`Total_Charges`, `Total_Revenue`, `Total_Long_Distance_Charges`, `Total_Extra_Data_Charges`, `Total_Refunds` are not comparable between historical and `Joined` customers
(see `reports/executive_summary.md`, *Data limitations*), so they are used for EDA only.
