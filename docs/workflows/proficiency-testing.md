# Proficiency Testing Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.quality.proficiency-testing` |
| **JTBD References** | JTBD-11-01, JTBD-11-02, JTBD-11-03 |
| **Trigger** | Scheduled — PT program calendar; Event — PT sample received |
| **Actors** | Quality Manager, analyst, technical manager, PT provider |

## Process Description

This workflow manages the laboratory's participation in proficiency testing
(PT) and inter-laboratory comparison programs. PT participation is a
mandatory requirement under NATA/ISO 17025 §7.7 and must cover all major
areas of accredited testing at least once every two years. The workflow spans
from program selection through result evaluation and trend analysis.

## Steps

### 1. Review Scope vs PT Availability

- Map current scope of accreditation to available PT programs.
- Identify gaps where no suitable PT program exists — document alternative
  quality assurance measures (e.g., use of certified reference materials).

### 2. Enrol in PT Programs

- Register with selected PT providers for the upcoming cycle.
- Ensure coverage: every major area of accreditation tested at least once
  every two years.
- Record enrolment details in LIMS: provider, program, round, expected dates.

### 3. Receive PT Sample

- On arrival, register the PT sample following the standard Sample Intake
  Workflow (`lims.sample.intake`).
- Note any special handling instructions from the PT provider.
- Record receipt date — critical for submission deadline tracking.

### 4. Perform Testing

- Analyse the PT sample using accredited methods, following exactly the
  same procedures as routine samples.
- Do not apply any special treatment or additional effort beyond normal
  practice — this defeats the purpose of PT.

### 5. Submit Results

- Report results to the PT provider by the published deadline.
- Record the submission date and submitted values in LIMS.

### 6. Receive PT Report

- On receipt of the provider's evaluation report, record:
  - **z-scores** (or equivalent performance statistics)
  - **En numbers** (where applicable for calibration laboratories)
  - Assigned value, uncertainty, and evaluation criteria.

### 7. Evaluate Performance

| Category | Criterion (z-score) | Action |
|---|---|---|
| Satisfactory | \|z\| ≤ 2.0 | Record, no further action |
| Questionable | 2.0 < \|z\| < 3.0 | Review, document assessment |
| Unsatisfactory | \|z\| ≥ 3.0 | Mandatory investigation (Step 8) |

### 8. Unsatisfactory Result Investigation

- Conduct **root cause analysis** (5 Why, Ishikawa, or equivalent).
- Raise corrective action via Nonconformance & CAPA Workflow.
- Implement corrective actions and verify effectiveness before the
  next PT round.
- Assess impact on routine results issued during the affected period.

### 9. Update PT Performance Trend

- Add results to the PT trend dataset.
- Generate trend analysis using Jupyter notebook:
  `notebooks/pt-trend-analysis.ipynb`.
- Flag any deteriorating trends for management attention.

### 10. Report to Management Review

- Include PT participation and performance summary in management review
  inputs per Management Review Workflow.
- Highlight any gaps in coverage, unsatisfactory results, and corrective
  actions taken.

### 11. Generate PT Participation Report

- Populate the PT participation report template with:
  - Programs enrolled, rounds completed, results summary.
  - Trend charts and corrective action status.
- Archive per retention policy (minimum 4 years).

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| PT program available for scope area? | Enrol (Step 2) | Document alternative QA measures |
| Results satisfactory? | Record and close (Step 9) | Investigate and raise CAPA (Step 8) |
| Submission deadline at risk? | Escalate to technical manager | Continue normal processing |
| Trend deteriorating? | Flag for management review | Continue monitoring |

## Failure Handling

- Missed submission deadline → immediate notification to Quality Manager
  and technical manager; document reason.
- PT sample damaged in transit → contact provider, request replacement,
  record incident.
- Database update failure → idempotent retry, notify IT on persistent error.

## Prefect Workflow Stub

```yaml
flow:
  name: lims.quality.proficiency-testing
  description: "Manage PT program participation and result evaluation"
  schedule:
    cron: "0 8 1 */3 *"  # Quarterly review on 1st of month at 08:00
  retries: 2
  retry_delay_seconds: 60

tasks:
  - name: review_scope_and_enrol
    description: "Map scope to PT programs and register for upcoming rounds"
    type: task

  - name: process_pt_sample
    description: "Register PT sample and perform testing"
    type: task
    depends_on: [review_scope_and_enrol]
    trigger: event  # Activated when PT sample arrives

  - name: submit_results
    description: "Report results to PT provider before deadline"
    type: task
    depends_on: [process_pt_sample]

  - name: evaluate_performance
    description: "Record z-scores, evaluate, and investigate if unsatisfactory"
    type: task
    depends_on: [submit_results]
    trigger: event  # Activated when PT report received

  - name: generate_report
    description: "Produce PT participation report and update trends"
    type: task
    depends_on: [evaluate_performance]
```

## Cross-References

- Sample Intake Workflow → [`sample-intake.md`](sample-intake.md)
- Nonconformance & CAPA Workflow → [`nonconformance-capa.md`](nonconformance-capa.md)
- Management Review Workflow → [`management-review.md`](management-review.md)
- Jupyter notebook — `notebooks/pt-trend-analysis.ipynb`
- JTBD-11-01 — Enrol in proficiency testing programs
- JTBD-11-02 — Evaluate PT results
- JTBD-11-03 — Manage PT trends and coverage
