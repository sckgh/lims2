# NB-06: Laboratory Quality Dashboard

**JTBD Reference**: JTBD-14-03, JTBD-14-07, JTBD-11-04
**Related Workflow**: management-review
**Frequency**: Monthly generation, annual deep review

## Purpose

Generate a KPI dashboard for management review inputs covering turnaround times, PT performance, nonconformance trends, equipment status, and workload metrics. Consolidates quality data from across the LIMS into a single actionable report per ISO 17025 clause 8.9.

## Inputs

| Input | Source | Format |
|---|---|---|
| LIMS database queries | All modules for the reporting period | Tabular |
| Reporting period | User-specified start and end dates | Date range |
| KPI targets | Quality manual / management-set targets | Numeric thresholds |

## Cell Structure

### 1. Setup & Imports

Libraries: `pandas`, `matplotlib`, `seaborn`, `plotly`.

### 2. Reporting Period Selection

Parameterised cells accepting `{{PERIOD_START}}` and `{{PERIOD_END}}`. All subsequent queries are filtered to this date range. Comparison period (previous equivalent period) is calculated automatically.

### 3. Sample Turnaround Time

- Histogram of turnaround times (receipt to report issue)
- Average turnaround time and P90 (90th percentile)
- Trend chart vs target (e.g. 5 working days)
- Breakdown by test category or client

### 4. PT Performance Summary

- Percentage of satisfactory results across all scope areas
- Flag any unsatisfactory or questionable results requiring action
- Trend of % satisfactory over rolling 12 months

### 5. Nonconformance Trends

- NCR count by category (technical, administrative, equipment)
- Open vs closed status and ageing (days open)
- Trend chart — NCR rate per 100 samples over time
- Repeat nonconformances flagged for systemic review

### 6. CAPA Effectiveness

- Percentage of CAPAs verified effective on first attempt
- Overdue CAPAs (past target completion date)
- CAPA cycle time — days from identification to verified closure

### 7. Equipment Status

- Calibration currency: % current, % overdue, % due within 30 days
- Out-of-tolerance (OOT) events in the period
- Equipment downtime incidents and impact on testing

### 8. Customer Complaints

- Complaint count for the period
- Categorisation (result query, turnaround, service, other)
- Average resolution time
- Trend vs previous periods

### 9. Internal Audit Coverage

- Percentage of ISO 17025 clauses audited in the rolling 12-month period
- Outstanding audit findings (open, overdue)
- Audit schedule adherence

### 10. Workload Metrics

- Samples received, tests performed, reports issued — by period
- Comparison with previous period and same period last year
- Capacity utilisation — workload vs available analyst-days

### 11. Risk Register Summary

- Count of open risks by severity (high, medium, low)
- New risks identified in the period
- Risks mitigated or closed
- Any risks requiring escalation

### 12. Executive Summary

Auto-generated text summarising:

- Key achievements and improvements
- Areas of concern requiring management attention
- Comparison with KPI targets (met / not met)
- Recommended actions for the next period

### 13. Export

- Complete dashboard as markdown report for management review pack
- All charts exported as PNG for presentation use
- KPI data as JSON for LIMS storage and historical comparison

## Outputs

| Output | Format | Destination |
|---|---|---|
| Quality dashboard document | Markdown | Management review pack |
| KPI charts (all sections) | PNG | Presentation, quality records |
| Executive summary | Markdown | Management review minutes |
| KPI data | JSON | LIMS historical KPI store |
