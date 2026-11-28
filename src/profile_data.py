"""Profile the raw data so the class can see its shape before deciding anything.

Writes reports/profile.json.
"""

from __future__ import annotations

import json

import pandas as pd

from config import REPORTS_DIR
from data import read_raw


def profile(raw: pd.DataFrame) -> dict:
    invoices = raw["Invoice"].astype(str)
    dates = pd.to_datetime(raw["InvoiceDate"])
    return {
        "rows": int(len(raw)),
        "invoices": int(invoices.nunique()),
        "customers": int(raw["Customer ID"].nunique()),
        "share_missing_customer_id": round(float(raw["Customer ID"].isna().mean()), 4),
        "share_cancelled_rows": round(float(invoices.str.startswith("C").mean()), 4),
        "date_min": dates.min().date().isoformat(),
        "date_max": dates.max().date().isoformat(),
        "countries": int(raw["Country"].nunique()),
        "top_countries": {k: int(v) for k, v in raw["Country"].value_counts().head(5).items()},
    }


def main() -> None:
    p = profile(read_raw())
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / "profile.json").write_text(json.dumps(p, indent=2) + "\n")
    print(f"rows {p['rows']:,} · invoices {p['invoices']:,} · customers {p['customers']:,} · {p['date_min']} to {p['date_max']}")
    missing, cancelled = p["share_missing_customer_id"], p["share_cancelled_rows"]
    print(f"missing customer ID {missing:.1%} · cancelled rows {cancelled:.1%} · countries {p['countries']}")


if __name__ == "__main__":
    main()
