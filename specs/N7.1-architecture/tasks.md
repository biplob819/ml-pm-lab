# N7.1 tasks

1. `python3 harness/node_start.py N7.1 --mark-building` must say GO.
2. Copy `specs/N7.1-architecture/acceptance/*.py` into `tests/`. These are the failing tests: the acceptance criteria, written before the code.
3. Read them, then build docs/architecture.md, then run `python3 tools/render_diagrams.py` so they pass. Names and report keys must match the tests.
4. Run the scripts and print the short summary.
5. `python3 harness/node_done.py N7.1`: every gate must PASS. Fix the code, never the test or the gate.
