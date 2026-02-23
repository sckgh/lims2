# Equipment Management & Assurance

**ISO 17025 Clause**: §6.4  
**Source Spec**: `specs/Equipment-assurance-in-house-calibration-and-equipment-verification.pdf`, `specs/General-Equipment-Table.pdf`, `specs/Electronic-Measuring-Equipment-as-Reference-Standards.pdf`, `specs/User-Checks-and-Maintenance-of-Laboratory-Balances.pdf`, `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`  

This file defines the jobs related to equipment management, calibration, verification, and
assurance within a NATA/ISO 17025 accredited facility. It covers the full equipment lifecycle
from identification through calibration, maintenance, and out-of-tolerance handling.

---

### JTBD-03-01: Establish Equipment Assurance Program

**Job Statement**: "When setting up or reviewing the laboratory's equipment management framework, I want to establish a comprehensive equipment assurance program covering calibrations and verifications, so I can ensure all equipment is fit for purpose and meets NATA requirements."

**ISO 17025 Clause**: §6.4.1

**Source Spec**: `specs/Equipment-assurance-in-house-calibration-and-equipment-verification.pdf`

**Actors**: Quality Manager, Laboratory Manager, Metrologist

**Acceptance Criteria**:
- Equipment assurance program is documented and covers all applicant/accredited facilities
- Program defines calibration, verification, and checking requirements for each equipment type
- Program is reviewed at defined intervals and updated when equipment or methods change
- All equipment used for testing/calibration is enrolled in the program

**Logging & Audit Requirements**:
- Program creation, review, and revision events are audit-logged
- Equipment enrolment and removal from the program is recorded

**Related Workflows**: Equipment Registration, Assurance Program Review

**Related Notebooks**: N/A

---

### JTBD-03-02: Schedule and Track Calibration Intervals

**Job Statement**: "When managing equipment calibration schedules, I want to track calibration intervals per the General Equipment Table for 60+ equipment types, so I can ensure no equipment is used beyond its calibration due date."

**ISO 17025 Clause**: §6.4.6

**Source Spec**: `specs/General-Equipment-Table.pdf`

**Actors**: Metrologist, Laboratory Manager, Equipment Custodian

**Acceptance Criteria**:
- Calibration intervals follow the General Equipment Table (e.g., balances: 3-year calibration + 12-month service + 6-month repeatability + 1-month single-point check; accelerometers: 3 years; callipers: 2 years)
- System generates alerts when calibration is approaching or overdue
- Equipment with overdue calibration is automatically flagged as unavailable for use
- Calibration history is maintained per equipment item

**Logging & Audit Requirements**:
- Calibration schedule changes are logged with justification
- Overdue calibration alerts and their resolution are recorded
- All calibration events are logged with date, provider, and certificate reference

**Related Workflows**: Calibration Scheduling, Overdue Equipment Quarantine

**Related Notebooks**: N/A

---

### JTBD-03-03: Perform In-House Calibrations

**Job Statement**: "When the facility performs its own calibrations, I want to execute and record in-house calibrations assessed for fitness-for-purpose and uncertainty estimation, so I can demonstrate that self-performed calibrations meet NATA requirements."

**ISO 17025 Clause**: §6.4.7

**Source Spec**: `specs/Equipment-assurance-in-house-calibration-and-equipment-verification.pdf`

**Actors**: Metrologist, Calibration Technician, Quality Manager

**Acceptance Criteria**:
- In-house calibration procedures are documented and assessed for fitness-for-purpose
- Measurement uncertainty is estimated and recorded for each calibration
- Calibration results are not extrapolated beyond minimum and maximum calibration points
- Reference standards used are traceable and within their own calibration validity

**Logging & Audit Requirements**:
- Each in-house calibration is logged with procedure, reference standard, results, and uncertainty
- Fitness-for-purpose assessments are recorded and version-controlled

**Related Workflows**: In-House Calibration Execution, Uncertainty Estimation

**Related Notebooks**: N/A

---

### JTBD-03-04: Manage Electronic Reference Standards

**Job Statement**: "When using electronic measuring instruments as reference standards, I want to manage their calibration, reliability history, and traceability, so I can ensure reference standards meet NATA requirements for proven reliability and traceable calibration."

**ISO 17025 Clause**: §6.4.4

**Source Spec**: `specs/Electronic-Measuring-Equipment-as-Reference-Standards.pdf`

**Actors**: Metrologist, Laboratory Manager

**Acceptance Criteria**:
- Electronic reference standards have proven reliability documented through calibration history
- Calibration is performed by a NATA-accredited facility, MRA partner facility, or NMI
- Reliability records demonstrate stability over time
- Reference standards are clearly identified and segregated from routine equipment

**Logging & Audit Requirements**:
- Calibration source (NATA-accredited, MRA partner, or NMI) is recorded for each event
- Reliability assessments and stability trend data are maintained
- Any change in reference standard status is audit-logged

**Related Workflows**: Reference Standard Calibration, Reliability Assessment

**Related Notebooks**: N/A

---

### JTBD-03-05: Perform Balance User Checks

**Job Statement**: "When using laboratory balances for testing, I want to perform periodic single-point checks, repeatability checks, and determine minimum mass for meaningful measurements, so I can confirm the balance is performing within acceptable limits between calibrations."

**ISO 17025 Clause**: §6.4.6

**Source Spec**: `specs/User-Checks-and-Maintenance-of-Laboratory-Balances.pdf`

**Actors**: Analyst, Laboratory Technician, Metrologist

