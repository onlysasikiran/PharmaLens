from bisect import bisect_left
import math

import numpy as np
import pandas as pd

from .study import ALL_PEERS, CATEGORIES, COMPANY_X, METRICS, MIN_PEERS, SEGMENTS


def percentile_rank(values, target):
    ordered = sorted(values)
    position = bisect_left(ordered, target)
    if position == len(ordered):
        return 1.0
    if position == 0:
        return 0.0
    if ordered[position] != target:
        lower, upper = ordered[position - 1:position + 1]
        position = position - 1 + (target - lower) / (upper - lower)
    return math.floor(position / (len(ordered) - 1) * 10**9 + 1e-8) / 10**9


def analyze(data):
    company_x = data.loc[data["company_id"] == COMPANY_X]
    if len(company_x) != 1:
        raise ValueError("Expected one cleaned Company X response.")
    if not data["company_id"].is_unique:
        raise ValueError("Benchmark input must have unique company IDs.")

    peers = data.loc[data["company_id"] != COMPANY_X]
    cohorts = {ALL_PEERS: peers, **{s: peers.loc[peers["segment"].eq(s).fillna(False)] for s in SEGMENTS}}
    scorecard, coverage, crosstabs = [], [], []
    for cohort, group in cohorts.items():
        team_sizes = group["team_size"].dropna()
        team_n = len(team_sizes)
        coverage.append({
            "cohort": cohort, "peer_companies": len(group), "team_n": team_n,
            "team_median": team_sizes.median() if team_n >= MIN_PEERS else None,
            "team_min": team_sizes.min() if team_n >= MIN_PEERS else None,
            "team_max": team_sizes.max() if team_n >= MIN_PEERS else None,
        })
        for metric, (question, label, unit) in METRICS.items():
            values = group[metric].dropna().astype(float).tolist()
            target = company_x[metric].iloc[0]
            target = None if pd.isna(target) else float(target)
            n = len(values)
            q1 = median = q3 = percentile = gap = None
            if n < MIN_PEERS:
                status = "Suppressed"
            else:
                q1, median, q3 = np.quantile(values, (0.25, 0.5, 0.75), method="linear")
                status = "Company X missing" if target is None else "Available"
                if target is not None:
                    percentile = percentile_rank(values, target)
                    gap = target - median
            scorecard.append({
                "cohort": cohort, "metric": metric, "question": question, "label": label,
                "unit": unit, "company_x": target, "peer_n": n, "peer_q1": q1,
                "peer_median": median, "peer_q3": q3, "percentile_rank": percentile,
                "gap": gap, "absolute_gap": abs(gap) if gap is not None else None,
                "gap_unit": "pp" if unit == "%" else "points", "status": status,
            })

        for field in ("market", "use_case", "approval_owner", "monitoring", "barrier"):
            valid = group[field].dropna()
            counts = valid.value_counts()
            n = len(valid)
            for category in CATEGORIES[field]:
                count = int(counts.get(category, 0)) if n >= MIN_PEERS else None
                crosstabs.append({
                    "cohort": cohort, "field": field, "category": category, "peer_n": n,
                    "peer_count": count, "peer_share": count / n if count is not None else None,
                })

    return pd.DataFrame(scorecard), pd.DataFrame(crosstabs), pd.DataFrame(coverage)


def recommendations(scorecard):
    actions = {
        "training_pct": (
            "Low course completion may limit consistent use of approved tools.",
            "Pilot role-specific training with the commercial analytics team.",
            "Share completing training in the next 90 days",
        ),
        "governance_score": (
            "An unclear review process can delay approvals and make monitoring inconsistent.",
            "Name an approval owner and schedule a quarterly review of approved use cases.",
            "Share of deployed use cases with a named owner and a current review",
        ),
        "automation_pct": (
            "Recurring report preparation may still require manual work.",
            "Pilot automation on one recurring report with a documented QA check.",
            "Share of recurring reports with automated preparation",
        ),
    }
    rows = []
    overall = scorecard.loc[scorecard["cohort"] == ALL_PEERS].set_index("metric")
    for metric, (implication, action, success_metric) in actions.items():
        row = overall.loc[metric]
        if row.status == "Available" and row.gap < 0:
            unit = "point" if row.gap_unit == "points" and row.gap == -1 else row.gap_unit
            rows.append({
                "metric": metric, "finding": f"{row.label} is {abs(row.gap):g} {unit} below the peer median.",
                "evidence": f"{row.question} | Company X scorecard | valid peers: {row.peer_n}",
                "implication": implication, "recommendation": action, "success_metric": success_metric,
            })
    return pd.DataFrame(rows, columns=("metric", "finding", "evidence", "implication", "recommendation", "success_metric"))
