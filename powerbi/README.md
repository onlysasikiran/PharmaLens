# Power BI

The report covers executive KPIs, AI adoption, workforce and governance, the peer scorecard, and an action plan. Use the peer-size slicer on the benchmark pages. The Action Plan uses the all-peer benchmark and pairs each priority gap with a pilot and a follow-up measure.

The walkthrough shows a report preview using values checked against PostgreSQL.

## Load PostgreSQL

Run these commands using a local PostgreSQL instance and a database owner login. Set the connection URL for that owner before loading.

```bash
createdb pharmalens
export PHARMALENS_DATABASE_URL='postgresql+psycopg://USER:PASSWORD@localhost:5432/pharmalens'
python -m src.database
psql -d pharmalens -f sql/reader.sql
psql -d pharmalens -c '\password pharmalens_reader'
```

The reader role can query the three aggregate report tables. Rerun `python -m src.database` after updating the study CSVs.

## Open the report

1. Open `Benchmark_Dashboard.pbip` in Power BI Desktop on Windows.
2. In Power Query, set **Server** and **Database** if they differ from `localhost:5432` and `pharmalens`. For a VM, use the PostgreSQL address reachable from Windows.
3. Apply changes and enter the `pharmalens_reader` credentials when prompted. Select **Mid-sized** and check the adoption median is 57%.
4. Use **File → Save as → Power BI Desktop file** to create `Benchmark_Dashboard.pbix`.

[Power BI projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) · [PostgreSQL DirectQuery connector](https://learn.microsoft.com/en-us/power-query/connectors/postgresql)
