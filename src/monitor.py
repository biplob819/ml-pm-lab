"""Production replay: score each month from Apr to Sep 2011 with the launch models, no retraining.

Each month tracks the churn rate, churn AUC, and the error on the revenue total for the
model and the repeat-last-90-days baseline, against the D6 pass mark. Writes
reports/monitoring.csv, monitoring.json and monitoring.png.
"""

from __future__ import annotations

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import roc_auc_score

from churn import CHURN_MODEL
from common import r, save_json
from config import REPORTS_DIR, decision
from data import clean, read_raw
from features import FEATURES, snapshot
from revenue import REVENUE_MODEL, predict_revenue, total_error

CUTOFFS = pd.date_range("2011-04-01", "2011-09-01", freq="MS")
MODEL_COLOR, BASELINE_COLOR = "#257de0", "#f47230"  # categorical slots 1 and 2
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def monitor_rows(tx: pd.DataFrame, churn_model, revenue_model, churn_days: int, cutoffs=CUTOFFS) -> list[dict]:
    rows = []
    for cutoff in cutoffs:
        s = snapshot(tx, cutoff, churn_days)
        actual = s["revenue_next_90d"].sum()
        rows.append({
            "cutoff": cutoff.date().isoformat(),
            "accounts": int(len(s)),
            "churn_rate": r(s["churn"].mean()),
            "churn_auc": r(roc_auc_score(s["churn"], churn_model.predict_proba(s[FEATURES])[:, 1])),
            "revenue_actual": r(actual, 2),
            "revenue_error_model": total_error(predict_revenue(revenue_model, s[FEATURES]).sum(), actual),
            "revenue_error_baseline": total_error(s["revenue_90d"].sum(), actual),
        })
    return rows


def _style(ax, title):
    ax.set_title(title, loc="left", color=TEXT, fontsize=11)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)


def chart(df: pd.DataFrame, pass_mark: float) -> None:
    plt.switch_backend("Agg")
    months = pd.to_datetime(df["cutoff"]).dt.strftime("%b")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4), dpi=150)
    a1.plot(months, df["churn_auc"], color=MODEL_COLOR, linewidth=2, marker="o", markersize=5)
    a1.set_ylim(0.5, 1.0)
    _style(a1, "Churn model AUC by month")
    a1.annotate(f"{df['churn_auc'].iloc[-1]:.2f}", (len(df) - 1, df["churn_auc"].iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", color=TEXT, fontsize=9)
    a2.axhspan(-pass_mark * 100, pass_mark * 100, color="#ececec", zorder=0)
    a2.axhline(0, color=MUTED, linewidth=0.8)
    for col, color, label in (("revenue_error_model", MODEL_COLOR, "ML model"),
                              ("revenue_error_baseline", BASELINE_COLOR, "Repeat last 90 days")):
        a2.plot(months, df[col] * 100, color=color, linewidth=2, marker="o", markersize=5, label=label)
        a2.annotate(label, (len(df) - 1, df[col].iloc[-1] * 100), xytext=(6, 0), textcoords="offset points",
                    va="center", color=TEXT, fontsize=9)
    a2.text(len(df) - 0.5, pass_mark * 100 - 1, f"pass band ±{pass_mark:.0%} (D6)", va="top", ha="right", color=MUTED, fontsize=8)
    a2.set_ylabel("error on revenue total (%)", color=MUTED, fontsize=9)
    _style(a2, "Revenue forecast: error on the 90-day total")
    a2.legend(frameon=False, fontsize=9, loc="lower left")
    a2.set_xlim(-0.3, len(df) + 1.2)
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "monitoring.png", facecolor="white")
    plt.close(fig)


def main() -> None:
    churn_days, pass_mark = int(decision("D2")), float(decision("D6", "pass_mark"))
    rows = monitor_rows(clean(read_raw()), joblib.load(CHURN_MODEL), joblib.load(REVENUE_MODEL), churn_days)
    df = pd.DataFrame(rows)
    REPORTS_DIR.mkdir(exist_ok=True)
    df.to_csv(REPORTS_DIR / "monitoring.csv", index=False)
    save_json("monitoring.json", {"churn_days_D2": churn_days, "pass_mark_D6": pass_mark, "months": rows})
    chart(df, pass_mark)
    print(f"replay {rows[0]['cutoff']} to {rows[-1]['cutoff']}, launch models, no retraining (pass mark ±{pass_mark:.0%})")
    for m in rows:
        print(f"  {m['cutoff']}: churn {m['churn_rate']:.0%} · AUC {m['churn_auc']:.3f} · "
              f"revenue error model {m['revenue_error_model']:+.1%} · baseline {m['revenue_error_baseline']:+.1%}")


if __name__ == "__main__":
    main()
