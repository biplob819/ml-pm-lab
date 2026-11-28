"""Churn-window scan: how the churn share moves with the window (the evidence for D2).

An account is active on a cut-off date if it bought in the ACTIVE_DAYS before it. It
churns under a window of w days if it buys nothing from the cut-off to cut-off + w.
Cleaning applies D1 from decisions/product.toml. Writes reports/labels.json.
"""

from __future__ import annotations

import json

import pandas as pd

from config import REPORTS_DIR
from data import clean, purchases, read_raw

ACTIVE_DAYS = 180
SCAN_CUTOFF = pd.Timestamp("2011-03-01")
WINDOWS = (30, 60, 90, 180)


def active_accounts(buys: pd.DataFrame, cutoff: pd.Timestamp) -> pd.Index:
    past = buys[(buys["date"] < cutoff) & (buys["date"] >= cutoff - pd.Timedelta(days=ACTIVE_DAYS))]
    return pd.Index(sorted(past["customer"].unique()))


def churn_by_window(tx: pd.DataFrame, cutoff: pd.Timestamp, windows=WINDOWS) -> dict:
    buys = purchases(tx)
    active = active_accounts(buys, cutoff)
    shares, churned = {}, {}
    for w in windows:
        future = buys[(buys["date"] >= cutoff) & (buys["date"] < cutoff + pd.Timedelta(days=w))]
        lost = ~active.isin(future["customer"].unique())
        shares[str(w)] = round(float(lost.mean()), 4)
        churned[str(w)] = int(lost.sum())
    return {"cutoff": cutoff.date().isoformat(), "active_days": ACTIVE_DAYS, "active_accounts": int(len(active)),
            "churn_share": shares, "churned_accounts": churned}


def main() -> None:
    r = churn_by_window(clean(read_raw()), SCAN_CUTOFF)
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "labels.json").write_text(json.dumps(r, indent=2) + "\n")
    print(f"cut-off {r['cutoff']} · active accounts (bought in last {ACTIVE_DAYS} days) {r['active_accounts']:,}")
    print("churn share by window: " + " · ".join(f"{w}d {s:.1%}" for w, s in r["churn_share"].items()))


if __name__ == "__main__":
    main()
