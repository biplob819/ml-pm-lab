"""N3.2: one more feature. Its effect on the score is shown, and it never reaches the saved feature tables."""

import json

import pandas as pd

from config import REPORTS_DIR, TEST_TABLE, TRAIN_TABLE
from features import FEATURES
from leakage_demo import LEAKY, leaky_counts


def test_leaky_feature_counts_future_orders(tx):
    counts = leaky_counts(tx)
    # Account 1 has 2 orders before the cut-off and 1 after: the leaky count says 3.
    assert counts.loc[1] == 3


def test_leaky_feature_never_in_feature_tables():
    assert LEAKY not in FEATURES
    for path in (TRAIN_TABLE, TEST_TABLE):
        assert LEAKY not in pd.read_csv(path, nrows=1).columns


def test_leakage_report_shows_the_jump():
    r = json.loads((REPORTS_DIR / "leakage.json").read_text())
    assert r["test_auc_with_leaky_feature"] - r["test_auc_clean"] > 0.08
