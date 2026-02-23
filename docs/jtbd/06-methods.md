# Methods — Selection, Verification & Validation

**ISO 17025 Clause**: §7.2

**Source Specs**:
- [ISO-IEC-17025-Standard-Application-Document.pdf](/specs/ISO-IEC-17025-Standard-Application-Document.pdf)
- [Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf](/specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf)
- [Manufactured-Goods-ISO-IEC-17025-Annex-Electrotechnology-Testing-General.pdf](/specs/Manufactured-Goods-ISO-IEC-17025-Annex-Electrotechnology-Testing-General.pdf)

This section covers the selection, verification, and validation of test and calibration
methods. Facilities must use methods appropriate for the tests or calibrations they
undertake, ensure methods are kept current, and validate non-standard or in-house
methods before use.

---

### JTBD-06-01: Select Test/Calibration Methods

**Job Statement**: "When multiple test or calibration methods are available for a given measurement, I want to document the selection criteria and correlation between candidate methods, so I can demonstrate that the chosen method is appropriate and the decision is traceable."

**ISO 17025 Clause**: §7.2.1.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Manager, Laboratory Analyst

**Acceptance Criteria**:
- System presents available methods for a given test type and allows selection with justification
- Current version of a standard method is used by default unless a superseded version is required by legal or regulatory obligation
- Selection rationale and any correlation data between methods are recorded

**Logging & Audit Requirements**:
- Log method selection event with user, timestamp, selected method, and justification
- Log any override to use a superseded method version with regulatory reference

**Related Workflows**: Method Registration, Test Request Intake

**Related Notebooks**: N/A

---

### JTBD-06-02: Manage Standard Method Compliance

**Job Statement**: "When ambiguities arise in standard methods, I want to record interpretive decisions and consult other facilities for consistency, so I can ensure uniform application of the standard and advise Standards Australia where appropriate."

**ISO 17025 Clause**: §7.2.1.3

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Manager, Quality Manager

**Acceptance Criteria**:
- Interpretive decisions for standard method ambiguities are captured with rationale
- Consultation records with other facilities are stored and linked to the relevant method
- Issues flagged for escalation to Standards Australia committee are tracked to resolution

**Logging & Audit Requirements**:
- Log each interpretive decision with author, date, method reference, and rationale
- Log external consultations with facility name, date, and outcome

**Related Workflows**: Method Review, Corrective Action

**Related Notebooks**: N/A

---

### JTBD-06-03: Validate In-House Methods

**Job Statement**: "When a method is developed in-house or derived from a draft standard, I want to document and validate it against defined performance criteria, so I can obtain accreditation for the method as a validated in-house test method."

**ISO 17025 Clause**: §7.2.2.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Manager, Laboratory Analyst, Quality Manager

**Acceptance Criteria**:
- Draft standards cannot be directly accredited; methods derived from drafts must be registered as in-house methods
- Validation records include scope, performance characteristics, and acceptance limits
- Validation status is clearly indicated on the method record

**Logging & Audit Requirements**:
- Log validation activities with date, personnel, results, and approval status
- Log any transition from draft-derived method to published-standard method

**Related Workflows**: Method Validation, Accreditation Scope Management

**Related Notebooks**: N/A

---

### JTBD-06-04: Validate Test Tools Against Reference Implementations

**Job Statement**: "When deploying a test tool for accredited testing, I want to perform initial validation against a reference implementation using a full conformance test suite, so I can confirm the tool produces reliable results and any discrepancies are identified before use."

**ISO 17025 Clause**: §7.2.1.5, §7.2.2.1

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, Technical Manager

**Acceptance Criteria**:
- Initial validation executed against reference implementation with full conformance test suite
- Validation record includes: reasons for validation, date, environment, results summary, discrepancies, known defects, and traceability information
- Test cases or tools with unresolved discrepancies are suspended until resolved
- COTS test tools in general use are considered sufficiently validated until independent validation is available

**Logging & Audit Requirements**:
- Log complete validation record with all required fields
- Log suspension and reinstatement of test cases/tools with discrepancy references

**Related Workflows**: Test Tool Commissioning, Nonconformance Management

**Related Notebooks**: N/A

---

### JTBD-06-05: Manage Test Tool Re-Validation

**Job Statement**: "When a test tool or its operating environment changes, or there is doubt about correct operation, I want to re-validate the tool against the reference implementation, so I can maintain confidence in test results."

**ISO 17025 Clause**: §7.2.1.5

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, Technical Manager

**Acceptance Criteria**:
- Re-validation is triggered automatically when tool version or environment changes
- When test software is installed on a system under test, confidence tests are specified to verify correct installation
- Re-validation records follow the same structure as initial validation

**Logging & Audit Requirements**:
- Log trigger event for re-validation (change type, date, initiator)
- Log re-validation results and any resulting suspensions

**Related Workflows**: Change Management, Test Tool Commissioning

**Related Notebooks**: N/A

---

### JTBD-06-06: Define Test Methods for Software Testing

**Job Statement**: "When establishing a software testing method, I want to define the complete test method artefact set including test plans, test suites, test cases with input data, evaluation procedures, and test design specifications, so I can ensure the method is complete and reproducible."

**ISO 17025 Clause**: §7.2.1.2

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, Technical Manager

**Acceptance Criteria**:
- Test method record includes: test plan, test suite(s), test cases with input data, evaluation procedures, and test design specification
- Each artefact is version-controlled and linked to the parent method
- Method is reviewable as a complete package

**Logging & Audit Requirements**:
- Log creation and modification of each test method artefact
- Log method approval and version transitions

**Related Workflows**: Method Registration, Test Execution

**Related Notebooks**: N/A

---

### JTBD-06-07: Manage Method Version Control

**Job Statement**: "When a new version of a standard method is published, I want to be notified and manage the transition from the old version to the new, so I can ensure all tests use current methods and transition periods are properly documented."

**ISO 17025 Clause**: §7.2.1.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Quality Manager, Technical Manager

**Acceptance Criteria**:
- System tracks current versions of all registered standard methods
- Notifications are generated when new versions of referenced standards are published
- Transition periods are defined and tracked with start/end dates and affected tests

**Logging & Audit Requirements**:
- Log version change detection with old version, new version, and detection date
- Log transition plan approval and completion

**Related Workflows**: Document Control, Method Registration

**Related Notebooks**: N/A
