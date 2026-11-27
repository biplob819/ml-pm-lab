# N3.1 acceptance criteria

- **FEA-01**: Feature and target tables, time split, no future data. Proof: logical `tests/test_features.py›"test_snapshot_features_and_targets"`; contract `tests/test_features.py›"test_saved_tables_respect_time_split"`; safety `tests/test_features.py›"test_features_ignore_everything_after_cutoff"`.
- **FEA-02**: Churn label reads the D2 window. Proof: logical `tests/test_features.py›"test_churn_label_follows_d2_window"`; contract `tests/test_features.py›"test_saved_tables_respect_time_split"`; safety `tests/test_features.py›"test_features_ignore_everything_after_cutoff"`.
