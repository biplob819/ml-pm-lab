"""Download UCI Online Retail II (CC BY 4.0) once and cache it as data/raw/retail.csv.

The source workbook has two sheets (2009-2010 and 2010-2011) that overlap in December
2010. combine_sheets keeps each invoice once, from the first sheet it appears in (D-10).
"""

from __future__ import annotations

import hashlib
import io
import urllib.request
import zipfile

import pandas as pd

from config import RAW_CSV, RAW_DIR

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"


def combine_sheets(sheets: list[pd.DataFrame]) -> pd.DataFrame:
    """Stack the sheets in order, dropping any invoice already seen in an earlier sheet."""
    seen: set[str] = set()
    kept = []
    for sheet in sheets:
        invoices = sheet["Invoice"].astype(str)
        kept.append(sheet[~invoices.isin(seen)])
        seen.update(invoices)
    return pd.concat(kept, ignore_index=True)


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download() -> None:
    if RAW_CSV.exists():
        print(f"cached: {RAW_CSV.relative_to(RAW_CSV.parents[2])}")
    else:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        print(f"downloading {URL}")
        with urllib.request.urlopen(URL, timeout=300) as r:
            archive = zipfile.ZipFile(io.BytesIO(r.read()))
        xlsx = next(n for n in archive.namelist() if n.endswith(".xlsx"))
        book = pd.read_excel(io.BytesIO(archive.read(xlsx)), sheet_name=None, dtype={"Invoice": str, "StockCode": str})
        combine_sheets(list(book.values())).to_csv(RAW_CSV, index=False)
    print(f"sha256: {sha256(RAW_CSV)}")


if __name__ == "__main__":
    download()
