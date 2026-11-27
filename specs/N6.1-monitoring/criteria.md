# N6.1 acceptance criteria

- **MON-01**: Six-month replay table and chart. Proof: logical `tests/test_monitor.py›"test_monitor_rows_one_per_month"`; contract `tests/test_monitor.py›"test_monitoring_report_covers_six_months"`; safety `n/a:internal computation on the leakage-checked feature tables`.
- **MON-02**: Production replay over six months. Proof: logical `tests/test_monitor.py›"test_revenue_alert_fires_in_production"`; contract `tests/test_monitor.py›"test_monitoring_report_covers_six_months"`; safety `n/a:internal computation on the leakage-checked feature tables`.
