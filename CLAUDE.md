# Build rules for ml-pm-lab

Live lab: who should Customer Success call with 200 calls a month? Claude Code builds; the PM and the class decide.

## Product decisions
- Every product decision lives in `decisions/product.toml` and is read through `config.decision()`. Never hard-code a decision value in `src/`, and never fill in a `TBD` yourself: a TBD decision stops the build on purpose.
- Record a class decision with `python3 harness/decide.py Dk choice=... --why "..."`; the reasoning goes in `docs/decisions.md`.

## ML rules
- Use seed 42 (`config.SEED`) for every random step: splits, models, sampling.
- Respect the cut-off: features use only transactions before the snapshot cut-off date; targets use only what happens after it. No feature may look past the cut-off.
- Split by time, never at random. Train on earlier snapshots, test on later ones.
- Always compare a model with a simple baseline (the rule or "repeat last quarter") before claiming it works.

## Build rules
- Work node by node from `docs/graph/graph.md`. Start with `python3 harness/node_start.py <node> --mark-building`; finish with `python3 harness/node_done.py <node>`. Every gate must pass. Fix the code, never the test or the gate.
- Copy a node's `specs/<node>/acceptance/*.py` into `tests/` before writing code; names and report keys must match the tests.
- After changing code, rerun the script that produces each report so `reports/` matches the code.
- Print short summaries: a few lines of key numbers per script, not data dumps.
- Raw data and models stay out of git (`data/`, `models/` are ignored).
