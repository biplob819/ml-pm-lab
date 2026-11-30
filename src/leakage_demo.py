"""One more feature: an order count per account, taken over the whole dataset.

It looks like a harmless loyalty signal and lifts the test AUC sharply. It counts
orders placed after the cut-off, so it carries the answer into the features. This
script shows the jump and never saves the feature to the tables. Writes reports/leakage.json.
"""

from __future__ import annotations

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from common import load_tables, r, save_json
from config import SEED
from data import clean, purchases, read_raw
from features import FEATURES

LEAKY = "n_orders_all_time"


def leaky_counts(tx: pd.DataFrame) -> pd.Series:
    """Orders per account over the whole file, including orders after any cut-off."""
    return purchases(tx).groupby("customer")["Invoice"].nunique()


def test_auc(train: pd.DataFrame, test: pd.DataFrame, cols: list[str]) -> float:
    model = HistGradientBoostingClassifier(random_state=SEED).fit(train[cols], train["churn"])
    return roc_auc_score(test["churn"], model.predict_proba(test[cols])[:, 1])


def main() -> None:
    train, test = load_tables()
    counts = leaky_counts(clean(read_raw()))
    train[LEAKY] = train["customer"].map(counts).fillna(0)
    test[LEAKY] = test["customer"].map(counts).fillna(0)
    clean_auc, leaky_auc = test_auc(train, test, FEATURES), test_auc(train, test, [*FEATURES, LEAKY])
    save_json("leakage.json", {"feature": LEAKY, "test_auc_clean": r(clean_auc), "test_auc_with_leaky_feature": r(leaky_auc),
                               "jump": r(leaky_auc - clean_auc), "saved_to_tables": False})
    print(f"test AUC with the {len(FEATURES)} features: {clean_auc:.3f}")
    print(f"test AUC plus {LEAKY}: {leaky_auc:.3f} (+{leaky_auc - clean_auc:.3f}); feature not saved")


if __name__ == "__main__":
    main()
