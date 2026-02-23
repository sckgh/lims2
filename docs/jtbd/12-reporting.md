# Reporting of Results

**ISO 17025 Clause**: §7.8  
**Source Specs**: `ISO-IEC-17025-Standard-Application-Document.pdf`, Software Testing Annex, Electrotechnology Annex  
**Module**: Generation, control, and distribution of test reports, calibration certificates, and associated documentation.

Reports are the primary deliverable of laboratory activities. Under NATA accreditation, reports must meet strict content, formatting, and distribution requirements. This includes managing accredited vs non-accredited results, preliminary reports, electronic distribution controls, conformity statements, and long-term archival.

---

### JTBD-12-01: Generate NATA-Endorsed Test Reports

**Job Statement**: "When testing is complete and results are authorised, I want to generate NATA-endorsed test reports containing all required information, so I can provide clients with reports that benefit from Mutual Recognition Arrangements."

**ISO 17025 Clause**: §7.8.1.2

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf, NATA Emblem Usage

**Actors**: Technical Signatories, Report Authors, Quality Manager

**Acceptance Criteria**:
- Reports contain all information required by §7.8.1.2
- NATA endorsement is applied only to results within the scope of accreditation
- Rounding occurs only at the final stage of calculation unless the method requires otherwise
- Results are expressed to the precision specified in the test method
- Report templates enforce mandatory fields

**Logging & Audit Requirements**:
- Report generation timestamp, author, and authorising signatory recorded
- Version history maintained for any amendments

**Related Workflows**: Result Authorisation, Report Generation, Report Issuance

**Related Notebooks**: N/A

---

### JTBD-12-02: Manage Accredited vs Non-Accredited Results

**Job Statement**: "When a report includes both accredited and non-accredited activities, I want to clearly distinguish them with the required notation, so I can ensure clients understand which results are covered by NATA accreditation."

**ISO 17025 Clause**: §7.8.1.2

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Signatories, Report Authors

**Acceptance Criteria**:
- Non-accredited activities within an endorsed report carry the notation: "NATA accreditation does not cover the performance of this service"
- System prevents issuance of NATA-endorsed reports containing unmarked non-accredited results
- Scope of accreditation is cross-referenced during report generation

**Logging & Audit Requirements**:
- Record of which results in each report are accredited vs non-accredited
- Audit trail for scope-of-accreditation checks performed during report generation

**Related Workflows**: Report Generation, Scope Verification

**Related Notebooks**: N/A

---

### JTBD-12-03: Issue Preliminary Reports

**Job Statement**: "When a client requires early visibility of results before all testing is complete, I want to issue a preliminary report with appropriate controls, so I can meet client needs while maintaining result integrity."

**ISO 17025 Clause**: §7.8.1.2

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Signatories, Report Authors, Laboratory Manager

**Acceptance Criteria**:
- Preliminary reports are clearly marked with status "Preliminary"
- Results in preliminary reports are checked and authorised before issuance
- Final report references the corresponding preliminary report
- No report (preliminary or final) contains unauthorised results
- System tracks the lifecycle from preliminary to final report

**Logging & Audit Requirements**:
- Issuance of preliminary report recorded with date, recipient, and authorising signatory
- Link maintained between preliminary and final report versions

**Related Workflows**: Preliminary Report Issuance, Final Report Generation

**Related Notebooks**: N/A

---

### JTBD-12-04: Control Electronic Report Distribution

**Job Statement**: "When distributing reports electronically, I want to demonstrate appropriate controls over generation, access, storage, and backup, so I can ensure report integrity and prevent unauthorised access or modification."

**ISO 17025 Clause**: §7.8.1.2

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: IT Administrator, Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Electronic reports are password-protected where appropriate
- Web-accessible reports are download-protected to prevent unauthorised redistribution
- All information present in hardcopy versions appears in electronic versions
- Flexible pagination supports recipient printing requirements
- Backup procedures ensure recoverability of all distributed reports

**Logging & Audit Requirements**:
- Distribution log recording recipient, method, date, and access controls applied
- Access logs for web-accessible report portals

**Related Workflows**: Report Distribution, Electronic Records Management

**Related Notebooks**: N/A

---

### JTBD-12-05: Include External Provider Results

