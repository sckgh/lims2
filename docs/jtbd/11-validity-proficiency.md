# Validity of Results & Proficiency Testing

**ISO 17025 Clause**: §7.7  
**Source Specs**: `Proficiency-Testing.pdf`, `ISO-IEC-17025-Standard-Application-Document.pdf`, Software Testing Annex  
**Module**: Ensuring the ongoing validity of results through proficiency testing, internal quality control, and performance monitoring.

Proficiency testing (PT) is fundamental to demonstrating laboratory competence under NATA accreditation. Facilities must participate in PT programs, monitor trends, maintain internal QC, and respond decisively to unsatisfactory results. Software testing facilities have additional re-run criteria requirements.

---

### JTBD-11-01: Participate in Proficiency Testing Programs

**Job Statement**: "When my laboratory is accredited for a scope of testing or measurement, I want to participate in proficiency testing at least every 2 years for each major area covered by my scope of accreditation, so I can demonstrate ongoing competence and satisfy NATA requirements."

**ISO 17025 Clause**: §7.7.2

**Source Spec**: Proficiency-Testing.pdf, ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Quality Manager, Laboratory Manager, Technical Manager

**Acceptance Criteria**:
- PT participation is tracked per accredited scope area with due dates
- Measurement audits are recognised as a valid form of PT activity
- System alerts when a scope area approaches the 2-year participation deadline
- Participation covers the broadest range practicable

**Logging & Audit Requirements**:
- Record of each PT round participated in, including provider, date, and scope area
- Evidence of enrolment and result submission timestamps

**Related Workflows**: PT Program Enrolment, Scope of Accreditation Review

**Related Notebooks**: N/A

---

### JTBD-11-02: Select Appropriate PT Programs

**Job Statement**: "When planning proficiency testing activities, I want to select suitable PT programs based on defined criteria, so I can maximise the value of PT participation for quality assurance and stakeholder confidence."

**ISO 17025 Clause**: §7.7.2

**Source Spec**: Proficiency-Testing.pdf

**Actors**: Quality Manager, Technical Manager

**Acceptance Criteria**:
- Selection criteria are documented and include: comparison with other facilities, long-term performance monitoring, risk management contribution, staff competence monitoring, method precision/accuracy evaluation, uncertainty estimation contribution, and confidence building with interested parties
- Selected programs are recorded with justification against each criterion
- Alternative means of quality assurance are documented where formal PT is unavailable

**Logging & Audit Requirements**:
- Record of selection rationale for each PT program
- Annual review of PT program suitability

**Related Workflows**: PT Program Selection, Risk Assessment

**Related Notebooks**: N/A

---

### JTBD-11-03: Review PT Participation and Performance

**Job Statement**: "When PT rounds are completed, I want to review participation coverage and performance results, so I can identify gaps in coverage and ensure quality assurance across all accredited activities."

**ISO 17025 Clause**: §7.7.2

**Source Spec**: Proficiency-Testing.pdf

**Actors**: Quality Manager, Laboratory Manager, Technical Signatories

**Acceptance Criteria**:
- Dashboard shows PT participation coverage mapped to scope of accreditation
- Performance results are reviewed and recorded with pass/fail/questionable status
- Where formal PT is not available, alternative quality assurance means are investigated and documented
- Review outcomes feed into management review

**Logging & Audit Requirements**:
- Record of each review including reviewer, date, findings, and actions
- Gap analysis results for scope areas without PT coverage

**Related Workflows**: PT Performance Review, Management Review Input

**Related Notebooks**: N/A

---

### JTBD-11-04: Monitor Long-Term Performance Trends

**Job Statement**: "When multiple PT rounds have been completed over time, I want to track and analyse results for trends, so I can identify drift, systematic errors, or degradation in measurement capability before they affect result validity."

**ISO 17025 Clause**: §7.7

**Source Spec**: Proficiency-Testing.pdf

**Actors**: Quality Manager, Technical Manager, Analysts

**Acceptance Criteria**:
- PT results are plotted over time per scope area and method
- Trend analysis identifies drift, bias, or increasing variability
- Alerts trigger when performance trends approach unsatisfactory thresholds
- Trend reports are available for management review

**Logging & Audit Requirements**:
- Historical PT result data retained with full traceability
- Trend analysis reports with date, analyst, and conclusions

**Related Workflows**: PT Trend Analysis, Preventive Action

**Related Notebooks**: PT Trend Charts

---

### JTBD-11-05: Manage Internal Quality Control

**Job Statement**: "When conducting routine testing, I want to implement internal quality control procedures such as control charts, check standards, and replicate testing, so I can supplement proficiency testing and continuously monitor result validity."

**ISO 17025 Clause**: §7.7

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Analysts, Technical Manager, Quality Manager

**Acceptance Criteria**:
- Control charts are maintained for key measurements with defined warning and action limits
- Check standards are run at defined frequencies and results recorded
- Replicate testing is performed per documented procedures
- Out-of-control results trigger defined investigation and corrective action procedures

**Logging & Audit Requirements**:
- All QC results recorded with timestamps, operator, and instrument
- Out-of-control events logged with investigation and resolution

**Related Workflows**: Internal QC Monitoring, Corrective Action

**Related Notebooks**: QC Control Charts

---

### JTBD-11-06: Define Re-Run Criteria (Software Testing)

**Job Statement**: "When a software test case needs to be re-run, I want to follow documented procedures with objective criteria for deciding when to re-run and how to determine the outcome, so I can ensure repeatability, reproducibility, and objectivity in test results."

**ISO 17025 Clause**: §7.7.1

**Source Spec**: Software Testing Annex

**Actors**: Test Manager, Software Testers, Quality Manager

**Acceptance Criteria**:
- Documented procedures define objective criteria for when a test case re-run is warranted
- Process for deciding the outcome (pass/fail) of a re-run is defined and ensures repeatability, reproducibility, and objectivity
- Re-run decisions and outcomes are recorded with justification
- Procedures prevent selective re-running to achieve desired results

**Logging & Audit Requirements**:
- Each re-run recorded with original result, re-run result, criteria met, and decision rationale
- Audit trail links re-run to original test execution

**Related Workflows**: Test Execution, Re-Run Decision Process

**Related Notebooks**: N/A

---

### JTBD-11-07: Respond to Unsatisfactory PT Results

**Job Statement**: "When a proficiency testing result is unsatisfactory, I want to investigate the root cause and implement corrective action, so I can restore confidence in the laboratory's measurement capability and prevent recurrence."

**ISO 17025 Clause**: §7.7

**Source Spec**: Proficiency-Testing.pdf, ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Quality Manager, Technical Manager, Laboratory Manager

**Acceptance Criteria**:
- Unsatisfactory results trigger a mandatory investigation workflow
- Root cause analysis is documented with contributing factors identified
- Corrective actions are defined, assigned, and tracked to completion
- Effectiveness of corrective actions is verified (e.g., subsequent PT performance)
- Impact assessment considers whether previously reported results are affected

**Logging & Audit Requirements**:
- Full investigation record including root cause, corrective actions, and verification
- Notification to NATA if required by accreditation conditions
- Link between unsatisfactory result, investigation, and corrective action records

**Related Workflows**: Corrective Action, Root Cause Analysis, NATA Notification

**Related Notebooks**: N/A
