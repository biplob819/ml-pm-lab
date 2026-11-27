#!/usr/bin/env python3
"""N8.1: write the case study for the company from what the class actually decided and built.

Reads only outputs, never model code:
  decisions/product.toml          the class's decisions, rationales and votes
  docs/decisions.md               the strongest objection recorded for each decision
  reports/*.json, monitoring.png  the results of the live run
  docs/img/*.png                  the architecture and data-flow diagrams (tools/render_diagrams.py)

Writes reports/case_study.md and reports/case_study.docx.

Usage: .venv/bin/python tools/case_study.py
"""

from __future__ import annotations

import datetime as dt
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUT_MD = REPORTS / "case_study.md"
OUT_DOCX = REPORTS / "case_study.docx"

LABELS = {
    "D0": {"rule_baseline_first": "Start from a simple rule as the baseline", "churn_model": "Build a churn model first",
           "revenue_model": "Build a revenue model first", "both": "Build both models"},
    "D1": {"drop": "Drop rows with no customer ID, and record it"},
    "D3": {"reject_leaky_feature": "Reject the leaky feature"},
    "D4": {"precision_at_200": "Precision in the top 200", "recall": "Recall", "both": "Precision and recall equally",
           "neither": "Neither"},
    "D5": {"probability": "the 200 most likely to churn", "revenue_at_risk": "the 200 with the highest revenue at risk",
           "rule_then_revenue": "the 60-day rule, biggest accounts first"},
    "D6": {"total_error": "Error on the total", "mae": "Error per account (MAE)", "both": "Both"},
    "D7": {"keep_both": "Keep both models", "retrain_both": "Retrain both models",
           "keep_churn_switch_revenue_to_baseline_and_retrain": "Keep churn; finance on the baseline; retrain revenue",
           "turn_off": "Turn everything off"},
}
RANK_NAMES = {"probability": "Most likely to churn", "revenue_at_risk": "Churn probability x last-90-day revenue",
              "rule_then_revenue": "60-day rule, biggest accounts first"}


# ---------- inputs ----------
def load(name: str) -> dict:
    p = REPORTS / name
    return json.loads(p.read_text()) if p.exists() else {}


def decisions() -> dict:
    return tomllib.loads((ROOT / "decisions" / "product.toml").read_text())


def objections() -> dict[str, str]:
    p = ROOT / "docs" / "decisions.md"
    out: dict[str, str] = {}
    if not p.exists():
        return out
    for sec in re.split(r"(?m)^(?=## D-\d+:)", p.read_text())[1:]:
        k = re.match(r"## D-(\d+):", sec).group(1)
        m = re.search(r"\*\*Strongest argument against:\*\*\s*(.+)", sec)
        if m and not m.group(1).startswith("("):
            out[f"D{k}"] = m.group(1).strip()
    return out


def label(d: dict, k: str) -> str:
    e = d.get(k, {})
    c = e.get("choice", "TBD")
    if c == "TBD":
        return "Not decided"
    if k == "D2":
        return f"No purchase in {c} days"
    if k == "D6" and c == "total_error":
        return f"Error on the total, pass mark ±{float(e.get('pass_mark', 0)):.0%}"
    if k == "D7" and "alert_total_error" in e and e["alert_total_error"] != "TBD":
        return f"{LABELS['D7'].get(c, c)}; alert at {float(e['alert_total_error']):.0%}"
    return LABELS.get(k, {}).get(c, str(c)).capitalize() if k == "D5" else LABELS.get(k, {}).get(c, str(c))


def pct(x: float, signed: bool = False) -> str:
    return f"{x:+.0%}".replace("-", "−") if signed else f"{x:.0%}"


def gbp(x: float) -> str:
    return f"£{x/1e6:.2f}m" if abs(x) >= 1e6 else f"£{x:,.0f}"


