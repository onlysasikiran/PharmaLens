CREATE SCHEMA IF NOT EXISTS pharmalens;

CREATE TABLE IF NOT EXISTS pharmalens.cleaned_responses (
    company_id text PRIMARY KEY,
    segment text CHECK (segment IN ('Small', 'Mid-sized', 'Large')),
    team_size integer CHECK (team_size >= 1),
    market text,
    adoption_pct double precision CHECK (adoption_pct BETWEEN 0 AND 100),
    use_case text,
    implementation_score integer CHECK (implementation_score BETWEEN 1 AND 5),
    training_pct double precision CHECK (training_pct BETWEEN 0 AND 100),
    skills_score integer CHECK (skills_score BETWEEN 1 AND 5),
    support_score integer CHECK (support_score BETWEEN 1 AND 5),
    governance_score integer CHECK (governance_score BETWEEN 1 AND 5),
    approval_owner text,
    monitoring text,
    automation_pct double precision CHECK (automation_pct BETWEEN 0 AND 100),
    time_saved_pct double precision CHECK (time_saved_pct BETWEEN 0 AND 100),
    barrier text
);

CREATE TABLE IF NOT EXISTS pharmalens.benchmark_scorecard (
    cohort text NOT NULL,
    metric text NOT NULL,
    question text NOT NULL,
    label text NOT NULL,
    unit text NOT NULL,
    company_x double precision,
    peer_n integer NOT NULL CHECK (peer_n >= 0),
    peer_q1 double precision,
    peer_median double precision,
    peer_q3 double precision,
    percentile_rank double precision CHECK (percentile_rank BETWEEN 0 AND 1),
    gap double precision,
    absolute_gap double precision,
    gap_unit text NOT NULL,
    status text NOT NULL,
    PRIMARY KEY (cohort, metric),
    CHECK (peer_n >= 5 OR (
        peer_q1 IS NULL AND peer_median IS NULL AND peer_q3 IS NULL
        AND percentile_rank IS NULL AND gap IS NULL AND absolute_gap IS NULL
    ))
);

CREATE TABLE IF NOT EXISTS pharmalens.survey_crosstabs (
    cohort text NOT NULL,
    field text NOT NULL,
    category text NOT NULL,
    peer_n integer NOT NULL,
    peer_count integer CHECK (peer_count BETWEEN 0 AND peer_n),
    peer_share double precision CHECK (peer_share BETWEEN 0 AND 1),
    PRIMARY KEY (cohort, field, category),
    CHECK (peer_n >= 5 OR (peer_count IS NULL AND peer_share IS NULL))
);

CREATE TABLE IF NOT EXISTS pharmalens.cohort_coverage (
    cohort text PRIMARY KEY,
    peer_companies integer NOT NULL,
    team_n integer NOT NULL CHECK (team_n BETWEEN 0 AND peer_companies),
    team_median double precision,
    team_min integer,
    team_max integer,
    CHECK (team_n >= 5 OR (team_median IS NULL AND team_min IS NULL AND team_max IS NULL))
);