**Acceptance Criteria**:
- Single-point checks are performed at the defined monthly interval
- Repeatability checks are performed at the defined interval (e.g., 6-monthly)
- Limit of performance is calculated and compared against tolerance
- Minimum mass for meaningful measurements is determined and documented
- Out-of-limit results trigger investigation and potential quarantine

**Logging & Audit Requirements**:
- Each user check is logged with date, operator, check mass, result, and pass/fail status
- Limit of performance calculations are recorded
- Out-of-limit events are flagged and linked to corrective actions

**Related Workflows**: Balance User Check, Balance Repeatability Check, Equipment Investigation

**Related Notebooks**: N/A

---

### JTBD-03-06: Record Equipment Identification & Status

**Job Statement**: "When registering or reviewing equipment, I want to uniquely identify all equipment and record its calibration status with visible labels showing calibration and next-due dates, so I can ensure only calibrated equipment is used and its status is immediately apparent."

**ISO 17025 Clause**: §6.4.3

**Source Spec**: `specs/Equipment-assurance-in-house-calibration-and-equipment-verification.pdf`

**Actors**: Equipment Custodian, Laboratory Manager, Quality Manager

**Acceptance Criteria**:
- Every equipment item has a unique identifier in the system
- Calibration status (current, due, overdue, out-of-service) is recorded and visible
- Equipment labels display last calibration date and next-due date
- Equipment status changes are reflected in real time across the system

**Logging & Audit Requirements**:
- Equipment registration and identifier assignment are audit-logged
- All status changes are recorded with timestamp and reason

**Related Workflows**: Equipment Registration, Label Printing, Status Update

**Related Notebooks**: N/A

---

### JTBD-03-07: Manage Equipment Maintenance

**Job Statement**: "When equipment requires servicing, repair, or preventive maintenance, I want to track and schedule all maintenance activities, so I can minimise downtime and ensure equipment remains fit for purpose."

**ISO 17025 Clause**: §6.4.8

**Source Spec**: `specs/Equipment-assurance-in-house-calibration-and-equipment-verification.pdf`

**Actors**: Equipment Custodian, Laboratory Manager, Maintenance Technician

**Acceptance Criteria**:
- Maintenance schedules are defined per equipment type and tracked
- Service and repair records are linked to the equipment item
- Equipment is verified or recalibrated after significant maintenance or repair
- Upcoming maintenance generates advance notifications

**Logging & Audit Requirements**:
- All maintenance activities are logged with date, description, technician, and outcome
- Post-maintenance verification results are recorded

**Related Workflows**: Maintenance Scheduling, Repair Request, Post-Repair Verification

**Related Notebooks**: N/A

---

### JTBD-03-08: Handle Out-of-Tolerance Equipment

**Job Statement**: "When equipment is found to be out of tolerance during calibration or checking, I want to assess the impact on previous results, quarantine the equipment, and document corrective actions, so I can protect result integrity and meet NATA non-conformance requirements."

**ISO 17025 Clause**: §6.4.9

**Source Spec**: `specs/Equipment-assurance-in-house-calibration-and-equipment-verification.pdf`

**Actors**: Quality Manager, Laboratory Manager, Metrologist

**Acceptance Criteria**:
- Out-of-tolerance equipment is immediately quarantined and prevented from use
- Impact assessment identifies all results potentially affected since last valid calibration
- Affected clients are notified where results may have been compromised
- Corrective actions are documented and tracked to closure
- Equipment is not returned to service until recalibrated and verified

**Logging & Audit Requirements**:
- Out-of-tolerance events are logged with discovery date, deviation details, and assessor
- Impact assessment scope and findings are recorded
- Client notifications are logged with date and recipient
- Corrective action closure evidence is retained

**Related Workflows**: Non-Conformance Management, Impact Assessment, Client Notification

**Related Notebooks**: N/A

---

### JTBD-03-09: Validate Test Tools (Software Testing)

**Job Statement**: "When using hardware and software for software performance testing, I want to identify and record each item in test kits built by the facility, so I can ensure repeatability and reproducibility of test configurations."

**ISO 17025 Clause**: §6.4.13 (Software Testing Annex)

**Source Spec**: `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`

**Actors**: Software Test Engineer, Laboratory Manager

**Acceptance Criteria**:
- All hardware items in test kits are uniquely identified and recorded
- Software items (versions, configurations) in test kits are recorded
- Test kit composition is documented for each test execution
- Changes to test kit composition are tracked and justified

**Logging & Audit Requirements**:
- Test kit creation and modification events are audit-logged
- Each test execution records the specific test kit configuration used

**Related Workflows**: Test Kit Registration, Test Execution, Configuration Management

**Related Notebooks**: N/A

---

### JTBD-03-10: Manage Equipment Checking Schedules

**Job Statement**: "When managing intermediate equipment checks between calibrations, I want to schedule and track checking intervals per the General Equipment Table, so I can detect drift or degradation before it impacts test results."

**ISO 17025 Clause**: §6.4.6

**Source Spec**: `specs/General-Equipment-Table.pdf`

**Actors**: Laboratory Technician, Equipment Custodian, Metrologist

**Acceptance Criteria**:
- Intermediate checking intervals are defined per equipment type from the General Equipment Table
- Checking schedules are maintained separately from calibration schedules
- Check results are recorded and compared against acceptance criteria
- Failed checks trigger investigation and potential equipment quarantine

**Logging & Audit Requirements**:
- Each intermediate check is logged with date, operator, method, and result
- Schedule adherence is tracked and overdue checks are flagged
- Failed check investigations are recorded with outcomes

**Related Workflows**: Intermediate Check Execution, Check Schedule Review, Equipment Investigation

**Related Notebooks**: N/A
