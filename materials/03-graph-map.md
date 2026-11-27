# Graph map: how the build is wired

The whole build is a **graph of nodes**. An arrow means "cannot start until this is done".

- **D nodes (the shaded boxes) are product decisions.** You make them.
- **W and N nodes are build steps.** Claude Code builds them, and each one only counts as done when its tests pass.
- **The last node, N8.1, writes the case study** from your decisions and the results.

```mermaid
flowchart TD
  D0["D0 What to build first,<br/>200 calls, success measure"]:::dec --> W0["W0.1 Repo + rules for the AI"]
  W0 --> N1["N1.1 Download + profile the data"]
  N1 --> D1["D1 Missing customer IDs"]:::dec
  D1 --> N2["N2.1 How churn changes with the window"]
  N2 --> D2["D2 Define churn"]:::dec
  D2 --> N31["N3.1 Features + time split"]
  N31 --> N32["N3.2 One more feature:<br/>does it help?"]
  N32 --> D3["D3 Ship the 0.89 model?"]:::dec
  D3 --> N41["N4.1 Churn model vs baselines"]
  N41 --> D4["D4 Precision or recall"]:::dec
  D4 --> N42["N4.2 Three ways to pick 200 calls"]
  N42 --> D5["D5 Which list to call"]:::dec
  D3 --> N5["N5.1 Revenue model vs baseline"]
  N5 --> D6["D6 Finance metric + pass mark"]:::dec
  D5 --> N6["N6.1 Six months in production"]
  D6 --> N6
  N6 --> D7["D7 What to do about drift"]:::dec
  D7 --> N7["N7.1 Architecture + data-flow diagrams"]
  N7 --> N8["N8.1 Case study from your decisions"]
  classDef dec fill:#fde68a,stroke:#b45309,color:#111
```

## How to read it

| You will see | It means |
| --- | --- |
| `DO NOT START: … dependency D2.1 is spec` | A build step is blocked because a decision above it has not been made. |
| `Recorded D2: choice=90` | The class's decision is written into `decisions/product.toml`, which the code reads. |
| `RESULT: PASS` | Every gate passed: style checks, tests, proofs, no secrets, records. |
| `Ready to start next: N3.1` | The graph has unlocked the next step. |
| `Ready to start next: N4.1, N5.1` | **Fan-out**: churn and revenue can now be built in parallel. Neither needs the other until monitoring. |

## Three questions to keep asking

1. **Which arrows carry a decision?** Every build step after the data download waits on one of yours.
2. **Why does N5.1 (revenue) not wait on D4 (precision or recall)?** Because the revenue model does not use that decision. A good graph has no arrow that carries no data, decision or authority.
3. **What would change if Customer Success had 400 calls?** Find the one node where that number lives (D0), and trace everything downstream of it.

## The diagrams we will draw together (N7.1)

At the end we will ask Claude Code to draw two diagrams from the code, and you will challenge them:
- **Tech architecture:** which scripts run, what each reads and writes, where the decisions file is read, where the gates sit.
- **Data flow:** from a raw line item to a name on the call list, with the decision that shapes each step.
