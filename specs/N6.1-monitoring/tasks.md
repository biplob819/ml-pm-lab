# N6.1 tasks

1. `python3 harness/node_start.py N6.1 --mark-building` must say GO.
2. Copy `specs/N6.1-monitoring/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build src/monitor.py (monitor_rows) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N6.1`: every gate must PASS. Fix the code, never the test or the gate.
