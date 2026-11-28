"""Small helpers shared by the model scripts."""

from __future__ import annotations

import json

import pandas as pd

from config import REPORTS_DIR, TEST_TABLE, TRAIN_TABLE


def load_tables() -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.read_csv(TRAIN_TABLE), pd.read_csv(TEST_TABLE)


def save_json(name: str, obj: dict) -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    (REPORTS_DIR / name).write_text(json.dumps(obj, indent=2) + "\n")


def r(x, n: int = 4) -> float:
    return round(float(x), n)
