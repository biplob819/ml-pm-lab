"""Read the raw transactions and clean them into one row per invoice line.

Missing customer IDs are handled as product decision D1 says (decisions/product.toml).
"""

from __future__ import annotations

import pandas as pd

from config import RAW_CSV, decision

COLUMNS = ["customer", "Invoice", "StockCode", "date", "Quantity", "Price", "revenue", "Country", "is_cancel"]


def read_raw(path=RAW_CSV) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"Invoice": str, "StockCode": str}, parse_dates=["InvoiceDate"])


def clean(raw: pd.DataFrame, missing_ids: str | None = None) -> pd.DataFrame:
    """Apply the D1 missing-ID choice; add customer, date, revenue and the cancellation flag."""
    if missing_ids is None:
        missing_ids = decision("D1")
    if missing_ids != "drop":
        raise ValueError(f"missing_ids={missing_ids!r}: only 'drop' is supported by this build")
    df = raw[raw["Customer ID"].notna()].copy()
    df["customer"] = df["Customer ID"].astype(int)
    df["Invoice"] = df["Invoice"].astype(str)
    df["date"] = pd.to_datetime(df["InvoiceDate"])
    df["revenue"] = df["Quantity"] * df["Price"]
    df["is_cancel"] = df["Invoice"].str.startswith("C")
    return df[COLUMNS].reset_index(drop=True)


def purchases(df: pd.DataFrame) -> pd.DataFrame:
    """Real purchases only: no cancellations, no negative-quantity adjustments."""
    return df[~df["is_cancel"] & (df["Quantity"] > 0)]
