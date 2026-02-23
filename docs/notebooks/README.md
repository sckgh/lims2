# Jupyter Notebook Catalogue

## Overview

Notebooks provide interactive data analysis, visualization, and computation for laboratory quality activities within the LIMS. Each notebook is designed to be run by lab personnel (not just developers) and integrates with the LIMS database, producing outputs that feed into markdown test report templates.

## Python Libraries

The following libraries are used across notebooks:

| Library | Purpose |
|---|---|
| numpy | Numerical computation |
| scipy | Statistical analysis, curve fitting |
| pandas | Data manipulation and tabular output |
| matplotlib | Static charts and plots |
| seaborn | Statistical visualizations |
| uncertainties | Uncertainty propagation calculations |
| jupyter | Interactive notebook execution |
| papermill | Parameterised batch execution |

## Naming Convention

All notebooks follow the pattern `NB-XX-description.ipynb` where `XX` is a zero-padded sequence number.

## Execution Modes

| Mode | Tool | Use Case |
|---|---|---|
| Interactive | Jupyter Lab | Ad-hoc analysis, method development, exploration |
| Batch | Papermill via Prefect/Airflow | Scheduled or triggered execution with parameters |
| Scheduled | Prefect/Airflow cron | Recurring reports (monthly dashboards, quarterly reviews) |

## Output Formats

Results are exported in one or more of the following formats:

- **Markdown tables** — inserted into report templates
- **PNG charts** — embedded in reports or stored as attachments
- **JSON** — structured data for LIMS database population

## Notebook Catalogue

| ID | Title | JTBD Reference | Related Workflow | Frequency |
|---|---|---|---|---|
| NB-01 | Measurement Uncertainty Evaluation | JTBD-10-01, JTBD-10-02, JTBD-10-05 | test-execution, calibration-cycle | Per test/calibration as needed |
| NB-02 | Proficiency Testing Analysis | JTBD-11-01, JTBD-11-03, JTBD-11-04 | proficiency-testing | After each PT round + annual trend review |
| NB-03 | Equipment Drift Analysis | JTBD-03-02, JTBD-03-05, JTBD-03-10 | equipment-assurance, calibration-cycle | At each calibration cycle + quarterly review |
| NB-04 | Method Validation | JTBD-06-03, JTBD-06-04 | test-execution | New method validation, periodic re-validation |
| NB-05 | Balance User Checks | JTBD-03-05, JTBD-10-03, JTBD-10-04 | equipment-assurance | Per checking schedule (monthly/6-monthly) |
| NB-06 | Laboratory Quality Dashboard | JTBD-14-03, JTBD-14-07, JTBD-11-04 | management-review | Monthly generation, annual deep review |

## Integration

Notebooks connect to the LIMS via parameterised database queries. Papermill injects parameters (e.g. `METHOD_ID`, `SAMPLE_ID`, `EQUIPMENT_ID`) at execution time, allowing the same notebook to be reused across different contexts without modification.

Results flow from notebooks into the markdown report templates defined in `docs/reports/`, completing the pipeline from raw data to accredited test reports.

## Directory Structure

```
docs/notebooks/
├── README.md                          # This catalogue
├── measurement-uncertainty.md         # NB-01 specification
├── proficiency-testing-analysis.md    # NB-02 specification
├── equipment-drift-analysis.md        # NB-03 specification
├── method-validation.md               # NB-04 specification
├── balance-user-checks.md             # NB-05 specification
└── quality-dashboard.md               # NB-06 specification
```

Implemented notebooks (`.ipynb` files) are stored in the `notebooks/` directory at the repository root.
