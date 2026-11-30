"""D5.1: after the vote, the call list is written with the chosen ranking and capacity."""

import json

import pandas as pd

from call_list import CALL_LIST
from config import REPORTS_DIR, decision


def test_call_list_follows_d0_and_d5():
    r = json.loads((REPORTS_DIR / "call_list.json").read_text())
    assert r["ranking_D5"] == decision("D5"), "rerun src/call_list.py after recording D5"
    calls = pd.read_csv(CALL_LIST)
    assert len(calls) == int(decision("D0", "calls_per_month"))
    assert calls["customer"].is_unique
