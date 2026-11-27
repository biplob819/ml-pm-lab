"""Decision nodes D0.1-D7.1: each product decision is made, explained, and one the code supports.

A decision is due once its node is building or green in docs/graph/catalog.tsv. A due
decision left as "TBD" fails its test, so its node cannot go green and every build
node that depends on it gets NO-GO from node_start.py. A decision that is not due yet
may be TBD, but if it has a value, that value must still be valid.
"""

import csv

import pytest

from config import ROOT, UNDECIDED, DecisionPending, decision, load_decisions


def _due(node: str) -> bool:
    with (ROOT / "docs" / "graph" / "catalog.tsv").open() as f:
        statuses = {r["status"] for r in csv.DictReader(f, delimiter="\t") if r["node"] == f"{node}.1"}
    return bool(statuses & {"building", "green"})

ALLOWED = {
    "D0": {"rule_baseline_first", "churn_model", "revenue_model", "both"},
    "D1": {"drop"},
    "D2": {30, 60, 90, 180},
    "D3": {"reject_leaky_feature"},
    "D4": {"precision_at_200", "recall", "both", "neither"},
    "D5": {"probability", "revenue_at_risk", "rule_then_revenue"},
    "D6": {"total_error", "mae", "both"},
    "D7": {
        "keep_both",
        "retrain_both",
        "keep_churn_switch_revenue_to_baseline_and_retrain",
        "turn_off",
    },
}


def _check(node) -> bool:
    """Return True when the decision is made (and valid); False when it is open and not yet due."""
    entry = load_decisions()[node]
    if entry["choice"] == UNDECIDED:
        assert not _due(node), f"{node} is due and still open: {entry['question']} Vote, then record it."
        return False
    assert entry["choice"] in ALLOWED[node], f"{node}={entry['choice']!r} is not an option the build supports"
    assert len(entry.get("rationale", "")) >= 20, f"{node} needs a written rationale"
    assert entry.get("decided_by"), f"{node} needs decided_by"
    return True


def test_d0_build_order_and_capacity_decided():
    if _check("D0"):
        assert int(decision("D0", "calls_per_month")) > 0
        assert decision("D0", "success_measure")


def test_d1_missing_ids_decided():
    _check("D1")


def test_d2_churn_window_decided():
    _check("D2")


def test_d3_leakage_verdict_decided():
    _check("D3")


def test_d4_churn_metric_decided():
    _check("D4")


def test_d5_call_list_decided():
    _check("D5")


def test_d6_finance_metric_decided():
    if _check("D6"):
        assert 0 < float(decision("D6", "pass_mark")) < 1


def test_d7_monitoring_response_decided():
    if _check("D7"):
        assert 0 < float(decision("D7", "alert_total_error")) < 1


def test_open_decision_stops_the_build(tmp_path):
    f = tmp_path / "product.toml"
    f.write_text('[D2]\nquestion = "Which window?"\nchoice = "TBD"\n')
    with pytest.raises(DecisionPending, match="D2.choice is not made yet"):
        decision("D2", path=f)
