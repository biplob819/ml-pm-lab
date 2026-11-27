"""N4.1: churn classifier against two baselines."""

import json

from config import REPORTS_DIR


def test_churn_model_beats_both_baselines():
    r = json.loads((REPORTS_DIR / "churn.json").read_text())
    assert r["auc_test"] > r["auc_recency_score"]
    assert r["auc_test"] > 0.5
    assert r["auc_train"] >= r["auc_test"]
    assert r["test_churners"] < r["test_accounts"]
    # Against the 60-day rule: at a comparable list size the model is more precise.
    assert r["thresholds"]["0.5"]["precision"] > r["rule"]["precision"]
