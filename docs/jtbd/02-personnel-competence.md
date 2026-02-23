# Personnel & Competence Management

**ISO 17025 Clause**: §6.2  
**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`, `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`, `specs/Proficiency-Testing.pdf`  

This file defines the jobs related to personnel competence, training, and authorisation within a
NATA/ISO 17025 accredited facility. These jobs ensure that all personnel performing laboratory
activities are competent, appropriately qualified, and continuously monitored.

---

### JTBD-02-01: Track Personnel Qualifications & Records

**Job Statement**: "When onboarding staff or preparing for NATA assessment, I want to maintain evidence of qualifications, professional registrations, and licencing for all personnel, so I can demonstrate that staff are suitably qualified and records are available for assessment."

**ISO 17025 Clause**: §6.2.5

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Quality Manager, HR Manager, Laboratory Manager

**Acceptance Criteria**:
- Personnel records include qualifications, certifications, and professional registrations
- Records are version-controlled and readily retrievable for NATA assessment
- Expiry dates on licences and registrations trigger automated reminders
- Historical qualification records are retained per the retention policy

**Logging & Audit Requirements**:
- All record additions, modifications, and deletions are audit-logged
- Access to personnel records is logged with user identity and timestamp

**Related Workflows**: Personnel Onboarding, Qualification Renewal

**Related Notebooks**: N/A

---

### JTBD-02-02: Demonstrate Ongoing Competence

**Job Statement**: "When personnel perform tests infrequently or return from extended absence, I want to demonstrate and record their ongoing competence for those activities, so I can ensure result reliability and satisfy NATA competence requirements."

**ISO 17025 Clause**: §6.2.5

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Laboratory Manager, Technical Supervisor, Analyst

**Acceptance Criteria**:
- System flags personnel who have not performed a test method within a defined period
- Competence re-assessment is required before resuming infrequent test activities
- Re-assessment results are recorded against the individual and test method
- Supervisory sign-off is required for competence re-confirmation

**Logging & Audit Requirements**:
- Competence assessments and re-assessments are logged with date, assessor, and outcome
- Infrequent-test alerts and their resolution are recorded

**Related Workflows**: Competence Re-Assessment, Return-to-Work Verification

**Related Notebooks**: N/A

---

### JTBD-02-03: Manage Authorised Signatories

**Job Statement**: "When nominating individuals to release test results, I want to manage the list of authorised signatories acknowledged by NATA, so I can ensure only approved personnel authorise the release of endorsed reports."

**ISO 17025 Clause**: §6.2.5

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Laboratory Director, Quality Manager, Authorised Signatory

**Acceptance Criteria**:
- Authorised signatories are formally nominated and recorded in the system
- NATA acknowledgement status is tracked for each signatory
- Only current authorised signatories can approve result release
- Removal or suspension of signatory authority is immediately effective

**Logging & Audit Requirements**:
- All signatory nominations, acknowledgements, and revocations are audit-logged
- Each report release is linked to the authorising signatory

**Related Workflows**: Signatory Nomination, Report Authorisation, NATA Signatory Update

**Related Notebooks**: N/A

---

### JTBD-02-04: Manage Personnel Training Programs

**Job Statement**: "When identifying skill gaps or onboarding new staff, I want to plan, deliver, and record training activities, so I can systematically develop personnel competence and maintain training evidence for audit."

**ISO 17025 Clause**: §6.2.2

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Laboratory Manager, Training Coordinator, Trainee

**Acceptance Criteria**:
- Training plans are created per role and linked to required competencies
- Training delivery is recorded with date, trainer, content, and attendees
- Training effectiveness is evaluated and documented
- Outstanding training requirements are visible to managers

**Logging & Audit Requirements**:
- Training plan creation and modifications are logged
- Training completion records are immutable once finalised
- Overdue training triggers automated notifications

**Related Workflows**: Training Plan Creation, Training Delivery, Competence Assessment

**Related Notebooks**: N/A

---

### JTBD-02-05: Assess Software Testing Personnel

**Job Statement**: "When assigning personnel to software or information system performance testing, I want to verify they demonstrate required knowledge areas, so I can comply with the Software Testing Annex competence requirements."

**ISO 17025 Clause**: §6.2.3 (Software Testing Annex)

**Source Spec**: `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`

**Actors**: Laboratory Manager, Technical Assessor, Software Test Engineer

**Acceptance Criteria**:
- Personnel issuing test results demonstrate knowledge of: principles of testing activities, standards and specifications used for testing, remote testing procedures, and NATA accreditation criteria
- Knowledge demonstration is formally assessed and recorded
- Assessment covers all four required knowledge areas before authorisation
- Re-assessment is triggered when standards or procedures change

**Logging & Audit Requirements**:
- Each knowledge-area assessment is logged with assessor, date, and result
- Authorisation to issue software test results is linked to successful assessment

**Related Workflows**: Software Tester Authorisation, Knowledge Assessment

**Related Notebooks**: N/A

---

### JTBD-02-06: Monitor Personnel Competence via PT

**Job Statement**: "When proficiency testing results are received, I want to use those results to monitor individual staff competence, so I can identify performance issues early and take corrective action where needed."

**ISO 17025 Clause**: §6.2.5

**Source Spec**: `specs/Proficiency-Testing.pdf`

**Actors**: Quality Manager, Laboratory Manager, Analyst

**Acceptance Criteria**:
- PT results are linked to the individual personnel who performed the testing
- Unsatisfactory PT results trigger a competence review for the involved personnel
- Trends in PT performance are tracked per individual over time
- Corrective actions from PT-related competence issues are recorded and followed up

**Logging & Audit Requirements**:
- PT result assignments to personnel are audit-logged
- Competence reviews triggered by PT results are recorded with outcomes
- Corrective action closure is logged with evidence of effectiveness

**Related Workflows**: PT Result Review, Competence Investigation, Corrective Action

**Related Notebooks**: N/A
