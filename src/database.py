import argparse
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

from .study import ROOT

SCHEMA = "pharmalens"
TABLES = ("cleaned_responses", "benchmark_scorecard", "survey_crosstabs", "cohort_coverage")


def load_database(url, processed):
    frames = {table: pd.read_csv(processed / f"{table}.csv", keep_default_na=False, na_values=[""]) for table in TABLES}
    schema_sql = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    engine = create_engine(url)
    try:
        with engine.begin() as conn:
            conn.execute(text("SELECT pg_advisory_xact_lock(hashtext(:name))"), {"name": "pharmalens refresh"})
            conn.exec_driver_sql(schema_sql)
            for table, frame in frames.items():
                conn.exec_driver_sql(f"DELETE FROM {SCHEMA}.{table}")
                frame.to_sql(table, conn, schema=SCHEMA, if_exists="append", index=False, method="multi")
    finally:
        engine.dispose()
    return {table: len(frame) for table, frame in frames.items()}


def main():
    parser = argparse.ArgumentParser(description="Refresh the local PharmaLens database.")
    parser.add_argument("--processed", type=Path, default=ROOT / "data" / "processed")
    args = parser.parse_args()
    url = os.environ.get("PHARMALENS_DATABASE_URL")
    if not url:
        parser.error("Set PHARMALENS_DATABASE_URL to a postgresql+psycopg URL.")
    counts = load_database(url, args.processed)
    print(" | ".join(f"{table}: {count}" for table, count in counts.items()))


if __name__ == "__main__":
    main()
