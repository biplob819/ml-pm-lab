# N4.1 tasks

1. `python3 harness/node_start.py N4.1 --mark-building` must say GO.
2. Copy `specs/N4.1-churn-model/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build src/churn.py (train_model, rule_flag, SCORED_TEST) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N4.1`: every gate must PASS. Fix the code, never the test or the gate.
