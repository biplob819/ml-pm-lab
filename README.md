# ml-pm-lab

Live lab: who should Customer Success call with 200 calls a month?

**Decision D-0:** build a simple rule baseline first (no order in 60 days), then test churn and revenue models against it. Success = share of churner revenue covered by the 200 calls.

Built node by node with Claude Code and [Build Harness](https://github.com/biplob819/build-harness). **The product decisions are made by the class.**

- The graph: [docs/graph/graph.md](docs/graph/graph.md). Yellow D nodes are product decisions; every build step waits for the decisions above it.
- Open decisions: [decisions/product.toml](decisions/product.toml), `TBD` until the class votes.
- What is ready now: `python3 harness/node_done.py --next`.
- **Learners: start with [materials/00-start-here.docx](materials/00-start-here.docx)** (also as [Markdown](materials/00-start-here.md)).
- At the end of the session, `tools/case_study.py` writes `reports/case_study.docx` from the class's own decisions.

Data: UCI Online Retail II (CC BY 4.0), downloaded by the first build node.
