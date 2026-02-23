# Metrological Traceability

**ISO 17025 Clause**: §6.5  
**Source Spec**: `specs/Metrological-Traceability.pdf`, `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`  

This file defines the jobs related to establishing and maintaining metrological traceability
within a NATA/ISO 17025 accredited facility. These jobs ensure that all measurement results
can be related to a stated reference through an unbroken chain of calibrations.

---

### JTBD-04-01: Establish Metrological Traceability Chain

**Job Statement**: "When performing measurements that contribute to test or calibration results, I want to ensure all measurements are traceable to SI units through an unbroken chain of calibrations, so I can demonstrate measurement validity and satisfy ISO 17025 traceability requirements."

**ISO 17025 Clause**: §6.5.1

**Source Spec**: `specs/Metrological-Traceability.pdf`

**Actors**: Metrologist, Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Each measurement result is linked to an unbroken chain of calibrations to SI units
- Calibrations in the chain are from NATA-accredited, MRA partner, or NMI facilities
- Traceability chains are documented and reviewable for each measurement capability
- Gaps in the traceability chain are identified and flagged for resolution

**Logging & Audit Requirements**:
- Traceability chain documentation is version-controlled and audit-logged
- Changes to calibration providers are recorded with justification
- Traceability reviews are logged with date, reviewer, and outcome

**Related Workflows**: Traceability Review, Calibration Provider Assessment

**Related Notebooks**: N/A

---

### JTBD-04-02: Manage Calibration Services Subject to Peer Review

**Job Statement**: "When calibration services are subject to peer review, I want to ensure traceability is established from NATA-accredited, MRA partner, or NMI sources, so I can meet the heightened traceability requirements for peer-reviewed calibrations."

**ISO 17025 Clause**: §6.5.2

**Source Spec**: `specs/Metrological-Traceability.pdf`

**Actors**: Metrologist, Quality Manager

**Acceptance Criteria**:
- Calibration services under peer review use only accredited, MRA, or NMI sources
- Source accreditation status is verified before each calibration engagement
- Records clearly identify which calibrations are subject to peer review
- Non-compliant traceability sources are rejected and documented

**Logging & Audit Requirements**:
- Calibration source verification is logged with accreditation reference and date
- Peer review status assignment is audit-logged per calibration service

**Related Workflows**: Calibration Source Verification, Peer Review Classification

**Related Notebooks**: N/A

---

### JTBD-04-03: Manage Calibration Services NOT Subject to Peer Review

**Job Statement**: "When managing calibration services not subject to peer review, I want to apply the appropriate traceability rules which differ from peer-reviewed services, so I can maintain correct traceability without over- or under-applying requirements."

**ISO 17025 Clause**: §6.5.2

**Source Spec**: `specs/Metrological-Traceability.pdf`

**Actors**: Metrologist, Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Non-peer-reviewed calibrations are identified and classified separately
- Applicable traceability rules for non-peer-reviewed services are documented
- Calibration providers meet the relevant (potentially different) competence criteria
- Records distinguish between peer-reviewed and non-peer-reviewed calibration services

**Logging & Audit Requirements**:
- Classification of calibration services (peer-reviewed vs. not) is audit-logged
- Provider competence assessments for non-peer-reviewed services are recorded

**Related Workflows**: Calibration Service Classification, Provider Assessment

**Related Notebooks**: N/A

---

### JTBD-04-04: Manage Certified Reference Materials

**Job Statement**: "When using reference materials for quality control or method validation, I want to source certified reference materials (CRMs) from accredited producers and maintain records of certificates and expiry, so I can ensure measurement accuracy and traceability of reference values."

**ISO 17025 Clause**: §6.5.3

**Source Spec**: `specs/Metrological-Traceability.pdf`

**Actors**: Quality Manager, Laboratory Technician, Procurement Officer

**Acceptance Criteria**:
- CRMs are sourced from accredited reference material producers where available
- CRM certificates are stored and linked to the material record
- Expiry dates are tracked with automated alerts before expiration
- Expired or compromised CRMs are quarantined and removed from use
- CRM usage is recorded against specific test batches or calibration events

**Logging & Audit Requirements**:
- CRM receipt, storage, usage, and disposal events are audit-logged
- Certificate uploads and expiry alert acknowledgements are recorded
- Quarantine actions for expired CRMs are logged

**Related Workflows**: CRM Procurement, CRM Inventory Management, CRM Expiry Review

**Related Notebooks**: N/A

---

### JTBD-04-05: Handle Non-SI Traceability

**Job Statement**: "When SI traceability is not technically possible for certain measurements, I want to document and justify alternative traceability approaches, so I can demonstrate that appropriate traceability is maintained even when SI units are not applicable."

**ISO 17025 Clause**: §6.5.3

**Source Spec**: `specs/Metrological-Traceability.pdf`

**Actors**: Metrologist, Quality Manager, Technical Manager

**Acceptance Criteria**:
- Measurements lacking SI traceability are identified and documented
- Alternative traceability approaches are formally justified and approved
- Accepted alternatives include consensus standards, agreed methods, or specified procedures
- Non-SI traceability approaches are reviewed periodically for continued appropriateness

**Logging & Audit Requirements**:
- Non-SI traceability justifications are version-controlled and audit-logged
- Approval of alternative approaches is recorded with approver and date
- Periodic reviews are logged with outcomes

**Related Workflows**: Traceability Exception Request, Alternative Traceability Review

**Related Notebooks**: N/A

---

### JTBD-04-06: Validate Test Tool Traceability (Software Testing)

**Job Statement**: "When validating software test tools and methods of test (MOT), I want to establish traceability to international standards of test tool equivalence, so I can demonstrate that software testing tools produce reliable and comparable results."

**ISO 17025 Clause**: §6.5 (Software Testing Annex)

**Source Spec**: `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`

**Actors**: Software Test Engineer, Metrologist, Quality Manager

**Acceptance Criteria**:
- MOT and test tools are validated with traceability to international standards
- When SI units are not relevant, reference implementations are used for traceability
- Validation records document the traceability path for each test tool
- Re-validation is triggered when test tools are updated or replaced

**Logging & Audit Requirements**:
- Test tool validation events are audit-logged with traceability references
- Reference implementation details are recorded and version-controlled
- Re-validation triggers and outcomes are logged

**Related Workflows**: Test Tool Validation, Reference Implementation Management

**Related Notebooks**: N/A
