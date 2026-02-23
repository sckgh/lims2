# Sample & Evidence Handling

**ISO 17025 Clause**: §7.4

**Source Specs**:
- [Forensic-Operations-Module.pdf](/specs/Forensic-Operations-Module.pdf)
- [Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf](/specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf)

This section covers the receipt, identification, handling, protection, storage,
retention, and disposal of test and calibration items. For forensic contexts,
chain of custody, tamper-proofing, and evidence integrity requirements apply.
Software test items require special handling to prevent unintended modification.

---

### JTBD-08-01: Receive and Register Samples

**Job Statement**: "When a test or calibration item arrives at the facility, I want to inspect its condition, record any anomalies, and assign a unique identifier, so I can ensure traceability from receipt through to reporting."

**ISO 17025 Clause**: §7.4.1

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Sample Coordinator, Laboratory Analyst

**Acceptance Criteria**:
- Each received item is inspected and its condition documented at intake
- A unique identifier is assigned and linked to the test request
- Anomalies or damage observed at receipt are recorded with photographs where appropriate
- Receipt is acknowledged to the submitting party

**Logging & Audit Requirements**:
- Log receipt event with item identifier, receiving personnel, datetime, and condition notes
- Log any anomalies with description and associated evidence (e.g., photos)

**Related Workflows**: Test Request Intake, Chain of Custody

**Related Notebooks**: N/A

---

### JTBD-08-02: Maintain Chain of Custody

**Job Statement**: "When evidence or samples are transferred between personnel or locations, I want to record every transfer with signature, date, time, and item description, so I can demonstrate an unbroken chain of custody under facility control."

**ISO 17025 Clause**: §7.4

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Laboratory Analyst, Evidence Custodian, Sample Coordinator

**Acceptance Criteria**:
- Every transfer of an item is recorded with: signature (or electronic equivalent), date, time, and item description
- The facility maintains control over the chain at all times
- Chain of custody records are immutable and tamper-evident
- Gaps in the chain are flagged as nonconformances

**Logging & Audit Requirements**:
- Log each custody transfer with relinquishing party, receiving party, datetime, and item details
- Log any break or anomaly in the chain as a nonconformance event

**Related Workflows**: Sample Registration, Evidence Transfer, Nonconformance Management

**Related Notebooks**: N/A

---

### JTBD-08-03: Label and Identify Evidence

**Job Statement**: "When individual evidence items are received, I want to mark each with a unique identification directly on the item or its proximal container, so I can prevent misidentification throughout the examination process."

**ISO 17025 Clause**: §7.4

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Evidence Custodian, Laboratory Analyst

**Acceptance Criteria**:
- Each item is marked with a unique identifier directly on the item where possible
- If the item cannot be marked, the proximal container is marked instead
- Labelling on caps or lids alone is NOT acceptable
- Label integrity is verified at each custody transfer

**Logging & Audit Requirements**:
- Log labelling event with item identifier, label location, and personnel
- Log any re-labelling with reason and authorisation

**Related Workflows**: Sample Registration, Chain of Custody

**Related Notebooks**: N/A

---

### JTBD-08-04: Seal Samples/Evidence

**Job Statement**: "When evidence items require tamper-proofing, I want to seal them so that contents cannot escape or be contaminated and any opening results in obvious damage, so I can demonstrate that evidence integrity has been maintained."

**ISO 17025 Clause**: §7.4

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Evidence Custodian, Laboratory Analyst

**Acceptance Criteria**:
- Items are sealed using approved tamper-evident methods
- Opening a sealed item results in obvious, visible damage to the seal
- Tamper-evident tape is not required if tampering is otherwise detectable
- Seal integrity is checked and recorded at each custody transfer

**Logging & Audit Requirements**:
- Log sealing event with seal type, item identifier, and personnel
- Log seal-break events with reason, authorising person, and re-seal details

**Related Workflows**: Chain of Custody, Evidence Examination

**Related Notebooks**: N/A

---

### JTBD-08-05: Store Samples/Evidence Securely

**Job Statement**: "When samples or evidence require overnight or long-term storage, I want to place them in locked cabinets, vaults, or rooms with controlled access, so I can prevent unauthorised access or tampering."

**ISO 17025 Clause**: §7.4

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Evidence Custodian, Facility Manager

**Acceptance Criteria**:
- Secure storage is provided via locked cabinets, vaults, or dedicated rooms
- During active examination, evidence may remain out only if the area is secure and access is controlled
- Containers are closed for overnight storage regardless of examination status
- Access to storage areas is restricted and logged

**Logging & Audit Requirements**:
- Log storage placement and retrieval events with item, location, personnel, and datetime
- Log access to secure storage areas

**Related Workflows**: Chain of Custody, Facility Access Control

**Related Notebooks**: N/A

---

### JTBD-08-06: Protect Digital Evidence Integrity

**Job Statement**: "When handling electronically recorded evidence, I want to ensure it is not subjected to any process that causes permanent alteration, so I can preserve the original digital evidence in its authentic state."

**ISO 17025 Clause**: §7.4

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Digital Forensic Analyst, Evidence Custodian

**Acceptance Criteria**:
- Digital evidence is write-protected or handled via verified forensic copies
- No process that causes permanent alteration is applied to original digital evidence
- Hash values or equivalent integrity checks are recorded at intake and verified before use
- Working copies are clearly distinguished from originals

**Logging & Audit Requirements**:
- Log integrity verification events with hash algorithm, hash value, and verifier
- Log any access to original digital evidence with purpose and personnel

**Related Workflows**: Digital Evidence Acquisition, Chain of Custody

**Related Notebooks**: N/A

---

### JTBD-08-07: Handle Software Test Items

**Job Statement**: "When a software test item is received, I want to manage it so that interactions between the test item, test tools, and environment do not cause unintended modifications, and an unmodified version is always available, so I can ensure test results reflect the true state of the software."

**ISO 17025 Clause**: §7.4.1, §7.4.2

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, Configuration Manager

**Acceptance Criteria**:
- Unintended changes from installation or testing interactions are identified and mitigated
- An unmodified version of the test item is always retained and accessible
- Copies may be used for testing if they are traceable to the original and controlled (e.g., via version control system)
- Test environment configuration is documented alongside the test item record

**Logging & Audit Requirements**:
- Log test item receipt with version, source, and integrity verification
- Log any modifications (intended or detected) to the test item during testing

**Related Workflows**: Test Item Registration, Version Control, Test Execution

**Related Notebooks**: N/A

---

### JTBD-08-08: Manage Sample Disposal

**Job Statement**: "When the retention period for a sample or evidence item has expired, I want to follow documented procedures for secure disposal or return, so I can ensure regulatory compliance and prevent unauthorised retention of materials."

**ISO 17025 Clause**: §7.4

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Sample Coordinator, Evidence Custodian, Quality Manager

**Acceptance Criteria**:
- Disposal or return procedures are defined and approved for each sample type
- Retention periods are tracked and expiry notifications are generated
- Disposal method is appropriate to the sample type (e.g., secure destruction for sensitive items)
- Return to submitting party is documented with acknowledgement of receipt

**Logging & Audit Requirements**:
- Log disposal or return event with method, item identifier, authorising person, and datetime
- Log confirmation of destruction or return acknowledgement

**Related Workflows**: Sample Retention Management, Chain of Custody

**Related Notebooks**: N/A
