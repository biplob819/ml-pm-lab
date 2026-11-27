"""N4.1: raising the threshold buys precision with recall."""

import json

from config import REPORTS_DIR


def test_thresholds_trade_precision_for_recall():
    t = json.loads((REPORTS_DIR / "churn.json").read_text())["thresholds"]
    rows = [t[k] for k in ("0.3", "0.5", "0.7")]
    assert [x["precision"] for x in rows] == sorted(x["precision"] for x in rows)
    assert [x["recall"] for x in rows] == sorted((x["recall"] for x in rows), reverse=True)
    assert [x["flagged"] for x in rows] == sorted((x["flagged"] for x in rows), reverse=True)
