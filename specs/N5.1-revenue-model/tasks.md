# N5.1 tasks

1. `python3 harness/node_start.py N5.1 --mark-building` must say GO.
2. Copy `specs/N5.1-revenue-model/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build src/revenue.py (train_model, predict, total_error, finance_source) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N5.1`: every gate must PASS. Fix the code, never the test or the gate.
