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
