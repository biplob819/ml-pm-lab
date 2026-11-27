# N4.1: Churn classifier and baselines

Build node: built by Claude Code behind the gates.

## Problem
A model is worth running only if it beats the simple rule and the recency score.

## Scope
src/churn.py: HistGradientBoostingClassifier seed 42; AUC train/test; recency AUC; rule precision/recall; thresholds 0.3/0.5/0.7; saves the scored test table.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.
