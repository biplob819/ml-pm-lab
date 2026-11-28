"""Feature and target tables, one row per active account per cut-off.

Features use only transactions strictly before the cut-off; targets use only what
happens from the cut-off on. Training cut-offs are monthly Mar-Nov 2010; the test
cut-off is 1 Mar 2011, after every training label has ended. The churn window is D2.
"""

from __future__ import annotations

import pandas as pd

from config import PROCESSED_DIR, TEST_TABLE, TRAIN_TABLE, decision
from data import clean, purchases, read_raw
from labels import active_accounts

TRAIN_CUTOFFS = list(pd.date_range("2010-03-01", "2010-11-01", freq="MS"))
TEST_CUTOFF = pd.Timestamp("2011-03-01")
REVENUE_DAYS = 90
FEATURES = [
    "recency_days",
    "tenure_days",
    "n_orders",
    "orders_90d",
    "total_revenue",
    "revenue_90d",
    "avg_order_value",
    "n_products",
    "n_returns",
    "is_uk",
]


def snapshot(tx: pd.DataFrame, cutoff: pd.Timestamp, churn_days: int) -> pd.DataFrame:
    past = tx[tx["date"] < cutoff]
    buys = purchases(past)
    active = active_accounts(purchases(tx), cutoff)
    buys = buys[buys["customer"].isin(active)]
    recent = buys[buys["date"] >= cutoff - pd.Timedelta(days=90)]
    g = buys.groupby("customer")
    f = pd.DataFrame(index=active)
    f.index.name = "customer"
    f["recency_days"] = (cutoff - g["date"].max()).dt.days
    f["tenure_days"] = (cutoff - g["date"].min()).dt.days
    f["n_orders"] = g["Invoice"].nunique()
    f["orders_90d"] = recent.groupby("customer")["Invoice"].nunique()
    f["total_revenue"] = g["revenue"].sum()
    f["revenue_90d"] = recent.groupby("customer")["revenue"].sum()
    f["avg_order_value"] = f["total_revenue"] / f["n_orders"]
    f["n_products"] = g["StockCode"].nunique()
    cancels = past[past["is_cancel"] & past["customer"].isin(active)]
    f["n_returns"] = cancels.groupby("customer")["Invoice"].nunique()
    f["is_uk"] = (g["Country"].agg(lambda s: s.mode().iloc[0]) == "United Kingdom").astype(int)

    future = purchases(tx[tx["date"] >= cutoff])
    rev = future[future["date"] < cutoff + pd.Timedelta(days=REVENUE_DAYS)]
    f["revenue_next_90d"] = rev.groupby("customer")["revenue"].sum()
    back = future[future["date"] < cutoff + pd.Timedelta(days=churn_days)]["customer"].unique()
    f["churn"] = (~f.index.isin(back)).astype(int)

    f = f.fillna(0).reset_index()
    f.insert(1, "cutoff", cutoff.date().isoformat())
    for c in ("recency_days", "tenure_days", "n_orders", "orders_90d", "n_products", "n_returns"):
        f[c] = f[c].astype(int)
    return f[["customer", "cutoff", *FEATURES, "revenue_next_90d", "churn"]]


def build_tables(tx: pd.DataFrame, churn_days: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    if max(TRAIN_CUTOFFS) + pd.Timedelta(days=max(churn_days, REVENUE_DAYS)) >= TEST_CUTOFF:
        raise ValueError(f"a {churn_days}-day window makes training labels overlap the test cut-off")
    train = pd.concat([snapshot(tx, c, churn_days) for c in TRAIN_CUTOFFS], ignore_index=True)
    return train, snapshot(tx, TEST_CUTOFF, churn_days)


def main() -> None:
    churn_days = int(decision("D2"))
    train, test = build_tables(clean(read_raw()), churn_days)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    train.to_csv(TRAIN_TABLE, index=False)
    test.to_csv(TEST_TABLE, index=False)
    print(f"churn window {churn_days}d (D2) · {len(FEATURES)} features")
    print(f"train {len(train):,} rows over {len(TRAIN_CUTOFFS)} cut-offs, churn {train['churn'].mean():.1%}")
    print(f"test  {len(test):,} accounts at {TEST_CUTOFF.date()}, churn {test['churn'].mean():.1%}")


if __name__ == "__main__":
    main()
