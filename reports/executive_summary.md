# Executive summary: Customer churn analysis

**Data:** public telecom churn dataset, 6,418 customers (6,007 with a known outcome). Results below are calculated from that file; they describe this dataset, not any specific company.
All numbers are reproducible with `python src/eda.py` and are stored in `reports/metrics.json`.

## The headline
**28.8% of customers churned (1,732 of 6,007).** Churners account for 17.6% of lifetime revenue in the data. They pay more per month on average (74.3 vs 63.0) but are not newer customers (average tenure 17.5 vs 17.3 months).

## What separates churners from stayers

| Driver | Churn rate | Comment |
|---|---|---|
| Month-to-month contract | **52.4%** (vs 11.2% one-year, 2.8% two-year) | 88% of all churners are month-to-month |
| Mailed check / bank withdrawal / credit card | 42.9% / 36.0% / **16.2%** | Card payers are the most loyal |
| Fiber optic / cable / DSL / no internet | **42.5%** / 27.6% / 20.8% / 8.9% | Fiber is the problem tier |
| Paperless billing yes / no | 35.7% / 18.4% | |
| Value Deal 5 vs no deal | **68.7%** vs 29.5% | Deals 1-2 retain well (7.5%, 12.9%) |
| No online security / no premium support | 45.2% / 45.0% | vs 14.9% / 15.8% with the service |
| Age 60+ | 37.5% | Other age bands are all about 25-26% |
| Highest-churn states (100+ customers) | Jammu & Kashmir 58.5%, Assam 41.1%, Jharkhand 37.1% | |
| Gender, marital status, referrals, tenure alone | roughly flat (28-30%) | Weak signals |

**One segment concentrates the problem:** month-to-month + bank withdrawal + fiber optic = 20.9% of customers but **47.0% of churners** (65.0% churn rate).
Stated reasons: competitor 43.9%, attitude 17.4%, dissatisfaction 17.3%, price 11.3%, other 10.0%.

## Recommendations
1. **Convert month-to-month customers to annual contracts**, starting with the 1,253-customer fiber / bank-withdrawal segment. Every contract upgrade moves a customer from a ~52% to an ~11% churn group (association, not proven causal effect: test with an A/B offer).
2. **Bundle security and premium support** into fiber and month-to-month plans. Customers with these add-ons churn at roughly a third of the rate of those without. Pilot a free trial to learn whether it is the service or the type of customer.
3. **Audit Deal 5.** 69% churn is more than double the base rate, so review who is offered it, at what price and what happens when it ends.
4. **Investigate the fiber tier** for service quality or pricing problems (42.5% vs 20.8% on DSL), and build a competitor win-back / price-match script, since competitors drive 44% of exits.
5. **Move customers to card or auto-pay** with a small incentive; review the mailed-check and bank-withdrawal journey for friction.
6. **Focus regional retention** on Jammu & Kashmir, Assam and Jharkhand, and run an age-60+ outreach pilot.

## Predictive model
Three models (logistic regression, random forest, gradient boosting) were compared with 5-fold cross-validation on an 80/20 stratified split. All score ROC-AUC ~0.88 in CV, so they are statistically tied.
The selected model (random forest, best CV score) reaches **test ROC-AUC 0.873, accuracy 80.1%, precision 62.5%, recall 77.8%, F1 69.3%** at a 0.50 threshold.
Contract type is by far the most important feature. Lowering the threshold to 0.40 raises recall to 83.6% at 56.5% precision (`visualizations/16_threshold_tradeoff.png`): pick the threshold from the relative cost of a lost customer vs a wasted retention offer.

## Data limitations (read before using the scores)
* **The 411 `Joined` customers are a different population.** 89% are month-to-month (history: 49%) and their cumulative charges are about 0.1x what tenure x monthly charge implies (history: about 2x).
  A model using cumulative totals flags 93% of them as churners, which is an artefact. The deployed model therefore excludes cumulative billing columns (CV ROC-AUC 0.882 vs 0.903 with them).
  Even so, treat its output as a **ranking**: it flags 250 of 411 (61%), while a calibrated model expects about 43% to churn.
* Model probabilities come from class-balanced training and are not calibrated; use them to prioritise, not as exact likelihoods.
* The data is a single snapshot with no dates, so we cannot say *when* customers churn or measure trends; all findings are associations.
* 107 negative monthly charges were treated as invalid; their true meaning (credits?) is unknown.
* Small states have noisy rates; only states with 100+ customers are ranked.
* The data is a public dataset, so figures should not be presented as findings about a real company.
