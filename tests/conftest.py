import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def _row(customer, invoice, date, qty=1, price=10.0, country="United Kingdom", stock="A"):
    return {
        "customer": customer,
        "Invoice": invoice,
        "StockCode": stock,
        "date": pd.Timestamp(date),
        "Quantity": qty,
        "Price": price,
        "revenue": qty * price,
        "Country": country,
        "is_cancel": str(invoice).startswith("C"),
    }


@pytest.fixture
def row():
    return _row


@pytest.fixture
def tx():
    """Three accounts around a 1 March 2011 cut-off.

    1: buys before and after the cut-off (retained), one return before.
    2: buys before only (churns).
    3: last purchase 200 days before (not active).
    """
    rows = [
        _row(1, "100", "2011-01-10", qty=2, price=50.0, stock="A"),
        _row(1, "101", "2011-02-20", qty=1, price=30.0, stock="B"),
        _row(1, "C102", "2011-02-21", qty=-1, price=30.0, stock="B"),
        _row(1, "103", "2011-03-15", qty=4, price=25.0, stock="A"),
        _row(2, "200", "2010-10-01", qty=1, price=500.0, country="France"),
        _row(3, "300", "2010-08-10", qty=1, price=20.0),
        _row(3, "301", "2011-04-01", qty=1, price=20.0),
    ]
    return pd.DataFrame(rows)