# ---------- document model: list of blocks, rendered to Markdown and Word ----------
def build() -> list[tuple]:
    d, obj = decisions(), objections()
    prof, lab, leak, churn = load("profile.json"), load("labels.json"), load("leakage.json"), load("churn.json")
    calls, rev, fin, mon = load("call_list.json"), load("revenue.json"), load("finance_forecast.json"), load("monitoring.json")
    k = int(d["D0"].get("calls_per_month", 200)) if d["D0"].get("calls_per_month") != "TBD" else 200
    window = d["D2"].get("choice")
    chosen = d["D5"].get("choice")
    top = calls.get("top_k", {})
    ch = top.get(chosen, {})
    prob = top.get("probability", {})
    source = fin.get("source", "not decided")
    months = mon.get("months", [])
    pass_mark = float(mon.get("pass_mark_D6", fin.get("pass_mark_D6", 0.15)))
    b: list[tuple] = []

    b.append(("title", f"Case study: which {k} accounts should Customer Success call?"))
    b.append(("note", f"Churn and revenue-at-risk modelling for a UK online wholesaler. Generated on {dt.date.today():%d %B %Y} "
                      "from the decisions the class made and the models it built in the live session."))

    # 1. Summary
    lead = (f"Call {LABELS['D5'].get(chosen, 'the chosen list')} each month; finance plans on the "
            f"{'ML model' if source == 'model' else 'simple baseline' if source == 'baseline' else 'no forecast yet: neither met the bar'}; "
            f"in production: {label(d, 'D7')}.")
    b.append(("h1", "1. Summary"))
    b.append(("lead", lead))
    rows = []
    if churn:
        rows.append(["Can a model predict which accounts will stop buying?",
                     f"AUC {churn['auc_test']:.2f} on the test month, against {churn['auc_recency_score']:.2f} for days since last purchase.",
                     label(d, "D4")])
    if ch:
        rows.append([f"Who goes on the {k}-call list?",
                     f"The {k} likeliest churners hold {pct(prob.get('share_of_all_churner_recent_revenue', 0))} of churners' recent revenue; "
                     f"the chosen list holds {pct(ch['share_of_all_churner_recent_revenue'])}.",
                     label(d, "D5")])
    if rev:
        rows.append(["Can a model forecast next quarter's revenue?",
                     f"Model {pct(rev['model_total_error'], True)} on the total, baseline {pct(rev['baseline_total_error'], True)}; "
                     f"MAE model {gbp(rev['mae_model'])}, baseline {gbp(rev['mae_baseline'])}.",
                     f"{label(d, 'D6')}: finance uses the {source}"])
    if months:
        aucs = [m["churn_auc"] for m in months]
        errs = [m["revenue_error_model"] for m in months]
        rows.append(["Does it hold up in production?",
                     f"Churn AUC {min(aucs):.2f} to {max(aucs):.2f}; revenue model {pct(max(errs), True)} to {pct(min(errs), True)} on the total.",
                     label(d, "D7")])
    b.append(("table", ["Question", "What we found", "What we decided"], rows))

    # 2. Business problem
    b.append(("h1", "2. The business problem"))
    b.append(("p", f"The company sells to other businesses and bills them each time they buy, much like usage-based SaaS billing. "
                   f"There is no contract, so a customer that stops ordering simply goes quiet. Customer Success can make {k} calls a month."))
    b.append(("bullets", ["Classification: will this account stop buying in the next 90 days?",
                          "Regression: how much will this account spend in the next 90 days?",
                          "Combined: revenue at risk, the chance an account leaves times what it is worth."]))

    # 3. Data
    if prof:
        b.append(("h1", "3. The data"))
        b.append(("bullets", [
            f"UCI Online Retail II, {prof['date_min']} to {prof['date_max']}, CC BY 4.0; {prof['rows']:,} line items, {prof['customers']:,} customers.",
            "Each invoice kept once: the source workbook's two yearly sheets overlap in December 2010.",
            f"{prof['share_missing_customer_id']:.1%} of rows have no customer ID. Decision D1: {label(d, 'D1')}.",
            f"{lab.get('active_accounts', 0):,} active accounts at the 1 March 2011 test cut-off (bought in the previous 180 days).",
            "Training: nine monthly cut-offs, March to November 2010. Features use only data before each cut-off.",
        ]))


    # 4. How we trained
    def nrows(name: str) -> int:
        f = ROOT / "data" / "processed" / name
        return max(0, sum(1 for _ in f.open()) - 1) if f.exists() else 0

    b.append(("h1", "4. How we trained: algorithm and split"))
    b.append(("p", "Algorithm: gradient-boosted decision trees (scikit-learn HistGradientBoostingClassifier for churn, "
                   "HistGradientBoostingRegressor for revenue), default settings, seed 42."))
    b.append(("bullets", [
        "Why trees: the signals are non-linear and interact (recency, frequency and spend combine). "
        "Revenue features are heavily skewed. Trees need no scaling and are robust to outliers.",
        "Why this implementation: it trains in seconds on about 23,000 rows, handles missing values natively, and is a strong default on tabular data.",
        "Considered and not used: logistic regression, which is easier to explain but needs feature transforms; "
        "deep learning, which brings no gain on ten tabular features.",
        "Why defaults, no tuning: the lesson is the decisions, not hyperparameters. The baselines (the 60-day rule and days since purchase) "
        "set the bar the model must beat.",
        "Regression target: log(1 + revenue), because revenue is skewed and most accounts spend nothing in a quarter. "
        "The trade-off: such a model predicts close to the typical account, so its totals come out low (section 7).",
    ]))
    b.append(("p", "Split: by time, never at random."))
    tr, te = nrows("train.csv"), nrows("test.csv")
    b.append(("table", ["Set", "Cut-offs", "Rows", "Purpose"], [
        ["Training", "1st of each month, March to November 2010 (9 snapshots)", f"{tr:,}" if tr else "n/a", "Fit the models"],
        ["Test", "1 March 2011", f"{te:,}" if te else "n/a", "Score on months the model never saw"],
        ["Production replay", "1st of each month, April to September 2011", "6 months", "Check the models hold up without retraining"],
    ]))
    b.append(("bullets", [
        "Why not a random split: rows from the same account and the same season would sit on both sides, "
        "so the model would be scored on patterns it had already seen. A time split mirrors how the model is used: trained on the past, run on the future.",
        "Guards: features use only rows before each cut-off; the last training labels end before the test cut-off; a test proves it.",
        "Overfitting check: AUC on training months against the test month (section 5). The gap shows how much the model memorises.",
    ]))

    # 5. Classification
    if churn:
        b.append(("h1", "5. Classification: who will churn?"))
        share = lab.get("churn_share", {}).get(str(window))
        b.append(("p", f"Decision D2: churn = {label(d, 'D2')}."
                       + (f" At 1 March 2011 that labels {pct(share)} of active accounts as churners." if share is not None else "")
                       + " Other windows: " + ", ".join(f"{w} days {pct(s)}" for w, s in lab.get("churn_share", {}).items()) + "."))
        rows = [["Rule: no purchase in the last 60 days", f"Precision {churn['rule']['precision']:.2f}, recall {churn['rule']['recall']:.2f}"],
                ["Score: days since last purchase", f"AUC {churn['auc_recency_score']:.2f}"],
                ["Gradient-boosted classifier", f"AUC {churn['auc_test']:.2f} on the test month ({churn['auc_train']:.2f} on training months)"]]
        if leak:
            rows.append(["Same model plus a feature that sees the future",
                         f"AUC {leak['test_auc_with_leaky_feature']:.2f}. Decision D3: {label(d, 'D3')}"])
        b.append(("table", ["Approach", "Result on the test month"], rows))
        b.append(("table", ["Threshold", "Accounts flagged", "Precision", "Recall"],
                  [[t, f"{v['flagged']:,}", f"{v['precision']:.2f}", f"{v['recall']:.2f}"] for t, v in churn["thresholds"].items()]))

    # 6. Call list
    if top:
        b.append(("h1", f"6. From model to action: the {k}-call list"))
        b.append(("p", f"Decision D4: {label(d, 'D4')}. Three ways to choose the {k}:"))
        b.append(("table", ["Ranking", f"Churners in the {k}", "Precision", "Recent revenue of those churners", "Share of all churners' recent revenue"],
                  [[RANK_NAMES[h] + ("  (chosen)" if h == chosen else ""), str(v["churners_in_list"]), pct(v["precision_at_k"]),
                    gbp(v["churner_recent_revenue_in_list"]), pct(v["share_of_all_churner_recent_revenue"])] for h, v in top.items()]))
        if ch:
            b.append(("p", f"Decision D5: call {LABELS['D5'].get(chosen)}. It puts {gbp(ch['churner_recent_revenue_in_list'])} of churners' recent "
                           f"revenue ({pct(ch['share_of_all_churner_recent_revenue'])}) in front of Customer Success, against "
                           f"{pct(prob.get('share_of_all_churner_recent_revenue', 0))} for the most-likely list."))
        s = calls.get("slices", {})
        if s:
            b.append(("table", ["Segment", "AUC", "Accounts"],
                      [[n, f"{s[key]['auc']:.2f}", f"{s[key]['accounts']:,}"] for key, n in
                       [("uk", "UK"), ("other_countries", "Other countries"), ("small_accounts", "Small accounts"), ("large_accounts", "Large accounts")]]))
            if s["small_accounts"]["auc"] < 0.65:
                b.append(("p", "The model is weak on small accounts. A fair policy: the model for large accounts, the simple rule or an automated email for small ones."))

    # 7. Regression
    if rev:
        b.append(("h1", "7. Regression: next quarter's revenue"))
        b.append(("table", ["Forecast", "Total", "Error on the total", "Error per account (MAE)"], [
            ["Gradient-boosted model", gbp(rev["model_total"]), pct(rev["model_total_error"], True), gbp(rev["mae_model"])],
            ["Baseline: repeat last 90 days", gbp(rev["baseline_total"]), pct(rev["baseline_total_error"], True), gbp(rev["mae_baseline"])],
            ["Predict zero", "£0", "−100%", gbp(rev["mae_zero"])],
        ]))
        mae_w = "model" if rev["mae_model"] < rev["mae_baseline"] else "baseline"
        tot_w = "model" if abs(rev["model_total_error"]) < abs(rev["baseline_total_error"]) else "baseline"
        b.append(("p", f"Actual revenue: {gbp(rev['actual_total'])}. Per-account error picks the {mae_w}; error on the total picks the {tot_w}. "
                       f"{pct(rev['share_accounts_zero_actual'])} of accounts buy nothing in the quarter. "
                       f"Decision D6: {label(d, 'D6')}, so finance uses the {source}."))

    # 8. Production
    if months:
        b.append(("h1", "8. Production: six months without retraining"))
        if (REPORTS / "monitoring.png").exists():
            b.append(("img", REPORTS / "monitoring.png", "Churn model and revenue forecasts, April to September 2011"))
        b.append(("table", ["Cut-off", "Churn rate", "Churn AUC", "Revenue model, total error", "Baseline, total error"],
                  [[m["cutoff"], pct(m["churn_rate"]), f"{m['churn_auc']:.2f}", pct(m["revenue_error_model"], True),
                    pct(m["revenue_error_baseline"], True)] for m in months]))
        over = sum(abs(m["revenue_error_model"]) > pass_mark for m in months)
        b.append(("p", f"The revenue model missed the ±{pass_mark:.0%} bar in {over} of {len(months)} months. Decision D7: {label(d, 'D7')}."))

    # 9. Decision log
    b.append(("h1", "9. Decision log"))
    rows = []
    for key in ("D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"):
        e = d.get(key, {})
        rows.append([key, e.get("question", ""), label(d, key), e.get("rationale", ""), e.get("decided_by", ""), obj.get(key, "")])
    b.append(("table", ["#", "Question", "Decision", "Why", "Decided by", "Strongest objection"], rows))

    # 10. Impact
    if ch:
        total = ch["churner_recent_revenue_in_list"] / ch["share_of_all_churner_recent_revenue"] if ch["share_of_all_churner_recent_revenue"] else 0
        b.append(("h1", "10. Business impact and how to prove it"))
        b.append(("bullets", [
            f"Each month Customer Success calls {k} accounts holding {pct(ch['share_of_all_churner_recent_revenue'])} of the recent revenue of "
            f"accounts about to leave: {gbp(ch['churner_recent_revenue_in_list'])} of about {gbp(total)} in the test quarter.",
            "Revenue covered is not revenue saved: saved = covered x the share of called churners a call keeps. That save rate is unknown.",
            f"To measure it: for three months, call {k} top-ranked accounts and hold out a comparable group that is not called.",
        ]))

    # Appendix: diagrams
    b.append(("h1", "Appendix: how the system works"))
    for name, cap in (("tech-architecture", "Tech architecture: scripts, what they read and write, where decisions and gates sit"),
                      ("data-flow", "Data flow: from a raw line item to the call list and the finance forecast")):
        p = ROOT / "docs" / "img" / f"{name}.png"
        if p.exists():
            b.append(("img", p, cap))
        else:
            b.append(("p", f"{cap}: see docs/architecture.md (run tools/render_diagrams.py to add the picture here)."))
    b.append(("p", "Models: scikit-learn HistGradientBoosting, seed 42, 10 features per account. Every product decision is read from "
                   "decisions/product.toml by the code, and the build graph would not proceed until each was recorded."))
    return b


