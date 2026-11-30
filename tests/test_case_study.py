"""N8.1: the case study is generated from the class's decisions and the live results."""

import tomllib

from config import DECISIONS_FILE, REPORTS_DIR, ROOT

MD = REPORTS_DIR / "case_study.md"


def test_case_study_reflects_every_decision():
    text = MD.read_text()
    d = tomllib.loads(DECISIONS_FILE.read_text())
    for k in ("D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"):
        assert d[k]["rationale"][:40] in text, f"{k}'s rationale is missing from the case study"
    assert f"No purchase in {d['D2']['choice']} days" in text


def test_case_study_carries_the_live_numbers_and_pictures():
    import json

    text = MD.read_text()
    churn = json.loads((REPORTS_DIR / "churn.json").read_text())
    assert f"AUC {churn['auc_test']:.2f}" in text
    assert "## 10. Business impact" in text and "## 9. Decision log" in text
    assert "## 4. How we trained" in text and "never at random" in text
    assert "reports/monitoring.png" in text
    assert (REPORTS_DIR / "case_study.docx").stat().st_size > 50_000
    for name in ("tech-architecture", "data-flow"):
        if (ROOT / "docs" / "img" / f"{name}.png").exists():
            assert f"docs/img/{name}.png" in text
