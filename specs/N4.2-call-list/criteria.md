# N4.2 acceptance criteria

- **CALL-01**: Top-200 comparison of three rankings at D0 capacity. Proof: logical `tests/test_call_list.py›"test_top_k_report_math"`; contract `tests/test_call_list.py›"test_call_list_compares_three_rankings"`; safety `n/a:internal computation on the leakage-checked feature tables`.
- **SLICE-01**: Rankings correct; slice AUCs reported. Proof: logical `tests/test_call_list.py›"test_rankings_order_accounts"`; contract `tests/test_call_list.py›"test_slices_reported"`; safety `n/a:internal computation on the leakage-checked feature tables`.
