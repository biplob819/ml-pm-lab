# Build graph: churn and revenue-at-risk lab

Source of truth for node dependencies. A node may start only when every node in its `Depends on` cell is green (all its rows in `catalog.tsv` are green). No cycles.

There are two kinds of node:

- **D nodes are product decisions.** The PM and the class make them. A D node goes green when its value is written in `decisions/product.toml` with a rationale and its test passes. Until then, every build node below it gets NO-GO from `node_start.py`.
- **W and N nodes are build steps.** Claude Code builds them. Each one goes green only through `node_converge.py`, with a test cited as proof.

Numbering: decision D-*k* in `docs/decisions.md` = node `Dk.1` here = table `[Dk]` in `decisions/product.toml`.

```mermaid
flowchart TD
  D0["D0.1 Decision, capacity,<br/>success measure"]:::dec --> W0["W0.1 Repo, rules, harness"]
  W0 --> N1["N1.1 Download + profile"]
  N1 --> D1["D1.1 Missing customer IDs"]:::dec
  D1 --> N2["N2.1 Churn-window scan"]
  N2 --> D2["D2.1 Churn window"]:::dec
  D2 --> N31["N3.1 Features + time split"]
  N31 --> N32["N3.2 One more feature"]
  N32 --> D3["D3.1 Ship the 0.89 model?"]:::dec
  D3 --> N41["N4.1 Churn classifier + baselines"]
  N41 --> D4["D4.1 Precision or recall"]:::dec
  D4 --> N42["N4.2 200-call list + slices"]
  N42 --> D5["D5.1 Which list to call"]:::dec
  D3 --> N5["N5.1 Revenue regressor"]
  N5 --> D6["D6.1 Finance metric"]:::dec
  D5 --> N6["N6.1 Monitoring replay"]
  D6 --> N6
  N6 --> D7["D7.1 Monitoring response"]:::dec
  D7 --> N7["N7.1 Architecture + data-flow diagrams"]
  N7 --> N8["N8.1 Case study for the company"]
  classDef dec fill:#fde68a,stroke:#b45309,color:#111
```

| Node | Title | Depends on | Verified by | Deliverable |
| --- | --- | --- | --- | --- |
| **D0.1** | Decision, capacity and success measure | — | test_decisions | `[D0]`: build a rule baseline first; 200 calls a month; success = churner revenue covered by the 200 calls |
| **W0.1** | Repository, rules and harness | D0.1 | node_converge | Folders, pinned requirements, CLAUDE.md rules, harness, README with the decision |
| **N1.1** | Download and profile | W0.1 | node_converge | `src/download.py`, `src/profile_data.py`, `reports/profile.json` |
| **D1.1** | Missing customer IDs | N1.1 | test_decisions | `[D1]`: what to do with the 23% of rows that have no customer ID |
| **N2.1** | Churn-window scan | D1.1 | node_converge | `src/labels.py`, `reports/labels.json`: churn share at 30, 60, 90 and 180 days |
| **D2.1** | Churn window | N2.1 | test_decisions | `[D2]`: the label definition |
| **N3.1** | Features and time split | D2.1 | node_converge | `src/features.py`, `data/processed/train.csv` and `test.csv` |
| **N3.2** | One more feature | N3.1 | node_converge | `src/leakage_demo.py`, `reports/leakage.json` |
| **D3.1** | Leakage verdict | N3.2 | test_decisions | `[D3]`: ship the 0.89 model or not |
| **N4.1** | Churn classifier and baselines | D3.1 | node_converge | `src/churn.py`: AUC against the recency score and the 60-day rule, plus thresholds |
| **D4.1** | Churn metric | N4.1 | test_decisions | `[D4]`: precision or recall, given 200 calls |
| **N4.2** | 200-call list and slices | D4.1 | node_converge | Three rankings of the top 200, slice AUCs, `reports/call_list.csv` |
| **D5.1** | Call list | N4.2 | test_decisions | `[D5]`: which list Customer Success calls |
| **N5.1** | Revenue regressor | D3.1 | node_converge | `src/revenue.py`, `reports/revenue.json` |
| **D6.1** | Finance metric | N5.1 | test_decisions | `[D6]`: the metric and pass mark for the finance forecast |
| **N6.1** | Monitoring replay | D5.1, D6.1 | node_converge | `src/monitor.py`, `reports/monitoring.png` and `monitoring.csv` |
| **D7.1** | Monitoring response | N6.1 | test_decisions | `[D7]`: what to do about drift, and the alert threshold |
| **N7.1** | Architecture and data-flow diagrams | D7.1 | node_converge | `docs/architecture.md`, drawn with the class; `tools/render_diagrams.py` makes the PNGs |
| **N8.1** | Case study for the company | N7.1 | node_converge | `tools/case_study.py` writes `reports/case_study.docx` from the class's decisions and the live results |

## Why this shape

- **The decisions are the critical path.** Every build node after N1.1 waits on a product decision. The model cannot learn a label nobody has chosen.
- **Churn and revenue fan out after D3.1.** Both need clean features and the leakage verdict. Neither needs the other until monitoring, which joins them (N6.1 depends on D5.1 and D6.1).
- **No arrow without data, a decision or authority.** N5.1 does not depend on the churn metric (D4.1), because the revenue model does not use it.
