"""N1.1: download and profile; D1 applied in cleaning."""

import json

import pandas as pd
import pytest

from config import REPORTS_DIR
from data import clean, purchases
from download import combine_sheets
from profile_data import profile


def _raw():
    return pd.DataFrame(
        {
            "Invoice": ["1", "C2", "3", "4"],
            "StockCode": ["A", "A", "B", "C"],
            "Description": ["x"] * 4,
            "Quantity": [2, -1, 1, 3],
            "InvoiceDate": pd.to_datetime(["2010-01-01", "2010-01-02", "2010-02-01", "2010-03-01"]),
            "Price": [5.0, 5.0, 0.0, 2.0],
            "Customer ID": [12345.0, 12345.0, None, 777.0],
            "Country": ["United Kingdom", "United Kingdom", "France", "Germany"],
        }
    )


def test_profile_counts_missing_ids_and_cancellations():
    p = profile(_raw())
    assert p["rows"] == 4
    assert p["customers"] == 2
    assert p["share_missing_customer_id"] == 0.25
    assert p["share_cancelled_rows"] == 0.25
    assert p["date_min"] == "2010-01-01" and p["date_max"] == "2010-03-01"


def test_clean_drops_missing_ids_and_flags_cancellations():
    df = clean(_raw(), missing_ids="drop")
    assert df["customer"].tolist() == [12345, 12345, 777]
    assert df["is_cancel"].tolist() == [False, True, False]
    assert df["revenue"].tolist() == [10.0, -5.0, 6.0]
    assert len(purchases(df)) == 2


def test_clean_refuses_unsupported_missing_id_choice():
    with pytest.raises(ValueError, match="only 'drop'"):
        clean(_raw(), missing_ids="fill_with_guess")


def test_profile_report_matches_source_shape():
    p = json.loads((REPORTS_DIR / "profile.json").read_text())
    assert p["rows"] == 1_044_848, "overlapping December 2010 invoices must be kept once"
    assert p["customers"] == 5_942
    assert 0.22 < p["share_missing_customer_id"] < 0.24


def test_overlapping_sheets_keep_each_invoice_once():
    s1 = pd.DataFrame({"Invoice": ["1", "2"], "Quantity": [1, 1]})
    s2 = pd.DataFrame({"Invoice": ["2", "3"], "Quantity": [1, 1]})
    assert combine_sheets([s1, s2])["Invoice"].tolist() == ["1", "2", "3"]
