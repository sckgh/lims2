# Calibration Cycle Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.calibration.cycle` |
| **JTBD References** | JTBD-03-02, JTBD-03-03, JTBD-04-01 |
| **Trigger** | Scheduled — calibration due date approaching (configurable lead time, default 14 days) |
| **Actors** | Metrologist, equipment custodian, external calibration provider, Quality Manager |

## Process Description

This workflow manages the periodic calibration of laboratory equipment and
reference standards. It covers both in-house and external calibration paths,
including out-of-tolerance handling, certificate generation, and equipment
register updates. Calibration intervals are sourced from the General Equipment
Table maintained in the LIMS.

## Steps

### 1. Generate Calibration Due List

- Query equipment register and General Equipment Table for items approaching
  their next calibration due date within the configured lead time.
- Produce a prioritised list sorted by due date.

### 2. Determine Calibration Type

- For each item, determine whether calibration is performed in-house or by an
  external accredited provider.
- Decision based on equipment type, available reference standards, and scope.

### 3. External Calibration Path

- Prepare equipment for dispatch (protective packaging, documentation).
- Send to NATA/ILAC-accredited calibration provider.
- Track dispatch date, expected return date, and provider reference.
- On return: verify certificate, record results.

### 4. In-House Calibration Path

- Assign qualified metrologist.
- Verify that reference standards used are current and traceable to SI.
- Prepare calibration environment (stable temperature, vibration-free).

### 5. Perform Calibration

- Execute calibration procedure per documented method.
- Record all measurement results, environmental conditions (temperature,
  humidity), and reference standard identifiers.

### 6. Evaluate Results

- Compare results to tolerance limits defined for the instrument.
- Calculate calibration uncertainty.
- Determine pass/fail status.

### 7. Out-of-Tolerance Handling

- If results are outside tolerance:
  - Quarantine the equipment immediately.
  - Trigger impact assessment per JTBD-03-08 — identify all results produced
    since last satisfactory calibration.
  - Notify affected test owners and Quality Manager.
  - Raise nonconformance via Nonconformance & CAPA Workflow.

### 8. Generate Calibration Certificate

- Populate calibration certificate template with results, uncertainty,
  reference standards, environmental conditions, and metrologist identity.
- Certificate must meet ISO 17025 §7.8 requirements.

### 9. Update Equipment Register

- Record new calibration date, next due date, and certificate reference number.
- Update equipment status: "In Service", "Quarantined", or "Out of Service".

### 10. Apply Calibration Label

- Affix or update calibration status label on the instrument showing
  calibration date, due date, and certificate reference.

### 11. Notify Equipment Custodian

- Send notification confirming calibration complete and equipment status.
- If equipment was quarantined, notify custodian of resolution path.

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| External calibration required? | Dispatch to provider (Step 3) | Assign metrologist (Step 4) |
| Results within tolerance? | Generate certificate (Step 8) | Quarantine and assess impact (Step 7) |
| Reference standards current? | Proceed with calibration | Halt — recalibrate standards first |

## Failure Handling

- External provider overdue → automated reminder at configurable intervals.
- Calibration procedure failure → retry once, then escalate to Quality Manager.
- Database update failure → retry with idempotent write, notify IT on persistent failure.

## Prefect Workflow Stub

```yaml
flow:
  name: lims.calibration.cycle
  description: "Manage periodic calibration of equipment"
  schedule:
    cron: "0 6 * * 1"  # Weekly check on Mondays at 06:00
  retries: 2
  retry_delay_seconds: 60

tasks:
  - name: generate_due_list
    description: "Query equipment register for items approaching calibration due date"
    type: task

  - name: route_calibration
    description: "Determine in-house or external path for each item"
    type: task
    depends_on: [generate_due_list]

  - name: perform_calibration
    description: "Execute calibration and record results"
    type: task
    depends_on: [route_calibration]

  - name: evaluate_and_certify
    description: "Evaluate tolerance, generate certificate, update register"
    type: task
    depends_on: [perform_calibration]

  - name: notify_custodian
    description: "Notify equipment custodian of calibration outcome"
    type: task
    depends_on: [evaluate_and_certify]
```

## Cross-References

- Equipment Assurance Workflow → [`equipment-assurance.md`](equipment-assurance.md)
- Nonconformance & CAPA Workflow → [`nonconformance-capa.md`](nonconformance-capa.md)
- JTBD-03-02 — Calibrate equipment to traceable standards
- JTBD-03-03 — Manage calibration certificates
- JTBD-03-08 — Assess impact of out-of-tolerance equipment
- JTBD-04-01 — Maintain reference standard traceability
