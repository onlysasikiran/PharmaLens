import numpy as np
import pandas as pd

from .study import CATEGORIES, RAW_FIELDS, SEED, SEGMENTS


def simulate(seed=SEED):
    rng = np.random.default_rng(seed)

    def score(value):
        return int(np.clip(round(value), 1, 5))

    def percent(value):
        return int(np.clip(round(value), 0, 100))

    rows = []
    for segment_index, segment in enumerate(SEGMENTS):
        for _ in range(10):
            company = len(rows) + 1
            training = percent(rng.normal(48 + 7 * segment_index, 10))
            adoption = percent(27 + 0.58 * training + rng.normal(0, 8))
            governance = score(rng.normal(2.8 + 0.8 * segment_index, 0.7))
            rows.append({
                "response_id": f"R{company:03}",
                "company_id": f"P{company:03}",
                "segment": segment,
                "team_size": int(rng.integers(8, 30)) * (segment_index + 1),
                "market": rng.choice(CATEGORIES["market"]),
                "adoption_pct": adoption,
                "use_case": rng.choice(CATEGORIES["use_case"][:-1]),
                "implementation_score": score(adoption / 19 + rng.normal(0, 0.6)),
                "training_pct": training,
                "skills_score": score(1.2 + training / 22 + rng.normal(0, 0.6)),
                "support_score": score(1.4 + training / 24 + rng.normal(0, 0.6)),
                "governance_score": governance,
                "approval_owner": rng.choice(CATEGORIES["approval_owner"][:-1]) if governance >= 3 else "No owner",
                "monitoring": rng.choice(CATEGORIES["monitoring"][:3]) if governance >= 3 else "No set schedule",
                "automation_pct": percent(23 + 0.65 * adoption + rng.normal(0, 7)),
                "time_saved_pct": percent(4 + 0.22 * adoption + rng.normal(0, 5)),
                "barrier": rng.choice(CATEGORIES["barrier"]),
            })

    rows[10].update(
        company_id="CX", team_size=42, market="Asia-Pacific", adoption_pct=65,
        use_case="Reporting", implementation_score=4, training_pct=25,
        skills_score=2, support_score=2, governance_score=2,
        approval_owner="No owner", monitoring="No set schedule",
        automation_pct=45, time_saved_pct=12, barrier="Skills",
    )
    rows[3]["segment"] = " small "
    rows[7]["adoption_pct"] = "57%"
    rows[14]["market"] = None
    rows[16]["training_pct"] = None
    rows[20]["automation_pct"] = "130"
    rows[22]["governance_score"] = "9"
    rows[27]["use_case"] = " field ANALYTICS "
    rows.append({**rows[4], "response_id": "R031"})
    rows.append({**rows[18], "response_id": "R032", "automation_pct": 0})
    return pd.DataFrame(rows, columns=RAW_FIELDS)
