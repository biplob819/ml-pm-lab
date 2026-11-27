# N1.1 acceptance criteria

- **DATA-01**: Rows, dates, customers, missing IDs, cancellations, countries. Proof: logical `tests/test_data.py›"test_profile_counts_missing_ids_and_cancellations"`; contract `tests/test_data.py›"test_profile_report_matches_source_shape"`; safety `n/a:public CC BY 4.0 dataset, customers are anonymous numbers, nothing is sent anywhere`.
- **DATA-02**: The week duplicated across the two sheets is kept once (D-10). Proof: logical `tests/test_data.py›"test_overlapping_sheets_keep_each_invoice_once"`; contract `tests/test_data.py›"test_profile_report_matches_source_shape"`; safety `n/a:deduplication of a public file, no external input`.
