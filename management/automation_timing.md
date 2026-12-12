# Automation timing

Measured on the 32-row synthetic input. Figures are medians of 10 runs after two warm-up runs in one Python process.

| Step | Manual time | Automated time |
| --- | --- | ---: |
| Clean data and prepare the audit trail | Pending | 4.6 ms |
| Build benchmarks and crosstabs | Pending | 18.3 ms |
| Format Excel report | Pending | VBA timing requires desktop Excel |
| Build eight-slide presentation | Pending | 73.5 ms |
| Total Python processing, including CSV writes | Pending | 99.1 ms |

The Excel checks matched the Python values across 32 benchmark rows and 104 crosstab rows. To measure time saved, time the same input and outputs in Excel and PowerPoint. Use `(manual time − automated time) / manual time × 100` once both times are available.
