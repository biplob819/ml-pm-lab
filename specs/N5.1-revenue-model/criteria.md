# N5.1 acceptance criteria

- **REV-01**: Totals and MAE against the baseline: the metric decides the winner. Proof: logical `tests/test_revenue.py›"test_total_error_sign"`; contract `tests/test_revenue.py›"test_the_metric_decides_which_model_wins"`; safety `n/a:internal computation on the leakage-checked feature tables`.
- **REV-02**: Finance-source rule under a total-error pass mark. Proof: logical `tests/test_revenue.py›"test_finance_source_rule"`; contract `tests/test_revenue.py›"test_most_accounts_buy_nothing"`; safety `n/a:internal computation on the leakage-checked feature tables`.
