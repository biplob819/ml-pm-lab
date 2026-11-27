# W0.1 tasks

1. `python3 harness/node_start.py W0.1 --mark-building` must say GO.
2. Copy `specs/W0.1-harness/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build CLAUDE.md, README.md, requirements.txt (pin pandas, scikit-learn, matplotlib, openpyxl, python-docx, pytest, ruff) so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py W0.1`: every gate must PASS. Fix the code, never the test or the gate.
