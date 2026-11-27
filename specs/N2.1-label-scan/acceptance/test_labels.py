"""N2.1: churn share by window (input to D2)."""

import json

import pandas as pd

from config import REPORTS_DIR
from labels import churn_by_window


def test_churn_share_by_window(tx):
    r = churn_by_window(tx, pd.Timestamp("2011-03-01"), windows=(10, 30))
    # Active: accounts 1 and 2 (account 3 last bought 203 days before).
    assert r["active_accounts"] == 2
    # Account 1 buys on 15 March: inside 30 days, outside 10 days.
    assert r["churn_share"] == {"10": 1.0, "30": 0.5}


def test_label_report_shape():
    r = json.loads((REPORTS_DIR / "labels.json").read_text())
    shares = [r["churn_share"][w] for w in ("30", "60", "90", "180")]
    assert shares == sorted(shares, reverse=True), "longer windows must give lower churn"
    assert r["active_accounts"] > 3000
