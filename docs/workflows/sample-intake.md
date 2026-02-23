# Sample Intake Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.sample.intake` |
| **JTBD References** | JTBD-08-01, JTBD-09-01 |
| **Trigger** | Event — sample arrives at facility |
| **Actors** | Receiving officer, assigned technician, Quality Manager (forensic override) |

## Process Description

This workflow governs the receipt, registration, and storage of all samples
submitted to the laboratory. It ensures every sample is uniquely identified,
its condition documented, and the correct method and personnel assigned before
testing begins. For forensic samples, additional chain-of-custody steps are
invoked via the Forensic Evidence Workflow.

## Steps

### 1. Receive Sample

- Check physical condition of sample and container (damage, leakage, labelling).
- Log receipt: date, time, receiving officer identity.
- Record any deviations from expected condition.

### 2. Assign Unique Sample ID

- Generate sequential or coded sample identifier per naming convention.
- Affix label to sample container.

### 3. Register in LIMS

- Link sample to customer record.
- Record method(s) requested and testing priority (routine / urgent).
- Capture any customer-specified requirements or limits.

### 4. Verify Method Availability and Personnel Competence

- Confirm requested test method is within scope of accreditation.
- Check that at least one competent, authorised analyst is available.
- If method unavailable → notify customer, record decision.

### 5. Check Equipment Calibration Status

- Query equipment register for instruments required by the method.
- Confirm calibration is current (not expired, not quarantined).
- If equipment out-of-calibration → escalate to Equipment Assurance Workflow.

### 6. Store Sample per Requirements

- Determine storage conditions from method (temperature, light, security).
- Place sample in designated storage area.
- Record storage location in LIMS.

### 7. Notify Assigned Technician

- Send notification (email / in-app) to assigned analyst with sample details,
  method, priority, and due date.

### 8. Forensic Samples — Additional Steps

- Invoke Forensic Evidence Workflow (`lims.forensic.evidence`).
- Verify tamper-evident seal integrity and photograph.
- Apply evidence label with case number and unique designator.
- Record in chain-of-custody register.

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| Sample condition acceptable? | Proceed to registration | Record deviation, notify customer, await instruction |
| Method available? | Continue | Notify customer, hold or reject sample |
| Equipment calibrated? | Continue | Escalate to Equipment Assurance Workflow |
| Forensic sample? | Execute Step 8 | Skip to notification |

## Failure Handling

- Any step failure sends notification to the receiving officer and Quality Manager.
- Sample remains in "Pending" status until all steps complete successfully.

## Prefect Workflow Stub

```yaml
flow:
  name: lims.sample.intake
  description: "Register incoming sample end-to-end"
  retries: 2
  retry_delay_seconds: 30

tasks:
  - name: receive_and_log
    description: "Log sample receipt with condition check"
    type: task
    retries: 1

  - name: assign_sample_id
    description: "Generate and apply unique sample identifier"
    type: task
    depends_on: [receive_and_log]

  - name: register_in_lims
    description: "Create sample record with customer, method, priority"
    type: task
    depends_on: [assign_sample_id]

  - name: verify_method_and_personnel
    description: "Confirm method availability and analyst competence"
    type: task
    depends_on: [register_in_lims]

  - name: notify_technician
    description: "Send assignment notification to analyst"
    type: task
    depends_on: [verify_method_and_personnel]
```

## Cross-References

- Forensic Evidence Workflow → [`forensic-evidence.md`](forensic-evidence.md)
- Equipment Assurance Workflow → [`equipment-assurance.md`](equipment-assurance.md)
- JTBD-08-01 — Register sample on receipt
- JTBD-09-01 — Select and validate test method
