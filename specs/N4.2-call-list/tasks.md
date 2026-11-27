# N4.2 tasks

1. `python3 harness/node_start.py N4.2 --mark-building` must say GO.
2. Copy `specs/N4.2-call-list/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build src/call_list.py (rank, top_k_report, slice_auc, CALL_LIST) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N4.2`: every gate must PASS. Fix the code, never the test or the gate.
