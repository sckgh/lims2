# Management Review Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.quality.management-review` |
| **JTBD References** | JTBD-14-02, JTBD-14-03, JTBD-14-07 |
| **Trigger** | Scheduled — at least annually per ISO 17025 §8.1.1 |
| **Actors** | Laboratory director, Quality Manager, technical managers, senior staff |

## Process Description

This workflow orchestrates the annual (or more frequent) management review
required by ISO 17025 §8.1. It ensures that all mandatory review inputs are
collected, the review meeting is conducted and documented, outputs are
actioned, and records are retained. The review evaluates the continuing
suitability, adequacy, and effectiveness of the management system.

## Steps

### 1. Prepare Review Inputs

Collect and compile data for all mandatory and supplementary inputs:

| Input | Source |
|---|---|
| Internal audit results and status | Audit schedule and reports |
| Proficiency testing results and trends | PT Workflow records |
| Nonconformance trends and CAPA effectiveness | NC/CAPA Workflow records |
| Customer feedback and complaints | Customer database, complaint register |
| Resource adequacy (personnel, equipment, facilities) | HR records, equipment register |
| Risk register and opportunity assessment | Risk register |
| Improvement actions from previous reviews | Previous management review minutes |
| Changes in internal or external issues | Regulatory updates, scope changes |
| Supplier performance | Supplier evaluation records |

### 2. Schedule Management Review Meeting

- Set date, time, and venue (or virtual meeting link).
- Distribute compiled review inputs to attendees with adequate lead time
  (minimum 2 weeks recommended).
- Confirm attendance of required participants.

### 3. Conduct Review

- Work through each review input systematically.
- Document discussions, conclusions, and decisions for each item.
- Evaluate the effectiveness of the management system as a whole.
- Identify areas requiring improvement or additional resources.

### 4. Generate Review Outputs

Document the following outputs from the review:

- **Improvement actions** — specific, measurable actions to improve the
  management system or laboratory operations.
- **Resource needs** — personnel, equipment, training, or facility
  requirements identified.
- **Policy changes** — any updates to quality policy, objectives, or
  documented procedures.
- **Scope changes** — additions to or reductions in scope of accreditation.

### 5. Assign Action Owners and Due Dates

- For each improvement action, assign a responsible owner.
- Set a realistic target completion date.
- Record assignments in the LIMS action tracking system.

### 6. Track Action Completion

- Monitor progress of assigned actions at regular intervals.
- Send automated reminders for approaching and overdue actions.
- Escalate overdue actions to the laboratory director.

### 7. Verify Internal Audit Coverage

- Confirm that internal audits conducted during the review period cover
  all clauses of ISO 17025.
- Identify any gaps in audit coverage and schedule additional audits
  as needed to achieve full coverage within the 12-month cycle.

### 8. Archive Management Review Records

- Store all review inputs, minutes, outputs, and action records.
- Minimum retention period: **4 years** (or longer if required by
  regulation or contract).
- Records must be retrievable for NATA assessment or customer audit.

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| All mandatory inputs compiled? | Proceed to meeting | Delay meeting, assign data collection |
| Improvement action required? | Assign owner and due date | Document "no action needed" with rationale |
| Full ISO 17025 audit coverage achieved? | Record compliance | Schedule gap audits |
| Previous review actions completed? | Close actions | Escalate or extend due dates |

## Failure Handling

- Review not conducted within 12 months → NATA compliance risk alert
  to laboratory director.
- Mandatory input data unavailable → document the gap, schedule data
  collection, note in review minutes.
- Action completion overdue beyond grace period → escalation chain:
  action owner → their manager → laboratory director.

## Review Frequency

While the minimum is annual, the laboratory may choose to conduct
management reviews more frequently (e.g., semi-annually or quarterly)
based on:
- Volume and severity of nonconformances.
- Significant changes in scope, personnel, or external requirements.
- Findings from NATA assessments or customer audits.

## Prefect Workflow Stub

```yaml
flow:
  name: lims.quality.management-review
  description: "Prepare, conduct, and track annual management review"
  schedule:
    cron: "0 9 1 11 *"  # Annually on 1 November at 09:00
  retries: 1
  retry_delay_seconds: 60

tasks:
  - name: compile_review_inputs
    description: "Collect audit, PT, NC, feedback, and resource data"
    type: task

  - name: schedule_meeting
    description: "Set date, distribute inputs, confirm attendees"
    type: task
    depends_on: [compile_review_inputs]

  - name: conduct_and_document
    description: "Facilitate review, record decisions and outputs"
    type: task
    depends_on: [schedule_meeting]
    wait_for: human_input

  - name: assign_and_track_actions
    description: "Create action items with owners and due dates"
    type: task
    depends_on: [conduct_and_document]

  - name: archive_records
    description: "Store all review records per retention policy"
    type: task
    depends_on: [assign_and_track_actions]
```

## Cross-References

- Nonconformance & CAPA Workflow → [`nonconformance-capa.md`](nonconformance-capa.md)
- Proficiency Testing Workflow → [`proficiency-testing.md`](proficiency-testing.md)
- Calibration Cycle Workflow → [`calibration-cycle.md`](calibration-cycle.md)
- Equipment Assurance Workflow → [`equipment-assurance.md`](equipment-assurance.md)
- JTBD-14-02 — Conduct management review
- JTBD-14-03 — Track improvement actions
- JTBD-14-07 — Verify audit coverage of ISO 17025
