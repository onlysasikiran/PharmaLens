# Excel

Open `Benchmark_Analysis.xlsm` in Microsoft 365 desktop Excel for Windows. The workbook includes a saved snapshot, formulas and a PivotTable.

1. Enter the repository folder path in **Executive Summary → Study folder**.
2. Rerun `python -m src.run` when the study CSV changes. In Excel, use **Data → Refresh All**, then refresh the sample breakdown PivotTable.
3. Select a peer cohort on **Company X Scorecard**. Check the valid peer count before interpreting a gap.
4. Use **Format Report** on the summary tab to reapply crosstab formats and gap highlighting. The VBA source is in `FormatReport.bas`.

Percent inputs use the 0–100 scale. Gaps for those metrics are percentage points. Maturity gaps are points on the five-point scale. The PivotTable shows sample composition, including Company X.
