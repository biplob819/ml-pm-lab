"""N5.1: revenue regressor against the repeat-last-90-days baseline."""

import json

from config import REPORTS_DIR
from revenue import finance_source, total_error


def test_total_error_sign():
    assert total_error(90, 100) == -0.1
    assert total_error(133, 100) == 0.33


def test_finance_source_rule():
    assert finance_source(-0.05, 0.30, 0.15) == "model"
    assert finance_source(-0.31, 0.12, 0.15) == "baseline"
    assert finance_source(-0.31, 0.24, 0.15) == "none"


def test_the_metric_decides_which_model_wins():
    r = json.loads((REPORTS_DIR / "revenue.json").read_text())
    assert r["mae_model"] < r["mae_baseline"] < r["mae_zero"]
    assert abs(r["baseline_total_error"]) < abs(r["model_total_error"])
    assert r["model_total_error"] < 0, "the log-target model under-forecasts the total"


def test_most_accounts_buy_nothing():
    r = json.loads((REPORTS_DIR / "revenue.json").read_text())
    assert r["share_accounts_zero_actual"] > 0.5
