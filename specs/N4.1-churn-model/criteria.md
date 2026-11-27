# N4.1 acceptance criteria

- **CHURN-01**: Classifier against two baselines; threshold trade-off. Proof: logical `tests/test_churn_thresholds.py›"test_thresholds_trade_precision_for_recall"`; contract `tests/test_churn.py›"test_churn_model_beats_both_baselines"`; safety `n/a:internal computation on the leakage-checked feature tables`.
