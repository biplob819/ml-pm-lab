# N5.1: Revenue regressor

Build node: built by Claude Code behind the gates.

## Problem
Finance needs next quarter's revenue from these accounts.

## Scope
src/revenue.py: HistGradientBoostingRegressor on log(1+revenue) seed 42; baseline repeats last 90 days; totals and MAE incl. predict-zero; finance_source rule.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.
