DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pharmalens_reader') THEN
        CREATE ROLE pharmalens_reader LOGIN;
    END IF;
END $$;

GRANT USAGE ON SCHEMA pharmalens TO pharmalens_reader;
GRANT SELECT ON
    pharmalens.benchmark_scorecard,
    pharmalens.survey_crosstabs,
    pharmalens.cohort_coverage
TO pharmalens_reader;
