"""The 200-call list: three ways to rank accounts, compared at the D0 capacity.

- probability: most likely to churn (the churn model).
- revenue_at_risk: churn probability x revenue in the last 90 days.
- rule_then_revenue: accounts the 60-day rule flags first, biggest recent revenue first.

Reports precision, recall and churner revenue covered for each list, plus model AUC by
slice. Once D5 is decided, writes reports/call_list.csv with that ranking. Writes reports/call_list.json.
"""

from __future__ import annotations

import pandas as pd
from sklearn.metrics import roc_auc_score

from churn import RULE_DAYS, SCORED_TEST
from common import r, save_json
from config import REPORTS_DIR, DecisionPending, decision

RANKINGS = ("probability", "revenue_at_risk", "rule_then_revenue")
CALL_LIST = REPORTS_DIR / "call_list.csv"


def rank(df: pd.DataFrame, ranking: str) -> pd.DataFrame:
    if ranking == "probability":
        return df.sort_values("p_churn", ascending=False, kind="stable")
    if ranking == "revenue_at_risk":
        return df.assign(revenue_at_risk=df["p_churn"] * df["revenue_90d"]).sort_values("revenue_at_risk", ascending=False, kind="stable")
    if ranking == "rule_then_revenue":
        flagged = (df["recency_days"] > RULE_DAYS).astype(int)
        return df.assign(_flag=flagged).sort_values(["_flag", "revenue_90d"], ascending=False, kind="stable").drop(columns="_flag")
    raise ValueError(f"unknown ranking {ranking!r}; options: {', '.join(RANKINGS)}")


def top_k_report(df: pd.DataFrame, ranking: str, k: int) -> dict:
    top = rank(df, ranking).head(k)
    churners = df[df["churn"] == 1]
    in_list = top[top["churn"] == 1]
    revenue = in_list["revenue_90d"].sum()
    return {
        "churners_in_list": int(len(in_list)),
        "precision_at_k": r(len(in_list) / len(top)),
        "recall": r(len(in_list) / len(churners)),
        "churner_recent_revenue_in_list": r(revenue, 2),
        "share_of_all_churner_recent_revenue": r(revenue / churners["revenue_90d"].sum()),
    }


def slice_auc(df: pd.DataFrame) -> dict:
    big = df["total_revenue"] >= df["total_revenue"].median()
    parts = {"uk": df["is_uk"] == 1, "other_countries": df["is_uk"] == 0, "small_accounts": ~big, "large_accounts": big}
    out = {}
    for name, mask in parts.items():
        s = df[mask]
        out[name] = {"accounts": int(len(s)), "churn_rate": r(s["churn"].mean()), "auc": r(roc_auc_score(s["churn"], s["p_churn"]))}
    return out


def main() -> None:
    df = pd.read_csv(SCORED_TEST)
    k = int(decision("D0", "calls_per_month"))
    report = {"k": k, "test_accounts": int(len(df)), "top_k": {name: top_k_report(df, name, k) for name in RANKINGS},
              "slices": slice_auc(df)}
    print(f"top {k} of {len(df):,} accounts:")
    for name, t in report["top_k"].items():
        print(f"  {name:<18} precision {t['precision_at_k']:.2f} · churners {t['churners_in_list']} · "
              f"churner revenue covered {t['share_of_all_churner_recent_revenue']:.1%}")
    print("slice AUC: " + " · ".join(f"{n} {s['auc']:.3f}" for n, s in report["slices"].items()))
    try:
        chosen = decision("D5")
    except DecisionPending:
        print("call list waits for D5 (which ranking)")
        save_json("call_list.json", report)
        return
    report["ranking_D5"] = chosen
    save_json("call_list.json", report)
    cols = ["customer", "p_churn", "revenue_90d", "recency_days", "total_revenue", "is_uk"]
    rank(df, chosen).head(k)[cols].to_csv(CALL_LIST, index=False)
    print(f"wrote {CALL_LIST.name}: {k} accounts ranked by {chosen} (D5)")


if __name__ == "__main__":
    main()
