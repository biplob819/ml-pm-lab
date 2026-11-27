# N8.1 tasks

1. `python3 harness/node_start.py N8.1 --mark-building` must say GO.
2. Copy `specs/N8.1-case-study/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build nothing new: run `.venv/bin/python tools/case_study.py` (shipped in tools/) and review reports/case_study.docx with the class so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N8.1`: every gate must PASS. Fix the code, never the test or the gate.
