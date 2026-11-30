"""N4.2: three rankings of the 200-call list, and slices."""

import json

import pandas as pd

from call_list import rank, top_k_report
from config import REPORTS_DIR, decision


def _scored():
    return pd.DataFrame(
        {
            "customer": [1, 2, 3, 4],
            "p_churn": [0.9, 0.8, 0.4, 0.2],
            "revenue_90d": [10.0, 20.0, 1000.0, 50.0],
            "recency_days": [100, 70, 30, 5],
            "churn": [1, 0, 1, 0],
        }
    )


def test_rankings_order_accounts():
    df = _scored()
    assert rank(df, "probability")["customer"].tolist() == [1, 2, 3, 4]
    # p x revenue: 9, 16, 400, 10
    assert rank(df, "revenue_at_risk")["customer"].tolist() == [3, 2, 4, 1]
    assert rank(df, "rule_then_revenue")["customer"].tolist() == [2, 1, 3, 4]


def test_top_k_report_math():
    r = top_k_report(_scored(), "revenue_at_risk", k=2)
    assert r["churners_in_list"] == 1
    assert r["precision_at_k"] == 0.5
    assert r["recall"] == 0.5
    assert r["churner_recent_revenue_in_list"] == 1000.0
    assert r["share_of_all_churner_recent_revenue"] == round(1000 / 1010, 4)


def test_call_list_compares_three_rankings():
    r = json.loads((REPORTS_DIR / "call_list.json").read_text())
    assert r["k"] == int(decision("D0", "calls_per_month"))
    assert set(r["top_k"]) == {"probability", "revenue_at_risk", "rule_then_revenue"}
    top = r["top_k"]
    assert top["probability"]["precision_at_k"] > top["revenue_at_risk"]["precision_at_k"]
    assert top["revenue_at_risk"]["share_of_all_churner_recent_revenue"] > top["probability"]["share_of_all_churner_recent_revenue"]


def test_slices_reported():
    s = json.loads((REPORTS_DIR / "call_list.json").read_text())["slices"]
    assert set(s) == {"uk", "other_countries", "small_accounts", "large_accounts"}
    assert s["uk"]["accounts"] + s["other_countries"]["accounts"] > 3000
