# Case study: which 200 accounts should Customer Success call?

*Churn and revenue-at-risk modelling for a UK online wholesaler. Generated on 30 November 2026 from the decisions the class made and the models it built in the live session.*

## 1. Summary

**Call the 200 with the highest revenue at risk each month; finance plans on the simple baseline; in production: Keep churn; finance on the baseline; retrain revenue; alert at 15%.**

| Question | What we found | What we decided |
| --- | --- | --- |
| Can a model predict which accounts will stop buying? | AUC 0.75 on the test month, against 0.69 for days since last purchase. | Precision in the top 200 |
| Who goes on the 200-call list? | The 200 likeliest churners hold 1% of churners' recent revenue; the chosen list holds 45%. | The 200 with the highest revenue at risk |
| Can a model forecast next quarter's revenue? | Model −32% on the total, baseline +12%; MAE model £320, baseline £366. | Error on the total, pass mark ±15%: finance uses the baseline |
| Does it hold up in production? | Churn AUC 0.73 to 0.75; revenue model −34% to −54% on the total. | Keep churn; finance on the baseline; retrain revenue; alert at 15% |

## 2. The business problem

The company sells to other businesses and bills them each time they buy, much like usage-based SaaS billing. There is no contract, so a customer that stops ordering simply goes quiet. Customer Success can make 200 calls a month.

- Classification: will this account stop buying in the next 90 days?
- Regression: how much will this account spend in the next 90 days?
- Combined: revenue at risk, the chance an account leaves times what it is worth.

## 3. The data

- UCI Online Retail II, 2009-12-01 to 2011-12-09, CC BY 4.0; 1,044,848 line items, 5,942 customers.
- Each invoice kept once: the source workbook's two yearly sheets overlap in December 2010.
- 22.5% of rows have no customer ID. Decision D1: Drop rows with no customer ID, and record it.
- 3,349 active accounts at the 1 March 2011 test cut-off (bought in the previous 180 days).
- Training: nine monthly cut-offs, March to November 2010. Features use only data before each cut-off.

## 4. How we trained: algorithm and split

Algorithm: gradient-boosted decision trees (scikit-learn HistGradientBoostingClassifier for churn, HistGradientBoostingRegressor for revenue), default settings, seed 42.

- Why trees: the signals are non-linear and interact (recency, frequency and spend combine). Revenue features are heavily skewed. Trees need no scaling and are robust to outliers.
- Why this implementation: it trains in seconds on about 23,000 rows, handles missing values natively, and is a strong default on tabular data.
- Considered and not used: logistic regression, which is easier to explain but needs feature transforms; deep learning, which brings no gain on ten tabular features.
- Why defaults, no tuning: the lesson is the decisions, not hyperparameters. The baselines (the 60-day rule and days since purchase) set the bar the model must beat.
- Regression target: log(1 + revenue), because revenue is skewed and most accounts spend nothing in a quarter. The trade-off: such a model predicts close to the typical account, so its totals come out low (section 7).

Split: by time, never at random.

| Set | Cut-offs | Rows | Purpose |
| --- | --- | --- | --- |
| Training | 1st of each month, March to November 2010 (9 snapshots) | 23,526 | Fit the models |
| Test | 1 March 2011 | 3,349 | Score on months the model never saw |
| Production replay | 1st of each month, April to September 2011 | 6 months | Check the models hold up without retraining |

- Why not a random split: rows from the same account and the same season would sit on both sides, so the model would be scored on patterns it had already seen. A time split mirrors how the model is used: trained on the past, run on the future.
- Guards: features use only rows before each cut-off; the last training labels end before the test cut-off; a test proves it.
- Overfitting check: AUC on training months against the test month (section 5). The gap shows how much the model memorises.

## 5. Classification: who will churn?

Decision D2: churn = No purchase in 90 days. At 1 March 2011 that labels 58% of active accounts as churners. Other windows: 30 days 79%, 60 days 67%, 90 days 58%, 180 days 45%.

| Approach | Result on the test month |
| --- | --- |
| Rule: no purchase in the last 60 days | Precision 0.70, recall 0.76 |
| Score: days since last purchase | AUC 0.69 |
| Gradient-boosted classifier | AUC 0.75 on the test month (0.82 on training months) |
| Same model plus a feature that sees the future | AUC 0.90. Decision D3: Reject the leaky feature |

| Threshold | Accounts flagged | Precision | Recall |
| --- | --- | --- | --- |
| 0.3 | 2,052 | 0.73 | 0.77 |
| 0.5 | 1,168 | 0.79 | 0.48 |
| 0.7 | 270 | 0.85 | 0.12 |

## 6. From model to action: the 200-call list

Decision D4: Precision in the top 200. Three ways to choose the 200:

| Ranking | Churners in the 200 | Precision | Recent revenue of those churners | Share of all churners' recent revenue |
| --- | --- | --- | --- | --- |
| Most likely to churn | 169 | 84% | £5,381 | 1% |
| Churn probability x last-90-day revenue  (chosen) | 93 | 46% | £170,106 | 45% |
| 60-day rule, biggest accounts first | 102 | 51% | £58,524 | 15% |

