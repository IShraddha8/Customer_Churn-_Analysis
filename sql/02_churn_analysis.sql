-- 02_churn_analysis.sql
-- Business questions answered in SQL. All queries use only labelled customers (Churned IS NOT NULL).
-- Blocks are tagged with a short label comment so src/run_sql.py can run and verify each one.

-- @overall
SELECT COUNT(*) AS customers, SUM(Churned) AS churned, COUNT(*) - SUM(Churned) AS retained,
       ROUND(100.0 * SUM(Churned) / COUNT(*), 2) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL;

-- @by_contract
SELECT Contract, COUNT(*) AS customers, SUM(Churned) AS churned, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL
GROUP BY Contract ORDER BY churn_rate_pct DESC;

-- @by_payment_method
SELECT Payment_Method, COUNT(*) AS customers, SUM(Churned) AS churned, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL
GROUP BY Payment_Method ORDER BY churn_rate_pct DESC;

-- @by_tenure_group
SELECT Tenure_Group, COUNT(*) AS customers, SUM(Churned) AS churned, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL
GROUP BY Tenure_Group ORDER BY MIN(Tenure_in_Months);

-- @by_internet_type
SELECT Internet_Type, COUNT(*) AS customers, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL
GROUP BY Internet_Type ORDER BY churn_rate_pct DESC;

-- @top_states_min100
SELECT State, COUNT(*) AS customers, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL
GROUP BY State HAVING COUNT(*) >= 100
ORDER BY churn_rate_pct DESC LIMIT 10;

-- @churn_reasons
SELECT Churn_Category, COUNT(*) AS churned_customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM vw_churn_clean WHERE Churned = 1
GROUP BY Churn_Category ORDER BY churned_customers DESC;

-- @segment_contract_x_tenure
SELECT Contract, Tenure_Group, COUNT(*) AS customers, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean WHERE Churned IS NOT NULL
GROUP BY Contract, Tenure_Group ORDER BY Contract, MIN(Tenure_in_Months);

-- @high_risk_segments  (segments with 100+ customers and churn at least 1.5x the overall rate)
WITH overall AS (SELECT AVG(Churned) AS r FROM vw_churn_clean WHERE Churned IS NOT NULL)
SELECT Contract, Payment_Method, Internet_Type, COUNT(*) AS customers, ROUND(100.0 * AVG(Churned), 1) AS churn_rate_pct
FROM vw_churn_clean, overall
WHERE Churned IS NOT NULL
GROUP BY Contract, Payment_Method, Internet_Type, overall.r
HAVING COUNT(*) >= 100 AND AVG(Churned) >= 1.5 * overall.r
ORDER BY churn_rate_pct DESC;
