# D5.1 tasks

0. Copy `specs/D5.1-call-list-decision/acceptance/*.py` into `tests/`.
1. Show the evidence from the node above and run the poll.
2. Write the class's choice and rationale into `[D5]` in decisions/product.toml.
3. Add D-5 to docs/decisions.md (options, strongest argument against, reopen if).
4. `python3 harness/node_converge.py D5.1`; flip the row green with its proofs.

Live shortcut: `python3 harness/decide.py D5 choice=... --why "..." --run src/call_list.py`
