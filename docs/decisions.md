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
