# Equipment Assurance Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.equipment.assurance` |
| **JTBD References** | JTBD-03-01, JTBD-03-05, JTBD-03-06, JTBD-03-10 |
| **Trigger** | Scheduled — per checking intervals in General Equipment Table |
| **Actors** | Analyst, equipment custodian, Quality Manager |

## Process Description

This workflow manages intermediate (between-calibration) checks that verify
equipment continues to perform within acceptable limits. Check types and
frequencies are defined in the General Equipment Table. When checks fail,
the workflow triggers quarantine, impact assessment, and nonconformance
processes.

## Steps

### 1. Generate Equipment Check Schedule

- Query the General Equipment Table for check intervals (monthly, quarterly,
  or per-use, depending on equipment type).
- Produce a schedule of upcoming checks for the current period.

### 2. Assign Checks to Personnel

- Allocate each check to a competent, authorised person.
- Send notification with check procedure, equipment ID, and due date.

### 3. Perform Intermediate Checks

- Execute the prescribed check procedure. Common examples:
  - **Balances**: repeatability test, eccentric loading, single-point check
    with a verified check weight.
  - **Thermometers / probes**: comparison against reference at one or more points.
  - **Pipettes**: gravimetric check at nominal volume.
  - **pH meters**: buffer verification, slope check.
- Record all readings and environmental conditions.

### 4. Record Results in LIMS

- Enter check results against the equipment record.
- Attach any supporting data files or photographs.

### 5. Evaluate Against Acceptance Criteria

- Compare results to documented acceptance limits for the check type.
- Determine pass/fail status.

### 6. Check Failure Handling

- If the check fails:
  - **Quarantine** the equipment immediately — update status in LIMS.
  - Assess impact on results produced since the last satisfactory check.
  - Raise a nonconformance via Nonconformance & CAPA Workflow.
  - Notify equipment custodian and Quality Manager.

### 7. Balance-Specific Analysis

- For balances, calculate the **limit of performance (LOP)** from
  repeatability data.
- Determine the **minimum mass** that can be weighed to meet required
  measurement uncertainty.
- Link to the Jupyter analysis notebook for detailed calculations:
  `notebooks/balance-performance.ipynb`.

### 8. Update Equipment Status

- Mark equipment as "Checked — In Service" or "Quarantined" based on results.
- Record check date and next check due date.

### 9. Generate Check Report

- Populate the equipment check report template with results, acceptance
  criteria, evaluator identity, and date.
- Archive per retention policy.

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| Check results within acceptance criteria? | Update status, proceed | Quarantine, impact assessment, nonconformance |
| Balance equipment? | Perform LOP and minimum mass calculation (Step 7) | Skip to Step 8 |
| Impact on reported results? | Notify affected customers, recall reports | Document assessment, no further action |

## Failure Handling

- Missed check deadline → automated escalation to equipment custodian and
  Quality Manager after configurable grace period.
- Data entry failure → idempotent retry, notify IT on persistent failure.
- Notification failure → retry with fallback channel (email → Teams).

## Prefect Workflow Stub

```yaml
flow:
  name: lims.equipment.assurance
  description: "Perform and evaluate intermediate equipment checks"
  schedule:
    cron: "0 7 1 * *"  # Monthly on the 1st at 07:00
  retries: 2
  retry_delay_seconds: 30

tasks:
  - name: generate_check_schedule
    description: "Build list of equipment checks due this period"
    type: task

  - name: assign_and_notify
    description: "Assign checks to personnel and send notifications"
    type: task
    depends_on: [generate_check_schedule]

  - name: record_and_evaluate
    description: "Record check results and evaluate against acceptance criteria"
    type: task
    depends_on: [assign_and_notify]
    wait_for: human_input

  - name: handle_failures
    description: "Quarantine equipment and raise nonconformance if check fails"
    type: task
    depends_on: [record_and_evaluate]
    condition: "check_result == 'fail'"

  - name: generate_report
    description: "Produce equipment check report and update register"
    type: task
    depends_on: [record_and_evaluate]
```

## Cross-References

- Calibration Cycle Workflow → [`calibration-cycle.md`](calibration-cycle.md)
- Nonconformance & CAPA Workflow → [`nonconformance-capa.md`](nonconformance-capa.md)
- Jupyter notebook — `notebooks/balance-performance.ipynb`
- JTBD-03-01 — Maintain equipment register
- JTBD-03-05 — Perform intermediate checks
- JTBD-03-06 — Evaluate equipment performance trends
- JTBD-03-10 — Determine minimum weighing mass
