# N1.1 tasks

1. `python3 harness/node_start.py N1.1 --mark-building` must say GO.
2. Copy `specs/N1.1-download-profile/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build src/download.py (combine_sheets keeps each invoice once), src/data.py (read_raw, clean, purchases), src/profile_data.py (profile) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N1.1`: every gate must PASS. Fix the code, never the test or the gate.
