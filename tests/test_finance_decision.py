"""D6.1: after the vote, the finance forecast follows the metric and pass mark the class chose."""

import json

from config import REPORTS_DIR, decision
from revenue import finance_source


def test_finance_forecast_follows_d6():
    f = json.loads((REPORTS_DIR / "finance_forecast.json").read_text())
    assert f["metric_D6"] == decision("D6"), "rerun src/revenue.py after recording D6"
    assert f["pass_mark_D6"] == float(decision("D6", "pass_mark"))
    if f["metric_D6"] == "total_error":
        assert f["source"] == finance_source(f["model_total_error"], f["baseline_total_error"], f["pass_mark_D6"])
