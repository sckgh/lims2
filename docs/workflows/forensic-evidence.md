# Forensic Evidence Workflow

| Field | Value |
|---|---|
| **Workflow ID** | `lims.forensic.evidence` |
| **JTBD References** | JTBD-15-01 through JTBD-15-08, JTBD-08-02 through JTBD-08-06 |
| **Trigger** | Event — evidence submitted to facility |
| **Actors** | Evidence officer, forensic examiner, case reviewer, authorised signatory, submitting agency |

## Process Description

This is the most detailed workflow in the system due to stringent forensic
requirements under ISO 17025 and relevant forensic science standards.
It governs the complete evidence lifecycle: receipt, chain-of-custody,
secure storage, examination, case reporting, and return or disposal.
Every transfer of evidence must be recorded with unbroken chain of custody.

> **Security principle**: access control is verified at every evidence
> transfer point. Digital evidence must never be permanently altered.

## Steps

### 1. Evidence Receipt

- Verify tamper-evident seal integrity — record seal number and status.
- Check condition of evidence and packaging; note any anomalies.
- Photograph evidence in its received state.
- Log receipt: date, time, receiving officer, submitting agency and officer.

### 2. Assign Case Number and Unique Designator

- Generate a case number linked to the submitting agency's reference.
- Assign a unique designator to each item of evidence within the case.

### 3. Record in Chain of Custody Register

- Create chain-of-custody entry with:
  - Signature of receiving officer and submitting officer.
  - Date and time of transfer.
  - Description of each evidence item.
  - Seal status at time of transfer.
- Chain of custody must be unbroken and verifiable at any point.

### 4. Store in Secure Evidence Storage

- Place evidence in locked cabinets, safes, or vaults as appropriate.
- Record storage location in LIMS.
- Access restricted to authorised personnel only — log all access events.

### 5. Assign Forensic Examiner

- Allocate case to a competent, authorised forensic examiner.
- Verify examiner has no conflict of interest with the case.
- Send assignment notification with case details.

### 6. Evidence Examination

- Break tamper-evident seal — document seal number, date, time, person.
- Perform examination following the documented method.
- Record all observations contemporaneously:
  - Every stage dated and timed.
  - Examiner identity recorded at each step.
  - Indelible records (no erasure; corrections single-line struck through,
    initialled, and dated).

### 7. Re-seal Evidence After Examination

- Apply new tamper-evident seal.
- Record new seal number, sealer identity, date, and time.
- If evidence is sub-sampled, seal and label sub-samples individually.

### 8. Record Results

- Enter examination findings in the case record.
- All entries indelible — digital records must be append-only or version-
  controlled with full audit trail.
- Attach photographs, instrument data files, and supporting documentation.

### 9. Case Record Review

- An independent competent reviewer (not the examiner) reviews the complete
  case record for:
  - Completeness of documentation.
  - Correct application of method.
  - Logical consistency of findings and conclusions.
  - Chain of custody integrity.

### 10. Generate Forensic Case Report

- Populate the forensic case report template with:
  - Case reference, evidence descriptions, examination methods.
  - Findings, opinions (if within scope), and limitations.
  - Examiner and reviewer identities.

### 11. Authorised Signatory Approval

- **Human-in-the-loop gate**: workflow pauses for approval.
- Authorised signatory reviews the report and approves or returns with
  comments.

### 12. Evidence Return or Disposal

- Transfer evidence back to the submitting agency or to court.
- Update chain of custody: transferring officer, receiving officer,
  signatures, date, time, seal status.
- If disposal authorised: follow documented destruction procedure,
  witnessed and recorded.

### 13. Court Testimony Tracking

- If a forensic examiner is subpoenaed:
  - Record subpoena details (court, date, case reference).
  - Track testimony status (pending, completed, adjourned).
  - File any court-related correspondence with the case record.

## Security Gates

| Gate | Verification |
|---|---|
| Evidence receipt | Seal intact, identities confirmed, photographs taken |
| Evidence retrieval from storage | Access authorisation verified, access logged |
| Seal broken for examination | Documented with seal number, person, date/time |
| Evidence re-sealed | New seal recorded, sealer identity logged |
| Evidence transfer out | Chain of custody signed by both parties |

## Digital Evidence Requirements

- Working copies only — originals must not be permanently altered.
- Hash verification (e.g., SHA-256) before and after examination.
- All digital interactions logged with timestamps.

## Decision Points

| Decision | Yes Path | No Path |
|---|---|---|
| Seal intact on receipt? | Proceed | Record breach, photograph, notify submitting agency |
| Examiner has conflict of interest? | Reassign | Proceed with assignment |
| Case review identifies deficiencies? | Return to examiner for correction | Proceed to report generation |
| Evidence to be returned? | Execute return with chain of custody | Execute authorised disposal |

## Failure Handling

- Seal breach detected at any point → immediate notification to Quality
  Manager and submitting agency; raise nonconformance.
- Storage access anomaly → lock down storage area, investigate, audit trail.
- Digital hash mismatch → halt examination, escalate to Quality Manager.

## Prefect Workflow Stub

```yaml
flow:
  name: lims.forensic.evidence
  description: "Manage forensic evidence lifecycle with chain of custody"
  retries: 1
  retry_delay_seconds: 30

tasks:
  - name: receive_and_register
    description: "Log evidence receipt, verify seals, photograph, assign case number"
    type: task

  - name: secure_storage
    description: "Place evidence in secure storage and record location"
    type: task
    depends_on: [receive_and_register]

  - name: examine_evidence
    description: "Break seal, perform examination, re-seal, record results"
    type: task
    depends_on: [secure_storage]
    wait_for: human_input

  - name: review_and_report
    description: "Independent case review and forensic report generation"
    type: task
    depends_on: [examine_evidence]
    wait_for: human_approval

  - name: return_or_dispose
    description: "Transfer evidence with chain of custody or authorised disposal"
    type: task
    depends_on: [review_and_report]
    wait_for: human_approval
```

## Cross-References

- Sample Intake Workflow → [`sample-intake.md`](sample-intake.md) (Step 8)
- Nonconformance & CAPA Workflow → [`nonconformance-capa.md`](nonconformance-capa.md)
- JTBD-15-01 through JTBD-15-08 — Forensic evidence management
- JTBD-08-02 through JTBD-08-06 — Sample handling and chain of custody
