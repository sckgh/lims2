# Technical Records

**ISO 17025 Clause**: §7.5

**Source Specs**:
- [ISO-IEC-17025-Standard-Application-Document.pdf](/specs/ISO-IEC-17025-Standard-Application-Document.pdf)
- [Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf](/specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf)
- [Forensic-Operations-Module.pdf](/specs/Forensic-Operations-Module.pdf)

This section addresses the creation, management, and protection of technical
records. Records must be indelible, attributable, and sufficient for another
competent person to repeat the activity or evaluate the results. Special
requirements apply to forensic case records and remotely stored test records.

---

### JTBD-09-01: Record Personnel at Critical Steps

**Job Statement**: "When critical steps in a test or calibration procedure are performed, I want to record the identity of each staff member involved, so I can demonstrate accountability and enable investigation if results are questioned."

**ISO 17025 Clause**: §7.5.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Laboratory Analyst, Technical Manager

**Acceptance Criteria**:
- Critical steps within each procedure are defined and flagged in the method record
- Personnel identity is captured at each critical step (electronically or manually)
- Records include information specified in the method, contractual documents, and statutory regulations
- Personnel records are linked to competency and training records

**Logging & Audit Requirements**:
- Log personnel identity at each critical step with timestamp and step reference
- Log any substitution of personnel at a critical step with authorisation

**Related Workflows**: Test Execution, Competency Management

**Related Notebooks**: N/A

---

### JTBD-09-02: Ensure Indelible Records

**Job Statement**: "When recording test or calibration data, I want all entries to be indelible and any changes to preserve the original value with attribution and dating, so I can maintain data integrity and satisfy audit requirements."

**ISO 17025 Clause**: §7.5.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Laboratory Analyst, Quality Manager

**Acceptance Criteria**:
- All records are stored in a manner that prevents amendment or loss of original data
- When original data is changed, the original value remains visible (strikethrough or versioning)
- Every change is attributed to a specific person and dated
- Electronic records use controls equivalent to manual indelibility (e.g., audit trail, append-only storage)

**Logging & Audit Requirements**:
- Log all data entries with author, timestamp, and entry value
- Log all amendments with original value, new value, reason, person, and datetime

**Related Workflows**: Data Entry, Record Review, Audit Trail Management

**Related Notebooks**: N/A

---

### JTBD-09-03: Maintain Forensic Case Records

**Job Statement**: "When working on a forensic case, I want to maintain all documentation under a unique case designator with sufficient detail for another competent person to evaluate and interpret the work, so I can support the integrity and defensibility of forensic conclusions."

**ISO 17025 Clause**: §7.5

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Forensic Analyst, Case Manager, Quality Manager

**Acceptance Criteria**:
- Each case has a unique designator with all documentation filed under it
- Records support conclusions such that another competent person can evaluate and interpret them
- Records include: dates and times of each analysis stage, identities of all analysts and reviewers, and total page count
- Electronically-generated records include a printed unique identifier and analyst name or initials

**Logging & Audit Requirements**:
- Log case record creation, modification, and review events with personnel and timestamps
- Log page count at each finalisation milestone

**Related Workflows**: Case Management, Forensic Examination, Peer Review

**Related Notebooks**: N/A

---

### JTBD-09-04: Manage Remote Test Records

**Job Statement**: "When test records are temporarily stored on remote systems during testing, I want to ensure they are transferred to the facility's central repository promptly and that confidentiality, integrity, and availability are maintained while remote, so I can comply with the single-repository requirement."

**ISO 17025 Clause**: §7.5.1

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, IT Administrator, Quality Manager

**Acceptance Criteria**:
- No records are kept permanently on remote systems; the facility's central repository is the single point for all test records
- Temporary remote storage is time-limited with defined maximum durations
- Confidentiality, integrity, and availability controls are applied to remotely stored records
- Transfer to the central repository is verified and the remote copy is securely removed

**Logging & Audit Requirements**:
- Log remote storage events with system identifier, duration, and security controls applied
- Log transfer to central repository with verification status and remote copy deletion confirmation

**Related Workflows**: Test Execution (Remote), Data Migration, Information Security

**Related Notebooks**: N/A

---

### JTBD-09-05: Identify Test Tools in Records

**Job Statement**: "When recording test activities, I want to uniquely identify every test tool used by name, supplier, and version number at minimum, so I can ensure reproducibility and traceability of test results."

**ISO 17025 Clause**: §7.5

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, Laboratory Analyst

**Acceptance Criteria**:
- Every test tool referenced in a record is identified with at minimum: name, supplier, and version number
- Tool identification is linked to the facility's equipment/tool register
- Changes in tool version during a test engagement are recorded

**Logging & Audit Requirements**:
- Log test tool usage per test record with tool identifier, name, supplier, and version
- Log any tool version changes during an active engagement

**Related Workflows**: Test Execution, Equipment Management

**Related Notebooks**: N/A

---

### JTBD-09-06: Record Rejected Results

**Job Statement**: "When a test result is rejected due to instrument failure, off-scale reading, or falling outside acceptance criteria, I want to record the rejection with its reason, so I can maintain a complete record and support investigation of systematic issues."

**ISO 17025 Clause**: §7.5

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Laboratory Analyst, Technical Manager

**Acceptance Criteria**:
- Rejected results are retained in the record and clearly marked as rejected
- Reason for rejection is recorded (e.g., instrument failure, off-scale, outside acceptance criteria)
- Rejected results are included in trend analysis for identifying systematic issues
- Re-test decisions following rejection are documented and authorised

**Logging & Audit Requirements**:
- Log rejection event with result value, rejection reason, personnel, and timestamp
- Log any subsequent re-test decision with authorisation

**Related Workflows**: Test Execution, Nonconformance Management, Trend Analysis

**Related Notebooks**: N/A
