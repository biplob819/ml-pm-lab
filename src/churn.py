"""Churn classifier against two baselines: the recency score and the 60-day rule (D0).

Trains on the time-split tables (seed 42), reports AUC on train and test, the rule's
precision and recall, and what thresholds 0.3/0.5/0.7 buy. Saves the model and the
scored test table for the call list. Writes reports/churn.json.
"""

from __future__ import annotations

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from common import load_tables, r, save_json
from config import MODELS_DIR, PROCESSED_DIR, SEED
from features import FEATURES

RULE_DAYS = 60
THRESHOLDS = (0.3, 0.5, 0.7)
CHURN_MODEL = MODELS_DIR / "churn.joblib"
SCORED_TEST = PROCESSED_DIR / "scored_test.csv"


def flag_stats(y: np.ndarray, flagged: np.ndarray) -> dict:
    hits = int((flagged & (y == 1)).sum())
    return {"flagged": int(flagged.sum()), "precision": r(hits / max(flagged.sum(), 1)), "recall": r(hits / max((y == 1).sum(), 1))}


def main() -> None:
    train, test = load_tables()
    model = HistGradientBoostingClassifier(random_state=SEED).fit(train[FEATURES], train["churn"])
    p_train = model.predict_proba(train[FEATURES])[:, 1]
    p_test = model.predict_proba(test[FEATURES])[:, 1]
    y = test["churn"].to_numpy()
    rule = flag_stats(y, test["recency_days"].to_numpy() > RULE_DAYS)
    report = {
        "test_accounts": int(len(test)),
        "test_churners": int(y.sum()),
        "auc_train": r(roc_auc_score(train["churn"], p_train)),
        "auc_test": r(roc_auc_score(y, p_test)),
        "auc_recency_score": r(roc_auc_score(y, test["recency_days"])),
        "rule": {"name": f"no order in {RULE_DAYS} days", **rule},
        "thresholds": {str(t): flag_stats(y, p_test >= t) for t in THRESHOLDS},
    }
    save_json("churn.json", report)
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(model, CHURN_MODEL)
    test.assign(p_churn=p_test).to_csv(SCORED_TEST, index=False)
    print(f"test AUC {report['auc_test']:.3f} (train {report['auc_train']:.3f}) · recency score {report['auc_recency_score']:.3f}")
    print(f"rule '{report['rule']['name']}': flags {rule['flagged']}, precision {rule['precision']:.2f}, recall {rule['recall']:.2f}")
    for t, s in report["thresholds"].items():
        print(f"threshold {t}: flags {s['flagged']}, precision {s['precision']:.2f}, recall {s['recall']:.2f}")


if __name__ == "__main__":
    main()
