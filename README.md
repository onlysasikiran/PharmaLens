# PharmaLens

## Workflow demo

https://github.com/user-attachments/assets/1db93e2d-40e5-4ea8-b737-a0d244692e9d

[Download the MP4](powerpoint/PharmaLens-Workflow.mp4?raw=true)

2:51 · Narrated walkthrough · Client questions → Qualtrics → Excel and PostgreSQL → Power BI → PowerPoint and follow-up.

A synthetic GenAI adoption benchmark for pharmaceutical commercial analytics. Company X is compared with 29 fictional peers. Public research shaped the questionnaire. The analysis uses only simulated responses.

## Company X scorecard

| Metric | Company X | Peer median | Gap | Valid peers |
| --- | ---: | ---: | ---: | ---: |
| GenAI workflow adoption | 65% | 58% | +7 pp | 29 |
| Employee training coverage | 25% | 54.5% | −29.5 pp | 28 |
| Governance maturity | 2/5 | 3/5 | −1 point | 28 |
| Reporting automation | 45% | 60.5% | −15.5 pp | 28 |

The proposed first steps are role-specific training, a named governance owner and a reporting automation pilot.

## Run the analysis

Use Python 3.11–3.13. The sample CSVs and reports are checked in.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.run
python -m src.reporting
python -m unittest discover -s tests -v
```

The pipeline uses seed 42, retains the first response per company and logs corrections and exclusions. Missing or invalid answers stay blank. Company X is excluded from peer medians, quartiles and percentile ranks. Comparisons require five valid peers per metric and cohort. A percentile uses linear interpolation and gives tied scores the first tied rank. Values outside the peer range are capped at 0% or 100%.

## Deliverables

| File | Use |
| --- | --- |
| [Client brief](research/client_brief.md) and [sources](research/sources.md) | Research scope and questionnaire rationale |
| [Published Qualtrics demo](https://qualtricsxmrr542b6dc.qualtrics.com/jfe/form/SV_7aCywkBxfihxqGq) and [setup](survey/qualtrics_setup.md) | 15 questions across five study blocks |
| [Benchmark analysis](excel/Benchmark_Analysis.xlsm) | Nine Excel tabs, scorecard, PivotTable and **Format Report** button |
| [Power BI project](powerbi/Benchmark_Dashboard.pbip) and [setup](powerbi/README.md) | Five report pages backed by PostgreSQL DirectQuery, including the Action Plan |
| [Executive presentation](powerpoint/Final_Report.pptx) | Eight editable slides with findings, evidence and next steps |
| [Project management](management/Project_Management.xlsx) and [timings](management/automation_timing.md) | Simulated reviews, actions and measured Python runtime |

Excel opens with the saved snapshot. Follow the [refresh steps](excel/README.md) to load updated CSVs. Python only regenerates data and the presentation.

## Project structure

```text
PharmaLens/
├── research/     Client brief, public sources and hypotheses
├── survey/       Qualtrics import, codebook and setup
├── data/
│   ├── raw/      Synthetic responses with planted errors
│   └── processed/ Clean data, audit log, scorecard and crosstabs
├── src/          Simulation, cleaning, benchmarking, SQL load and reporting
├── sql/          PostgreSQL schema and read-only dashboard role
├── excel/        Macro-enabled workbook and VBA source
├── powerbi/      PBIP, report pages and semantic model
├── powerpoint/   Executive presentation and workflow video
├── management/   Review tracker and performance measurements
└── tests/        Data quality and benchmark checks
```

## Verification

Excel's saved formulas reconcile with Python across 32 benchmark rows and 104 crosstab rows. PostgreSQL 16 was loaded twice and checked with the restricted report role. The Qualtrics CSV export contained one complete and one partial preview response.

Live Excel refresh and VBA execution, live Power BI DirectQuery and `.pbix` export, and the manual timing baseline are pending.
