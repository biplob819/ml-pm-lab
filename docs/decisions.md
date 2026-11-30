# Decisions

<!-- One entry per decision, newest last. D-0 to D-7 are the product decisions, one per D node in docs/graph/graph.md and one table in decisions/product.toml. Engineering decisions start at D-8. Never reuse a number. -->

## D-0: What would you build first to fill the 200 calls?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D0.1

**Decision:** choice = rule_baseline_first, calls_per_month = 200, success_measure = share of churner revenue covered by the 200 calls
**Why:** Share a simple rule baseline (no order in 60 days) first: it fills the 200 calls today and sets the bar any churn or revenue model must beat
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-1 (open, closed below): 23% of rows have no customer ID. What should we do?

**Date:** 2026-11-28 · **Status:** closed by the D-1 entry below (drop). The class first chose to stop and ask the data owner. · **Node:** D1.1

**What the data shows (reports/profile.json, N1.1):**
- 22.5% of rows (235k of 1,044,848) have no customer ID. These rows carry 14.4% of revenue from positive-quantity lines.
- 8,752 of 53,628 invoices have no ID. No invoice mixes ID and no-ID lines, so the ID is missing for the whole invoice, not for single lines.
- 98.7% of no-ID rows are UK, against 89.9% of rows with an ID.
- The typical no-ID invoice is a single line worth £0 (median), while the typical invoice with an ID has 11 lines worth £238. 2.5% of no-ID rows have a zero or negative price; rows with an ID have none.
- The share varies by quarter: 17% to 30%, highest in Q4 2009 and Q1 2011.

**Questions for the data owner:**
1. What creates an invoice with no customer ID: guest or walk-in sales, marketplace orders, manual adjustments, or a system fault?
2. Can any of them be linked back to a customer (another key, an email, a delivery address)?
3. Why does the share jump to 30% in Q4 2009 and Q1 2011? Did a system or process change then?
4. Are the single-line £0 invoices real sales, or internal entries (samples, write-offs, stock adjustments)?

**Reopen if (how D1 closes):** the owner's answer goes to a class vote. The build supports `drop` today (`python3 harness/decide.py D1 choice=drop --why ...`). Any other treatment, such as linking IDs back or treating the rows as one guest account, needs a new option in `clean()` and its test before it can be recorded.

## D-1: 23% of rows have no customer ID. What should we do?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D1.1

**Decision:** choice = drop
**Why:** Rows with no customer ID cannot be tied to an account, so they can never be churn-scored or called; dropping them loses about 14% of revenue but no callable account
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-2: Which window should define churn?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D2.1

**Decision:** choice = 90
**Why:** 90 days covers the normal monthly-to-bimonthly reorder gap of wholesale buyers (30 days flags 79% of active accounts), yet still flags lost accounts in time to call them
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-3: The model now scores 0.89 instead of 0.75. Ship it?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D3.1

**Decision:** choice = reject_leaky_feature
**Why:** The whole-dataset order count includes orders placed after the cut-off, so the 0.89 is the model reading the answer; on prediction day it is not knowable, so ship the honest 0.75 model
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-4: Customer Success can make 200 calls. Which matters more?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D4.1

**Decision:** choice = precision_at_200
**Why:** Only 200 calls a month against about 1,900 churners, so recall is capped near 10% whatever we do; what we control is that each call reaches a real churner
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-5: Which list should Customer Success call?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D5.1

**Decision:** choice = revenue_at_risk
**Why:** Combine the ML churn probability with recent revenue to call the clients whose loss costs most: covers 44.6% of churner revenue (the D0 success measure) against 1.4% for probability alone, accepting lower precision (0.47)
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-6: Finance wants next quarter's revenue. Which metric decides?

**Date:** 2026-11-28 · **Decided by:** owner with the class (owner call) · **Node:** D6.1

**Decision:** choice = total_error, pass_mark = 0.15
**Why:** Finance plans on the quarterly total; repeat-last-90-days is off by +11.5% and passes a 15% mark, the ML model is off by -32.2% and fails, so finance uses repeat-last-90-days
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-7: Monitoring shows drift. What do you do now?

**Date:** 2026-11-30 · **Decided by:** owner with the class (owner call) · **Node:** D7.1

**Decision:** choice = keep_churn_switch_revenue_to_baseline_and_retrain, alert_total_error = 0.15
**Why:** Churn AUC holds at 0.73-0.75 so the churn model stays; the revenue model misses the total by 34-54% every month, so finance stays on repeat-last-90-days while we retrain and improve the revenue model until its total error is back inside the 15% pass mark
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)
