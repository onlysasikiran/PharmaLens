from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
MIN_PEERS = 5
COMPANY_X = "CX"
SEGMENTS = ("Small", "Mid-sized", "Large")
ALL_PEERS = "All peers"

# Question IDs follow the Qualtrics export tags.
METRICS = {
    "adoption_pct": ("Q04", "GenAI workflow adoption", "%"),
    "implementation_score": ("Q06", "Implementation maturity", "score"),
    "training_pct": ("Q07", "Employee training coverage", "%"),
    "skills_score": ("Q08", "Employee skills", "score"),
    "support_score": ("Q09", "Employee support", "score"),
    "governance_score": ("Q10", "Governance maturity", "score"),
    "automation_pct": ("Q13", "Reporting automation", "%"),
    "time_saved_pct": ("Q14", "Reported time savings", "%"),
}
CORE = ("adoption_pct", "training_pct", "governance_score", "automation_pct")
CATEGORIES = {
    "segment": SEGMENTS,
    "market": ("North America", "Europe", "Asia-Pacific", "Other"),
    "use_case": ("Reporting", "Forecasting", "Field analytics", "Insights synthesis", "Other", "None"),
    "approval_owner": ("Commercial analytics", "Central AI or IT", "Risk or compliance", "Joint committee", "No owner"),
    "monitoring": ("Monthly or more", "Quarterly", "Less than quarterly", "No set schedule"),
    "barrier": ("Skills", "Governance", "Data quality", "Budget", "Tool integration", "Other", "None"),
}
FIELDS = (
    "segment", "team_size", "market", "adoption_pct", "use_case",
    "implementation_score", "training_pct", "skills_score", "support_score",
    "governance_score", "approval_owner", "monitoring", "automation_pct",
    "time_saved_pct", "barrier",
)
RAW_FIELDS = ("response_id", "company_id", *FIELDS)
DATA_FIELDS = ("company_id", *FIELDS)