# ---------- renderers ----------
def to_markdown(blocks: list[tuple]) -> str:
    out = []
    for blk in blocks:
        kind = blk[0]
        if kind == "title":
            out.append(f"# {blk[1]}")
        elif kind == "h1":
            out.append(f"## {blk[1]}")
        elif kind == "note":
            out.append(f"*{blk[1]}*")
        elif kind == "lead":
            out.append(f"**{blk[1]}**")
        elif kind == "p":
            out.append(blk[1])
        elif kind == "bullets":
            out.append("\n".join(f"- {x}" for x in blk[1]))
        elif kind == "table":
            head, rows = blk[1], blk[2]
            esc = lambda s: str(s).replace("|", "/")  # noqa: E731
            out.append("\n".join(["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |",
                                  *["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]]))
        elif kind == "img":
            out.append(f"![{blk[2]}]({Path(blk[1]).relative_to(ROOT).as_posix()})")
    return "\n\n".join(out) + "\n"


def to_docx(blocks: list[tuple], path: Path) -> None:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(0.9))
    width = sec.page_width - sec.left_margin - sec.right_margin
    base = doc.styles["Normal"]
    base.font.name, base.font.size = "Arial", Pt(10.5)
    accent = RGBColor(0x1F, 0x4E, 0x79)
    for name, size in (("Title", 22), ("Heading 1", 15)):
        st = doc.styles[name]
        st.font.name, st.font.size, st.font.bold, st.font.color.rgb = "Arial", Pt(size), True, accent

    def shade(cell, fill: str) -> None:
        tcpr = cell._tc.get_or_add_tcPr()
        el = OxmlElement("w:shd")
        el.set(qn("w:val"), "clear")
        el.set(qn("w:color"), "auto")
        el.set(qn("w:fill"), fill)
        tcpr.append(el)

    for blk in blocks:
        kind = blk[0]
        if kind == "title":
            doc.add_paragraph(blk[1], style="Title")
        elif kind == "h1":
            doc.add_heading(blk[1], level=1)
        elif kind == "note":
            r = doc.add_paragraph().add_run(blk[1])
            r.italic, r.font.color.rgb = True, RGBColor(0x59, 0x59, 0x59)
        elif kind == "lead":
            doc.add_paragraph().add_run(blk[1]).bold = True
        elif kind == "p":
            doc.add_paragraph(blk[1])
        elif kind == "bullets":
            for x in blk[1]:
                doc.add_paragraph(x, style="List Bullet")
        elif kind == "table":
            head, rows = blk[1], blk[2]
            t = doc.add_table(rows=1, cols=len(head))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, h in enumerate(head):
                c = t.rows[0].cells[i]
                c.text = ""
                run = c.paragraphs[0].add_run(h)
                run.bold, run.font.size = True, Pt(9.5)
                shade(c, "DCE6F1")
            for r in rows:
                cells = t.add_row().cells
                for i, v in enumerate(r):
                    cells[i].text = ""
                    cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(9.5)
            doc.add_paragraph()
        elif kind == "img":
            doc.add_picture(str(blk[1]), width=width)
            cap = doc.add_paragraph().add_run(blk[2])
            cap.italic, cap.font.size = True, Pt(9)
    doc.save(path)


def main() -> None:
    blocks = build()
    REPORTS.mkdir(exist_ok=True)
    OUT_MD.write_text(to_markdown(blocks))
    to_docx(blocks, OUT_DOCX)
    print(f"Case study written: {OUT_DOCX.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)} ({len(blocks)} blocks)")


if __name__ == "__main__":
    main()
