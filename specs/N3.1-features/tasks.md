# N3.1 tasks

1. `python3 harness/node_start.py N3.1 --mark-building` must say GO.
2. Copy `specs/N3.1-features/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build src/features.py (snapshot, build_tables, FEATURES, TRAIN_CUTOFFS, TEST_CUTOFF), src/common.py (load_tables, save_json, r) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N3.1`: every gate must PASS. Fix the code, never the test or the gate.
