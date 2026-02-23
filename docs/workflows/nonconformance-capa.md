# Nonconformance & CAPA Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.quality.nonconformance-capa` |
| **JTBD References** | JTBD-14-05, JTBD-03-08 |
| **Trigger** | Event — nonconformance detected |
| **Actors** | Any staff member (raiser), supervisor, Quality Manager, action owners |

## Process Description

This workflow manages the lifecycle of nonconforming work from detection
through containment, investigation, corrective action, and closure. It is
triggered whenever a deviation from requirements is identified, including:
test failures, equipment out-of-tolerance findings, unsatisfactory PT results,
customer complaints, and internal or external audit findings. The process
aligns with ISO 17025 §7.10 and §8.7.

## Trigger Sources

| Source | Example |
|---|---|
| Test Execution Workflow | Anomalous or invalid test result |
| Calibration Cycle Workflow | Equipment found out-of-tolerance |
| Equipment Assurance Workflow | Intermediate check failure |
| Proficiency Testing Workflow | Unsatisfactory z-score (≥ 3.0) |
| Customer complaint | Result disputed or service failure |
| Internal / external audit | Finding of non-compliance |

## Steps

### 1. Record Nonconformance

- Create nonconformance record with:
  - Description of the nonconforming work or finding.
  - Date and time of detection.
  - Person who identified the issue.
  - Category (test result, equipment, PT, complaint, audit, other).
  - Severity assessment (minor / major / critical).

### 2. Immediate Containment

- **Halt** affected work immediately.
- Quarantine affected samples and/or equipment.
- Isolate any reports already in draft.
- Prevent release of potentially affected results.

### 3. Assess Impact

- Identify which results, reports, or samples are affected.
- Review work performed since the last known-good state.
- Document the scope of impact: number of samples, reports, customers.

### 4. Notify Affected Customers

- If results have already been reported to customers:
  - Notify each affected customer of the potential issue.
  - Issue corrected or amended reports as required.
  - Record all customer communications.

### 5. Root Cause Analysis

- Conduct structured root cause analysis using one or more techniques:
  - **5 Why** analysis
  - **Ishikawa** (fishbone) diagram
  - **Fault tree analysis**
- Document the analysis, contributing factors, and identified root cause.
- Distinguish between root cause and symptoms.

### 6. Define Corrective Action Plan

- For each identified root cause, define specific corrective actions.
- Assign an owner and target completion date for each action.
- Ensure actions address the root cause, not just the symptom.
- Quality Manager approves the corrective action plan.

### 7. Implement Corrective Actions

- Action owners execute their assigned corrective actions.
- Record evidence of implementation (updated procedures, retraining
  records, equipment repairs, etc.).

### 8. Verify Effectiveness

- After a defined period, verify that the corrective actions have been
  effective — the root cause has been eliminated and the nonconformance
  has not recurred.
- Evidence may include: subsequent PT results, audit follow-up,
  re-testing, equipment re-checks.

### 9. Close Nonconformance

- **Human-in-the-loop gate**: Quality Manager reviews the complete record
  and approves closure.
- Update nonconformance status to "Closed".
- Record closure date and approver.

### 10. Report to Management Review

- Include nonconformance trends, root cause categories, and corrective
  action effectiveness in management review inputs.
- Identify systemic issues requiring broader organisational action.

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| Results already reported to customer? | Notify customer (Step 4) | Contain internally |
| Root cause identified? | Define corrective actions (Step 6) | Expand investigation |
| Corrective actions effective? | Close nonconformance (Step 9) | Reopen, redefine actions |
| Systemic issue? | Escalate to management review | Close as isolated event |

## Failure Handling

- Containment not completed within 24 hours → automatic escalation to
  Quality Manager and laboratory director.
- Corrective action overdue → weekly reminders to action owner, escalation
  after configurable grace period.
- Closure rejected by Quality Manager → return to action owner with comments.

## Metrics

| Metric | Target |
|---|---|
| Time to containment | < 24 hours |
| Time to root cause analysis | < 10 business days |
| Time to closure | < 30 business days |
| Recurrence rate | 0% for same root cause |

## Prefect Workflow Stub

```yaml
flow:
  name: lims.quality.nonconformance-capa
  description: "Record, investigate, and resolve nonconformances"
  retries: 1
  retry_delay_seconds: 30

tasks:
  - name: record_and_contain
    description: "Log nonconformance, halt work, quarantine affected items"
    type: task

  - name: assess_impact
    description: "Identify affected results, reports, and customers"
    type: task
    depends_on: [record_and_contain]

  - name: root_cause_analysis
    description: "Structured investigation to identify root cause"
    type: task
    depends_on: [assess_impact]
    wait_for: human_input

  - name: implement_corrective_actions
    description: "Execute corrective actions and record evidence"
    type: task
    depends_on: [root_cause_analysis]
    wait_for: human_approval

  - name: verify_and_close
    description: "Verify effectiveness and obtain QM approval for closure"
    type: task
    depends_on: [implement_corrective_actions]
    wait_for: human_approval
```

## Cross-References

- Calibration Cycle Workflow → [`calibration-cycle.md`](calibration-cycle.md)
- Equipment Assurance Workflow → [`equipment-assurance.md`](equipment-assurance.md)
- Proficiency Testing Workflow → [`proficiency-testing.md`](proficiency-testing.md)
- Management Review Workflow → [`management-review.md`](management-review.md)
- JTBD-14-05 — Manage nonconforming work
- JTBD-03-08 — Assess impact of out-of-tolerance equipment