Decision D5: call the 200 with the highest revenue at risk. It puts £170,106 of churners' recent revenue (45%) in front of Customer Success, against 1% for the most-likely list.

| Segment | AUC | Accounts |
| --- | --- | --- |
| UK | 0.75 | 3,070 |
| Other countries | 0.80 | 279 |
| Small accounts | 0.60 | 1,674 |
| Large accounts | 0.71 | 1,675 |

The model is weak on small accounts. A fair policy: the model for large accounts, the simple rule or an automated email for small ones.

## 7. Regression: next quarter's revenue

| Forecast | Total | Error on the total | Error per account (MAE) |
| --- | --- | --- | --- |
| Gradient-boosted model | £966,086 | −32% | £320 |
| Baseline: repeat last 90 days | £1.59m | +12% | £366 |
| Predict zero | £0 | −100% | £425 |

Actual revenue: £1.42m. Per-account error picks the model; error on the total picks the baseline. 58% of accounts buy nothing in the quarter. Decision D6: Error on the total, pass mark ±15%, so finance uses the baseline.

## 8. Production: six months without retraining

![Churn model and revenue forecasts, April to September 2011](reports/monitoring.png)

| Cut-off | Churn rate | Churn AUC | Revenue model, total error | Baseline, total error |
| --- | --- | --- | --- | --- |
| 2011-04-01 | 56% | 0.75 | −38% | +10% |
| 2011-05-01 | 52% | 0.75 | −42% | −4% |
| 2011-06-01 | 50% | 0.75 | −34% | +10% |
| 2011-07-01 | 48% | 0.74 | −40% | +3% |
| 2011-08-01 | 44% | 0.74 | −43% | −5% |
| 2011-09-01 | 39% | 0.73 | −54% | −24% |

The revenue model missed the ±15% bar in 6 of 6 months. Decision D7: Keep churn; finance on the baseline; retrain revenue; alert at 15%.

## 9. Decision log

| # | Question | Decision | Why | Decided by | Strongest objection |
| --- | --- | --- | --- | --- | --- |
| D0 | What would you build first to fill the 200 calls? | Start from a simple rule as the baseline | Share a simple rule baseline (no order in 60 days) first: it fills the 200 calls today and sets the bar any churn or revenue model must beat | class vote 2026-11-28 (owner call) |  |
| D1 | 23% of rows have no customer ID. What should we do? | Drop rows with no customer ID, and record it | Rows with no customer ID cannot be tied to an account, so they can never be churn-scored or called; dropping them loses about 14% of revenue but no callable account | class vote 2026-11-28 (owner call) |  |
| D2 | Which window should define churn? | No purchase in 90 days | 90 days covers the normal monthly-to-bimonthly reorder gap of wholesale buyers (30 days flags 79% of active accounts), yet still flags lost accounts in time to call them | class vote 2026-11-28 (owner call) |  |
| D3 | The model now scores 0.89 instead of 0.75. Ship it? | Reject the leaky feature | The whole-dataset order count includes orders placed after the cut-off, so the 0.89 is the model reading the answer; on prediction day it is not knowable, so ship the honest 0.75 model | class vote 2026-11-28 (owner call) |  |
| D4 | Customer Success can make 200 calls. Which matters more? | Precision in the top 200 | Only 200 calls a month against about 1,900 churners, so recall is capped near 10% whatever we do; what we control is that each call reaches a real churner | class vote 2026-11-28 (owner call) |  |
| D5 | Which list should Customer Success call? | The 200 with the highest revenue at risk | Combine the ML churn probability with recent revenue to call the clients whose loss costs most: covers 44.6% of churner revenue (the D0 success measure) against 1.4% for probability alone, accepting lower precision (0.47) | class vote 2026-11-28 (owner call) |  |
| D6 | Finance wants next quarter's revenue. Which metric decides? | Error on the total, pass mark ±15% | Finance plans on the quarterly total; repeat-last-90-days is off by +11.5% and passes a 15% mark, the ML model is off by -32.2% and fails, so finance uses repeat-last-90-days | class vote 2026-11-28 (owner call) |  |
| D7 | Monitoring shows drift. What do you do now? | Keep churn; finance on the baseline; retrain revenue; alert at 15% | Churn AUC holds at 0.73-0.75 so the churn model stays; the revenue model misses the total by 34-54% every month, so finance stays on repeat-last-90-days while we retrain and improve the revenue model until its total error is back inside the 15% pass mark | class vote 2026-11-30 (owner call) |  |

## 10. Business impact and how to prove it

- Each month Customer Success calls 200 accounts holding 45% of the recent revenue of accounts about to leave: £170,106 of about £381,747 in the test quarter.
- Revenue covered is not revenue saved: saved = covered x the share of called churners a call keeps. That save rate is unknown.
- To measure it: for three months, call 200 top-ranked accounts and hold out a comparable group that is not called.

## Appendix: how the system works

![Tech architecture: scripts, what they read and write, where decisions and gates sit](docs/img/tech-architecture.png)

![Data flow: from a raw line item to the call list and the finance forecast](docs/img/data-flow.png)

Models: scikit-learn HistGradientBoosting, seed 42, 10 features per account. Every product decision is read from decisions/product.toml by the code, and the build graph would not proceed until each was recorded.
