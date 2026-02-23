# LIMS — Jobs To Be Done Framework

## Introduction

This **Jobs To Be Done (JTBD)** framework defines the core jobs that laboratory
personnel, quality managers, and system administrators need to accomplish using
the Laboratory Information Management System (LIMS).

Every job in this framework is derived from **NATA accreditation criteria** and
**ISO/IEC 17025:2017 — General requirements for the competence of testing and
calibration laboratories**. Together, these documents establish the mandatory
capabilities the LIMS must deliver to maintain accreditation and ensure
technically valid results.

The JTBD approach keeps the focus on *outcomes* rather than features. Each job
statement captures a real situation faced by laboratory staff, the motivation
behind the action, and the expected outcome that satisfies both operational needs
and compliance obligations.

---

## How to Read a JTBD

Each JTBD file in this directory follows a consistent structure. The sections
are explained below.

### Job Statement

Every job is expressed in the canonical form:

> **"When** [situation], **I want to** [motivation], **so I can** [expected outcome].**"**

This format ensures that context, intent, and value are explicit for every
requirement.

### ISO 17025 Clause

Lists the specific clause(s) of ISO/IEC 17025:2017 that the job satisfies.
A single job may map to multiple clauses when responsibilities overlap.

### Source Spec

Identifies which NATA document(s) drive the requirement — for example, NATA
General Accreditation Criteria or field-specific application documents.

### Actors

Names the role(s) that perform or are responsible for the job. See the
[Actors Glossary](#actors-glossary) below for definitions.

### Acceptance Criteria

Defines the measurable conditions that must be met for the job to be considered
done correctly. These criteria are written so that they can be directly
translated into automated tests or audit checklists.

### Logging / Audit Requirements

Specifies what events, data changes, or decisions must be captured in an
immutable audit log to satisfy ISO 17025 clause 8.4 (Control of records) and
NATA traceability expectations.

### Related Workflows

Links to workflow definitions (in `docs/workflows/`) that orchestrate the
steps involved in completing the job.

### Related Notebooks

Links to Jupyter notebook specifications (in `specs/notebooks/`) that
provide executable examples, data-validation logic, or exploratory analysis
supporting the job.

---

## Document Index

| #  | Filename                                       | Domain                              | ISO 17025 Clause(s)          |
|----|------------------------------------------------|--------------------------------------|------------------------------|
| 00 | `00-jtbd-structure.md`                         | Framework & Structure                | —                            |
| 01 | `01-sample-registration.md`                    | Sample Management                    | 7.4, 7.8                     |
| 02 | `02-sample-tracking.md`                        | Sample Management                    | 7.4, 7.5                     |
| 03 | `03-test-execution.md`                         | Testing & Analysis                   | 7.2, 7.6                     |
| 04 | `04-result-review-authorisation.md`            | Results & Reporting                  | 7.7, 7.8                     |
| 05 | `05-report-generation.md`                      | Results & Reporting                  | 7.8                          |
| 06 | `06-equipment-calibration.md`                  | Equipment Management                 | 6.4, 6.5                     |
| 07 | `07-equipment-maintenance.md`                  | Equipment Management                 | 6.4                          |
| 08 | `08-reagent-reference-material.md`             | Consumables & Materials              | 6.4, 6.6                     |
| 09 | `09-method-validation.md`                      | Method Management                    | 7.2                          |
| 10 | `10-measurement-uncertainty.md`                | Quality & Metrology                  | 7.6                          |
| 11 | `11-internal-audit.md`                         | Quality Management                   | 8.8                          |
| 12 | `12-nonconformance-corrective-action.md`       | Quality Management                   | 8.7, 8.9                     |
| 13 | `13-document-control.md`                       | Document & Record Control            | 8.2, 8.3, 8.4                |
| 14 | `14-personnel-competency.md`                   | Human Resources & Training           | 6.2                          |
| 15 | `15-chain-of-custody.md`                       | Forensic & Legal                     | 7.4, 7.5                     |

---

## Actors Glossary

| Actor                  | Description                                                                                                        |
|------------------------|--------------------------------------------------------------------------------------------------------------------|
| **Lab Technician**     | Performs day-to-day testing, records observations, and operates laboratory instruments.                             |
| **Quality Manager**    | Oversees the quality management system, manages audits, and ensures ongoing compliance with ISO 17025 and NATA.    |
| **Lab Director**       | Has overall responsibility for laboratory operations, resource allocation, and strategic decisions.                 |
| **Authorised Signatory** | Authorised by NATA to approve and sign test reports and calibration certificates.                               |
| **Equipment Custodian** | Responsible for scheduling and documenting calibration, maintenance, and performance checks of laboratory equipment. |
| **Forensic Examiner**  | Conducts forensic analyses with strict chain-of-custody controls and prepares evidence for legal proceedings.       |
| **IT Administrator**   | Manages LIMS infrastructure, user access, system integrations, backups, and security controls.                     |
| **External Auditor**   | Representatives from NATA or other accreditation bodies who assess compliance during surveillance or reassessment.  |

---

## Cross-Cutting Concerns

Two concerns appear throughout every JTBD file and are intentionally **not**
isolated into standalone jobs. They are woven into each job's acceptance
criteria and logging requirements instead.

### Logging & Auditing

ISO 17025 clause 8.4 requires that records are controlled, identifiable, and
retrievable. The LIMS must maintain an **immutable audit trail** that captures:

- Who performed the action (user identity and role).
- What changed (before and after values).
- When the change occurred (UTC timestamp).
- Why the change was made (reason or linked workflow step).

Every JTBD file specifies its own logging requirements under the
**Logging / Audit Requirements** section.

### Workflow Orchestration

Many jobs span multiple actors and systems. Workflow definitions (stored in
`docs/workflows/`) codify the sequencing, branching, and approval gates for
these multi-step processes. Each JTBD file links to its relevant workflows
under the **Related Workflows** section.

---

## Conventions

- **File naming**: `NN-short-description.md` where `NN` is a zero-padded
  sequence number.
- **Cross-references**: Use relative markdown links between JTBD files,
  workflow documents, and notebook specs.
- **Versioning**: All JTBD documents are version-controlled alongside the LIMS
  source code. Changes follow the same pull-request review process.

---

## References

- **ISO/IEC 17025:2017** — General requirements for the competence of testing
  and calibration laboratories.
- **NATA General Accreditation Criteria** — Baseline requirements for all
  NATA-accredited facilities.
- **NATA Technical Accreditation Criteria** — Field-specific criteria applicable
  to the laboratory's scope of accreditation.

---

*This document is maintained as part of the LIMS project. For questions or
contributions, open an issue or submit a pull request.*
