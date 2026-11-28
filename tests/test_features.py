"""N3.1: features and time split. The safety proof: nothing after the cut-off leaks in."""

import pandas as pd

from config import TEST_TABLE, TRAIN_TABLE, decision
from features import FEATURES, TEST_CUTOFF, TRAIN_CUTOFFS, snapshot

CUT = pd.Timestamp("2011-03-01")


def test_snapshot_features_and_targets(tx):
    s = snapshot(tx, CUT, churn_days=90).set_index("customer")
    assert list(s.index) == [1, 2]
    a = s.loc[1]
    assert a["recency_days"] == 9
    assert a["n_orders"] == 2
    assert a["total_revenue"] == 130.0
    assert a["n_returns"] == 1
    assert a["is_uk"] == 1
    assert a["revenue_next_90d"] == 100.0
    assert a["churn"] == 0
    b = s.loc[2]
    assert b["revenue_90d"] == 0.0 and b["churn"] == 1 and b["is_uk"] == 0


def test_features_ignore_everything_after_cutoff(tx, row):
    before = snapshot(tx, CUT, 90)[["customer", *FEATURES]]
    future = pd.DataFrame(
        [
            row(1, "900", "2011-03-02", qty=100, price=99.0, stock="NEW", country="Germany"),
            row(1, "901", "2011-03-02", qty=100, price=99.0, stock="NEW2", country="Germany"),
            row(2, "902", "2011-03-01 00:00", qty=3, price=7.0, stock="NEW3", country="United Kingdom"),
            row(2, "903", "2011-03-01 23:59", qty=3, price=7.0, stock="NEW4", country="United Kingdom"),
            row(2, "C904", "2011-05-01", qty=-5),
        ]
    )
    after = snapshot(pd.concat([tx, future], ignore_index=True), CUT, 90)[["customer", *FEATURES]]
    pd.testing.assert_frame_equal(before, after)


def test_churn_label_follows_d2_window(tx):
    assert snapshot(tx, CUT, churn_days=10).set_index("customer").loc[1, "churn"] == 1
    assert snapshot(tx, CUT, churn_days=30).set_index("customer").loc[1, "churn"] == 0


def test_saved_tables_respect_time_split():
    train, test = pd.read_csv(TRAIN_TABLE), pd.read_csv(TEST_TABLE)
    assert set(train["cutoff"]) == {c.date().isoformat() for c in TRAIN_CUTOFFS}
    assert set(test["cutoff"]) == {TEST_CUTOFF.date().isoformat()}
    last_train_target_end = max(TRAIN_CUTOFFS) + pd.Timedelta(days=int(decision("D2")))
    assert last_train_target_end < TEST_CUTOFF, "training labels must end before the test cut-off"
    assert list(train.columns) == ["customer", "cutoff", *FEATURES, "revenue_next_90d", "churn"]
