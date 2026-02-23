# Sampling & Test Case Selection

**ISO 17025 Clause**: §7.3

**Source Specs**:
- [ISO-IEC-17025-Standard-Application-Document.pdf](/specs/ISO-IEC-17025-Standard-Application-Document.pdf)
- [Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf](/specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf)

This section addresses the planning and execution of sampling activities, including
test case selection for software testing. Sampling plans must be documented,
justified, and based on appropriate statistical or professional judgement methods.

---

### JTBD-07-01: Develop Sampling Plans

**Job Statement**: "When planning a test or calibration engagement, I want to create a job-specific sampling plan using professional judgement or statistical methods, so I can ensure samples are representative and the sampling approach is defensible."

**ISO 17025 Clause**: §7.3

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Laboratory Analyst, Technical Manager

**Acceptance Criteria**:
- Sampling plan is created per job and linked to the test request
- Plan documents the sampling method, rationale, and any statistical basis
- Sampling may be recorded as part of a wider inspection activity where applicable
- Plan is approved by an authorised person before sampling begins

**Logging & Audit Requirements**:
- Log sampling plan creation with author, date, and linked job reference
- Log approval of the sampling plan with approver identity and timestamp

**Related Workflows**: Test Request Intake, Inspection Workflow

**Related Notebooks**: N/A

---

### JTBD-07-02: Select and Justify Test Cases (Software Testing)

**Job Statement**: "When planning a software test engagement, I want to select test cases based on documented criteria including risk assessment, condition/variable combinations, regression needs, and randomness testing, so I can demonstrate that test coverage is adequate and justified."

**ISO 17025 Clause**: §7.3.1, §7.3.3

**Source Spec**: Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf

**Actors**: Test Engineer, Technical Manager

**Acceptance Criteria**:
- Test case selection criteria are documented for each engagement
- Selection methods include: condition/variable combinations, regression test selection, source code review selection, and randomness testing as applicable
- Records include: selected test cases, justification for selection, test plan, and basis (e.g., risk assessment)
- Excluded test cases are documented with rationale

**Logging & Audit Requirements**:
- Log test case selection decisions with justification and risk assessment reference
- Log any changes to the test case selection after initial approval

**Related Workflows**: Test Planning, Risk Assessment

**Related Notebooks**: N/A

---

### JTBD-07-03: Use Standard Sampling Methods

**Job Statement**: "When selecting a sampling method, I want to use recognised national or international standard methods where available, so I can ensure the sampling approach meets accreditation requirements and is widely accepted."

**ISO 17025 Clause**: §7.3.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Laboratory Analyst, Technical Manager

**Acceptance Criteria**:
- Standard sampling methods (national or international) are used by default
- If an in-house sampling method is used, documented evidence of validity for the intended purpose is maintained
- The selected sampling standard is recorded in the sampling plan

**Logging & Audit Requirements**:
- Log selected sampling method with standard reference or in-house method identifier
- Log validation evidence reference when in-house methods are used

**Related Workflows**: Method Registration, Sampling Plan Development

**Related Notebooks**: N/A

---

### JTBD-07-04: Manage Sampling Records

**Job Statement**: "When sampling activities are completed, I want to maintain complete records of all sampling details, so I can demonstrate traceability and support the integrity of test results derived from those samples."

**ISO 17025 Clause**: §7.3

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Laboratory Analyst, Sample Coordinator

**Acceptance Criteria**:
- Sampling records capture: who sampled, date and time, location, environmental conditions, and sampling method used
- Any deviations from the approved sampling plan are recorded with justification
- Records are linked to the corresponding test request and sample identifiers
- Records are immutable once finalised

**Logging & Audit Requirements**:
- Log each sampling event with all required fields (personnel, datetime, location, conditions)
- Log deviations from the sampling plan with reason and authorising person

**Related Workflows**: Sample Registration, Test Execution

**Related Notebooks**: N/A
