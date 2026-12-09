-- 01_clean_view.sql
-- Cleans the raw table `customer_raw` (one row per customer, loaded from data/raw/Customer_Data.csv).
-- Mirrors src/data_prep.py. Portable SQL: tested on SQLite; for SQL Server swap COALESCE->ISNULL if preferred.

DROP VIEW IF EXISTS vw_churn_clean;

CREATE VIEW vw_churn_clean AS
SELECT
    Customer_ID, Gender, Age, Married, State, Number_of_Referrals, Tenure_in_Months,
    COALESCE(Value_Deal, 'No Deal')                       AS Value_Deal,
    Phone_Service,
    COALESCE(Multiple_Lines, 'No Phone Service')          AS Multiple_Lines,
    Internet_Service,
    COALESCE(Internet_Type, 'No Internet Service')        AS Internet_Type,
    COALESCE(Online_Security, 'No Internet Service')      AS Online_Security,
    COALESCE(Online_Backup, 'No Internet Service')        AS Online_Backup,
    COALESCE(Device_Protection_Plan, 'No Internet Service') AS Device_Protection_Plan,
    COALESCE(Premium_Support, 'No Internet Service')      AS Premium_Support,
    Contract, Paperless_Billing, Payment_Method,
    CASE WHEN Monthly_Charge < 0 THEN NULL ELSE Monthly_Charge END AS Monthly_Charge,   -- 107 invalid negatives
    Total_Charges, Total_Refunds, Total_Extra_Data_Charges, Total_Long_Distance_Charges, Total_Revenue,
    Customer_Status,
    COALESCE(Churn_Category, 'Not Churned')               AS Churn_Category,
    COALESCE(Churn_Reason,   'Not Churned')               AS Churn_Reason,
    CASE Customer_Status WHEN 'Churned' THEN 1 WHEN 'Stayed' THEN 0 END AS Churned,     -- NULL for 'Joined'
    CASE WHEN Tenure_in_Months <= 6  THEN '0-6 mo'
         WHEN Tenure_in_Months <= 12 THEN '7-12 mo'
         WHEN Tenure_in_Months <= 18 THEN '13-18 mo'
         WHEN Tenure_in_Months <= 24 THEN '19-24 mo'
         ELSE '25-36 mo' END                              AS Tenure_Group,
    CASE WHEN Age < 30 THEN '<30' WHEN Age < 40 THEN '30-39' WHEN Age < 50 THEN '40-49'
         WHEN Age < 60 THEN '50-59' ELSE '60+' END        AS Age_Group
FROM customer_raw;
