# Changelog

<!-- One entry per node, tagged with the node id: the records gate looks for [<node>]. -->

## [D0.1] Decision, capacity and success measure

- Build order, calls per month and success measure are decided with a rationale.

## [W0.1] Repository, rules and harness

- Project rules, pinned requirements, README; raw data kept out of git.

## [N1.1] Download and profile

- Rows, dates, customers, missing IDs, cancellations, countries.
- The week duplicated across the two sheets is kept once (D-10).

## [D1.1] Missing customer IDs

- Missing-ID treatment decided with a rationale.

## [N2.1] Churn-window scan

- Churn share by window; cleaning enforces D1.

## [D2.1] Churn window

- Churn window decided with a rationale.

## [N3.1] Features and time split

- Feature and target tables, time split, no future data.
- Churn label reads the D2 window.

## [N3.2] One more feature

- Leakage shown and contained.

## [D3.1] Leakage verdict

- Leakage verdict decided with a rationale.

## [N4.1] Churn classifier and baselines

- Classifier against two baselines; threshold trade-off.

## [N5.1] Revenue regressor

- Totals and MAE against the baseline: the metric decides the winner.
- Finance-source rule under a total-error pass mark.

## [D4.1] Churn metric

- Churn metric decided with a rationale.

## [N4.2] 200-call list and slices

- Top-200 comparison of three rankings at D0 capacity.
- Rankings correct; slice AUCs reported.

## [D5.1] Call list

- Call-list ranking decided with a rationale.

## [D6.1] Finance metric

- Finance metric and pass mark decided.

## [N6.1] Monitoring replay

- Six-month replay table and chart.
- Production replay over six months.

## [D7.1] Monitoring response

- Monitoring response and alert decided.

## [N7.1] Architecture and data-flow diagrams

- Both diagrams exist and cover every script.

## [N8.1] Case study for the company

- Case study generated from the decisions and live results.
