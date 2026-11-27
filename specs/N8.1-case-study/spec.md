# N8.1: Case study for the company

Build node: generated live at the end of the session.

## Problem
The company needs one document with the results and the decisions the class made, not the reference run's.

## Scope
`tools/case_study.py` reads decisions/product.toml, docs/decisions.md, reports/*.json, reports/monitoring.png and docs/img/*.png, and writes reports/case_study.md and reports/case_study.docx. It covers the algorithm and the time split, both models' results, the call list, production, the decision log and how to prove impact.

## Design
Reads outputs only, never model code, so it reflects whatever the class decided. Diagrams come from N7.1 via `tools/render_diagrams.py`.
