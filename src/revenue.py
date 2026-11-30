"""Revenue regressor for next quarter's revenue, against "repeat the last 90 days" and "predict zero".

Fits on log(1 + revenue) with seed 42. Reports the error on the total (what finance
plans on) and the mean absolute error per account: the two metrics can pick different
winners. Once D6 is decided, writes reports/finance_forecast.json with the forecast
finance should use. Writes reports/revenue.json.
"""

from __future__ import annotations

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

from common import load_tables, r, save_json
from config import MODELS_DIR, SEED, DecisionPending, decision
from features import FEATURES

TARGET = "revenue_next_90d"
REVENUE_MODEL = MODELS_DIR / "revenue.joblib"


def total_error(predicted_total: float, actual_total: float) -> float:
    """Signed relative error on the total: negative means under-forecast."""
    return round((predicted_total - actual_total) / actual_total, 4)


def finance_source(model_error: float, baseline_error: float, pass_mark: float) -> str:
    """The forecast finance uses: the model if it passes, else the baseline if it passes, else none."""
    if abs(model_error) <= pass_mark:
        return "model"
    if abs(baseline_error) <= pass_mark:
        return "baseline"
    return "none"


def predict_revenue(model, X) -> np.ndarray:
    return np.clip(np.expm1(model.predict(X)), 0, None)


def main() -> None:
    train, test = load_tables()
    model = HistGradientBoostingRegressor(random_state=SEED).fit(train[FEATURES], np.log1p(train[TARGET]))
    actual = test[TARGET].to_numpy()
    preds = {"model": predict_revenue(model, test[FEATURES]), "baseline": test["revenue_90d"].to_numpy(), "zero": np.zeros(len(test))}
    report = {
        "test_accounts": int(len(test)),
        "share_accounts_zero_actual": r((actual == 0).mean()),
        "actual_total": r(actual.sum(), 2),
        **{f"{k}_total": r(v.sum(), 2) for k, v in preds.items()},
        "model_total_error": total_error(preds["model"].sum(), actual.sum()),
        "baseline_total_error": total_error(preds["baseline"].sum(), actual.sum()),
        **{f"mae_{k}": r(mean_absolute_error(actual, v), 2) for k, v in preds.items()},
    }
    save_json("revenue.json", report)
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(model, REVENUE_MODEL)
    print(f"actual next-90-day total £{report['actual_total']:,.0f} · {report['share_accounts_zero_actual']:.0%} of accounts buy nothing")
    print(f"error on total: model {report['model_total_error']:+.1%} · repeat-last-90d {report['baseline_total_error']:+.1%}")
    mae = {k: f"£{report[f'mae_{k}']:,.0f}" for k in preds}
    print(f"MAE per account: model {mae['model']} · repeat-last-90d {mae['baseline']} · zero {mae['zero']}")
    try:
        metric, pass_mark = decision("D6"), float(decision("D6", "pass_mark"))
    except DecisionPending:
        print("finance forecast waits for D6 (metric and pass mark)")
        return
    source = finance_source(report["model_total_error"], report["baseline_total_error"], pass_mark)
    if metric == "mae":
        source = "model" if report["mae_model"] < report["mae_baseline"] else "baseline"
    save_json("finance_forecast.json", {"metric_D6": metric, "pass_mark_D6": pass_mark, "source": source,
                                        "model_total_error": report["model_total_error"],
                                        "baseline_total_error": report["baseline_total_error"]})
    print(f"finance forecast (D6 = {metric}, pass mark {pass_mark:.0%}): {source}")


if __name__ == "__main__":
    main()
