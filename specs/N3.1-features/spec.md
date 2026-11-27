# N3.1: Features and time split

Build node: built by Claude Code behind the gates.

## Problem
Features must use only what we would know on prediction day, and the test set must come after training in time.

## Scope
src/features.py: 9 monthly training cut-offs Mar-Nov 2010, test at 1 Mar 2011, 10 features, two targets; churn window from D2.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.
