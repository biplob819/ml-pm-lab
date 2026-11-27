"""Shared settings: paths, the random seed, and the product decisions.

Product decisions live in decisions/product.toml. The PM (with the class) sets them;
the code reads them. A decision left as "TBD" stops the scripts that depend on it.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
MODELS_DIR = ROOT / "models"
DECISIONS_FILE = ROOT / "decisions" / "product.toml"

SEED = 42
RAW_CSV = RAW_DIR / "retail.csv"
TRAIN_TABLE = PROCESSED_DIR / "train.csv"
TEST_TABLE = PROCESSED_DIR / "test.csv"

UNDECIDED = "TBD"


class DecisionPending(RuntimeError):
    """Raised when a script needs a product decision that has not been made yet."""


def load_decisions(path: Path = DECISIONS_FILE) -> dict:
    with path.open("rb") as f:
        return tomllib.load(f)


def decision(node: str, key: str = "choice", path: Path = DECISIONS_FILE):
    """Return one decided value, or stop with a message naming the open decision."""
    data = load_decisions(path)
    entry = data.get(node, {})
    value = entry.get(key, UNDECIDED)
    if value == UNDECIDED or value == "":
        raise DecisionPending(
            f"Product decision {node}.{key} is not made yet. "
            f"Question: {entry.get('question', '?')} Record it in decisions/product.toml."
        )
    return value