**Job Statement**: "When test results from an external provider contribute to the overall report, I want to include them with appropriate identification and interpretation, so I can provide a comprehensive report while maintaining transparency about result sources."

**ISO 17025 Clause**: §7.8.2.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Signatories, Report Authors

**Acceptance Criteria**:
- Externally provided results are clearly identified in the report
- External results are NOT the sole results reported
- Relevant interpretation information is included for external results
- A copy of the external provider's original report is retained on file

**Logging & Audit Requirements**:
- Record of external provider, their report reference, and date of receipt
- Retained copy of external provider's original report linked to issued report

**Related Workflows**: External Provider Management, Report Generation

**Related Notebooks**: N/A

---

### JTBD-12-06: Report Statements of Conformity

**Job Statement**: "When a client requires a statement of conformity against a specification, I want to apply the correct decision rule accounting for measurement uncertainty, so I can make defensible conformity statements."

**ISO 17025 Clause**: §7.8.6.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Technical Signatories, Analysts

**Acceptance Criteria**:
- Measurement uncertainty is taken into account when making conformity statements
- Conformity statement is made only when: results are within spec by an amount ≥ uncertainty, OR uncertainty is within maximum permissible, OR test specification defines the decision rule, OR customer and facility agree on a decision rule
- Conformity statements are NOT made for regulatory compliance purposes
- Decision rule used is documented in the report

**Logging & Audit Requirements**:
- Decision rule applied, uncertainty value, and conformity outcome recorded per statement
- Justification for decision rule selection retained

**Related Workflows**: Conformity Assessment, Measurement Uncertainty Calculation

**Related Notebooks**: N/A

---

### JTBD-12-07: Generate Software Test Reports

**Job Statement**: "When software testing is complete, I want to generate reports that indicate the test suite(s) used and include interpretive opinions where appropriate, so I can meet Software Testing Annex requirements and provide actionable information to clients."

**ISO 17025 Clause**: §7.8.3.2, §7.8.7

**Source Spec**: Software Testing Annex

**Actors**: Test Manager, Software Testers, Technical Signatories

**Acceptance Criteria**:
- Reports indicate which test suite(s) were used in testing
- Opinions and interpretations, where included, clarify understanding, advise future testing, or fulfil customer requirements
- Procedures for interpretation ensure repeatability, reproducibility, and objectivity
- Report format complies with both §7.8 general requirements and Software Testing Annex specifics

**Logging & Audit Requirements**:
- Test suite identification and version recorded per report
- Opinions and interpretations attributed to qualified personnel

**Related Workflows**: Software Test Execution, Report Generation

**Related Notebooks**: N/A

---

### JTBD-12-08: Manage Calibration Certificates

**Job Statement**: "When calibration activities are completed, I want to issue calibration certificates with proper NATA endorsement and labelling, so I can confirm that calibration results meet traceability criteria."

**ISO 17025 Clause**: §7.8.4.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Calibration Technicians, Technical Signatories, Quality Manager

**Acceptance Criteria**:
- Calibration labels comply with NATA emblem requirements
- Only calibration reports bearing NATA endorsement are confirmed as meeting traceability criteria
- Certificates contain all required calibration result information
- Calibration certificate templates enforce mandatory content

**Logging & Audit Requirements**:
- Certificate issuance recorded with equipment ID, date, signatory, and certificate number
- Label application recorded against equipment register

**Related Workflows**: Calibration Execution, Certificate Issuance, Equipment Management

**Related Notebooks**: N/A

---

### JTBD-12-09: Archive and Retrieve Reports

**Job Statement**: "When reports have been issued, I want to maintain a searchable archive of all reports, so I can support retrieval for customer queries, audits, and legal proceedings."

**ISO 17025 Clause**: §7.8

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Quality Manager, Laboratory Manager, IT Administrator

**Acceptance Criteria**:
- All issued reports are archived in a searchable repository
- Reports are retrievable by report number, date, client, sample ID, or test type
- Archive retention meets minimum 4-year requirement (or longer per legislation/contract)
- Archived reports are protected against unauthorised modification or deletion

**Logging & Audit Requirements**:
- Archive access logs recording who retrieved which report and when
- Integrity checks on archived report files

**Related Workflows**: Records Management, Report Distribution

**Related Notebooks**: N/A
