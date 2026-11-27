# Start here: today's lab

*Hands-on ML lab, Module 3. Read this at the start of the session (2 minutes).*

**Today we build a churn model and a revenue model live, and you make the product decisions that steer them.** By the end of the session, the repository will hold working models, a call list for Customer Success, and a case study written from the decisions you made.

## 1. Open these three things

| What | Where | Why |
| --- | --- | --- |
| The repository | The link the instructor pastes in chat (github.com/biplob819/ml-pm-lab) | Watch the build happen: every step and every decision becomes a commit |
| Your decision worksheet | `02-decision-worksheet.docx` (sent with the pre-read) | Write your prediction and your call before each poll |
| The graph map | `03-graph-map.docx`, or `docs/graph/graph.md` in the repository | See which decision unlocks which build step |

## 2. Pick your hat and tell the chat

Type one of these in chat now, and start every message with it:

- **[CS]** Customer Success lead: your team's time.
- **[FIN]** Finance lead: the forecast and revenue protected.
- **[DATA]** Data and risk owner: data quality, leakage, fairness.
- **[PM]** Product lead: the decision and the trade-off.

## 3. What happens at each decision

1. Claude Code finishes a build step and prints the evidence.
2. You write your prediction and your call on the worksheet.
3. A poll opens. Vote; results stay hidden until it closes.
4. One line in chat: your hat and your reason.
5. The instructor decides out loud and records it. On screen you will see `RESULT: PASS` and `Ready to start next`.

## 4. Where to look in the repository while we build

| File | What it shows |
| --- | --- |
| `docs/graph/graph.md` | The build graph: decisions (shaded) and build steps |
| `decisions/product.toml` | Every decision. All start as `TBD`, and you will watch them fill in |
| `docs/decisions.md` | The decision log: what we chose, why, and the strongest objection |
| `src/` | The code Claude Code writes, one script per step |
| `reports/` | The results: model scores, the 200-call list, the monitoring chart, and at the end the case study |
| The commit history | One commit per step and per decision, in the order we made them |

The instructor pushes after each step. Refresh the page to follow along.

## 5. Optional: run it yourself after class

For learners comfortable with a terminal (Python 3.11 or later):

```bash
git clone https://github.com/biplob819/ml-pm-lab.git && cd ml-pm-lab
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/download.py         # downloads the data once (45 MB)
python3 harness/node_done.py --next      # what the graph says is ready
```

Then try the take-home in the recap pack: change one decision, rerun the build, and see what moves.

## 6. What you will have at the end

- A repository with every step and decision recorded.
- The case study (`reports/case_study.docx`): results, the algorithm and why, the decisions and their reasons, written from **your** votes.
- The recap pack and a 30-minute take-home.
