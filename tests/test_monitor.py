"""N6.1: production replay without retraining."""

import json

import numpy as np
import pandas as pd

from config import REPORTS_DIR, decision
from monitor import monitor_rows


class _Churn:
    def predict_proba(self, X):
        p = (X["recency_days"].to_numpy() / 365).clip(0, 1)
        return np.column_stack([1 - p, p])


class _Revenue:
    def predict(self, X):
        return np.log1p(X["revenue_90d"].to_numpy())


def test_monitor_rows_one_per_month(tx, row):
    extra = pd.DataFrame([row(4, "400", "2011-02-01"), row(4, "401", "2011-05-20")])
    rows = monitor_rows(pd.concat([tx, extra]), _Churn(), _Revenue(), 90, cutoffs=pd.to_datetime(["2011-03-01"]))
    assert len(rows) == 1
    assert rows[0]["accounts"] == 3
    assert set(rows[0]) >= {"churn_rate", "churn_auc", "revenue_error_model", "revenue_error_baseline"}


def test_monitoring_report_covers_six_months():
    r = json.loads((REPORTS_DIR / "monitoring.json").read_text())
    assert [m["cutoff"] for m in r["months"]] == [f"2011-{m:02d}-01" for m in range(4, 10)]
    assert r["pass_mark_D6"] == float(decision("D6", "pass_mark"))
    assert (REPORTS_DIR / "monitoring.png").stat().st_size > 10_000


def test_revenue_alert_fires_in_production():
    r = json.loads((REPORTS_DIR / "monitoring.json").read_text())
    alert = r["pass_mark_D6"]
    assert all(abs(m["revenue_error_model"]) > alert for m in r["months"])
    assert abs(r["months"][-1]["revenue_error_baseline"]) > alert, "the baseline also breaks in September"
    assert min(m["churn_auc"] for m in r["months"]) > 0.7
