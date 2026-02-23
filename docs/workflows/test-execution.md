# Test Execution Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.test.execution` |
| **JTBD References** | JTBD-06-01, JTBD-09-01, JTBD-09-02, JTBD-12-01 |
| **Trigger** | Event — sample assigned for testing |
| **Actors** | Analyst, technical reviewer, authorised signatory, customer |

## Process Description

This workflow covers the complete testing lifecycle: from method selection
through data capture, technical review, report generation, approval, and
release. It enforces dual-person verification, measurement uncertainty
evaluation, and anomaly handling in accordance with ISO 17025 §7.2–7.8.

## Steps

### 1. Method Selection

- If multiple methods are available, apply documented selection criteria
  (sensitivity, customer preference, accreditation scope).
- Record selected method and justification.

### 2. Environment Check

- Verify laboratory conditions meet method requirements (temperature,
  humidity, vibration, cleanliness).
- Log environmental readings at start of test.

### 3. Equipment Verification

- Confirm calibration status is current for all instruments.
- Perform pre-use checks per method (e.g., balance zero, blank run).
- Record check results.

### 4. Execute Test

- Perform test following the documented method procedure.
- Record all observations, raw data, and calculations contemporaneously.
- Identify personnel at each critical step.

### 5. Data Review

- Compare results against acceptance criteria and specification limits.
- Flag anomalies: outliers, unexpected trends, blank contamination.
- If anomalous → decision point (see below).

### 6. Calculate Measurement Uncertainty

- Apply uncertainty budget for the method (if applicable).
- Record expanded uncertainty and coverage factor.
- Link to uncertainty estimation notebook if complex.

### 7. Technical Review

- Second competent person reviews raw data, calculations, and report draft.
- Reviewer confirms: correct method applied, data transcribed accurately,
  uncertainty included, acceptance criteria evaluated.

### 8. Generate Report

- Populate test report template with results, uncertainty, method reference,
  sample identification, and analyst details.
- Include required statements per ISO 17025 §7.8.

### 9. Authorised Signatory Approval

- **Human-in-the-loop gate**: workflow pauses for approval.
- Authorised signatory reviews and approves (or rejects with comments).

### 10. Release Report to Customer

- Transmit approved report via agreed channel (email, portal, post).
- Record release date and recipient.

### 11. Archive Records

- Store all raw data, worksheets, and final report per retention policy
  (minimum 4 years, or as required by method/regulation).

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| Method deviation required? | Document deviation, obtain approval, proceed | Continue with standard method |
| Equipment out-of-calibration? | **Halt testing**, escalate to Calibration Cycle Workflow | Continue |
| Results anomalous? | Investigate per JTBD-11-06; re-test decision | Proceed to technical review |
| Technical review passes? | Generate report | Return to analyst for correction |
| Signatory approves? | Release report | Return for rework with comments |

## Failure Handling

- Equipment failure during test → quarantine results, notify supervisor.
- System outage during data entry → retry with idempotent save.
- Report generation failure → retry, then notify IT support.

## Prefect Workflow Stub

```yaml
flow:
  name: lims.test.execution
  description: "Execute test, review, approve, and release report"
  retries: 2
  retry_delay_seconds: 60

tasks:
  - name: select_method
    description: "Apply method selection criteria and record choice"
    type: task
    retries: 1

  - name: verify_environment_and_equipment
    description: "Check lab conditions and equipment calibration"
    type: task
    depends_on: [select_method]

  - name: execute_and_record
    description: "Run test procedure and capture raw data"
    type: task
    depends_on: [verify_environment_and_equipment]

  - name: technical_review
    description: "Second-person review of data and calculations"
    type: task
    depends_on: [execute_and_record]
    wait_for: human_approval

  - name: approve_and_release
    description: "Authorised signatory approval and report release"
    type: task
    depends_on: [technical_review]
    wait_for: human_approval
```

## Cross-References

- Calibration Cycle Workflow → [`calibration-cycle.md`](calibration-cycle.md)
- Nonconformance & CAPA Workflow → [`nonconformance-capa.md`](nonconformance-capa.md)
- JTBD-06-01 — Evaluate measurement uncertainty
- JTBD-09-02 — Validate test method
- JTBD-12-01 — Generate test report
- JTBD-11-06 — Investigate anomalous results
