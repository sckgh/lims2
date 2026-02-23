# Forensic Operations (Legal Management)

**ISO 17025 Clause**: Forensic Operations Module (supplementary to all clauses)  
**Source Spec**: `Forensic-Operations-Module.pdf`  
**Module**: Stringent requirements for forensic laboratories covering facility security, access control, chain of custody, case records, court testimony monitoring, and emergency access procedures.

Forensic laboratory operations carry the highest evidentiary burden. Every procedure must withstand legal scrutiny, and the integrity of physical and digital evidence must be demonstrable at all times. The Forensic Operations Module supplements all clauses of ISO 17025 with additional requirements specific to forensic science environments.

---

### JTBD-15-01: Manage Facility Security

**Job Statement**: "When operating a forensic laboratory, I want to implement and document comprehensive security procedures covering all entrance/exit points, perimeter integrity, and vacant-hours monitoring, so I can prevent unauthorised access and protect evidence integrity."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Facility Director, Security Manager, Quality Manager

**Acceptance Criteria**:
- Security procedures are documented and approved
- All exterior entrance/exit points are controlled
- Entire facility perimeter inhibits unauthorised access
- Suspended ceilings without alarms are identified as unacceptable and remediated
- Facility is monitored during vacant hours (e.g., CCTV, alarm systems, security patrols)
- Action procedures for suspected unauthorised access are documented and communicated

**Logging & Audit Requirements**:
- Security incident log with date, time, nature, and response actions
- Monitoring system records (alarm activations, CCTV footage retention)
- Security procedure review and update history

**Related Workflows**: Facility Security Management, Incident Response

**Related Notebooks**: N/A

---

### JTBD-15-02: Control Access Registers

**Job Statement**: "When personnel, cleaners, or contractors require access to the forensic facility, I want to uniquely identify and record each access device and log all access, so I can maintain a complete and auditable record of who accessed the facility and when."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Facility Director, Security Manager, Administrative Staff

**Acceptance Criteria**:
- Each access device (keys, magnetic cards, PINs) is uniquely identified and recorded in a register
- Persons with legitimate access (cleaners, contractors, visitors) are authorised by the facility director
- All authorised non-staff personnel meet facility security standards and are aware of relevant procedures
- Time spent in the facility by non-staff personnel is recorded
- Access device issuance and return are tracked

**Logging & Audit Requirements**:
- Access device register with unique ID, type, assigned person, issue date, and return date
- Facility access log with person, access device used, entry time, and exit time
- Authorisation records for non-staff access including approving authority

**Related Workflows**: Access Control Management, Visitor Management, Contractor Management

**Related Notebooks**: N/A

---

### JTBD-15-03: Detect Unauthorised Access

**Job Statement**: "When unauthorised access to the forensic facility is suspected or an emergency requires breaking a storage seal, I want to detect, record, and respond to each event, so I can maintain evidence integrity and ensure accountability."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Facility Director, Security Manager, Authorised Staff

**Acceptance Criteria**:
- Arrangements are in place to detect unauthorised access (sensors, seals, tamper indicators)
- Emergency access procedures are documented (breaking storage seal, notifying authorised staff)
- Each emergency access event is recorded with date, time, person, reason, and authorisation
- Follow-up investigation is triggered for each detected or suspected unauthorised access
- Evidence potentially affected by unauthorised access is assessed and documented

**Logging & Audit Requirements**:
- Unauthorised access detection event log
- Emergency access records with full details and subsequent investigation outcomes
- Evidence impact assessment records

**Related Workflows**: Security Incident Response, Evidence Integrity Assessment

**Related Notebooks**: N/A

---

### JTBD-15-04: Conduct Case Record Reviews

**Job Statement**: "When forensic analysis is complete, I want to ensure case records support the conclusions such that another competent person can evaluate what was done and interpret the data, so I can withstand peer review and legal challenge."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Forensic Analysts, Reviewers, Technical Signatories

**Acceptance Criteria**:
- Records support conclusions such that another competent person can evaluate what was done and interpret the data
- Each stage of analysis is dated, and timed where appropriate
- All analysts and reviewers are identified in the records
- Review process is independent and documented
- Discrepancies between analyst and reviewer are resolved and documented

**Logging & Audit Requirements**:
- Case record with analyst identity, dates/times for each stage, and reviewer identity
- Review completion records with outcome (agreed/disagreed) and resolution of any discrepancies

**Related Workflows**: Case Record Review, Technical Review, Peer Review

**Related Notebooks**: N/A

---

### JTBD-15-05: Monitor Court Testimony

**Job Statement**: "When facility personnel provide court testimony, I want to monitor the testimony and track outcomes, so I can identify areas for improvement in reporting, analysis, or expert witness presentation."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Facility Director, Quality Manager, Legal Liaison, Expert Witnesses

**Acceptance Criteria**:
- Court appearances by facility personnel are tracked and recorded
- Testimony outcomes are monitored and documented
- Areas for improvement are identified from testimony feedback and court outcomes
- Training or procedural changes are initiated where testimony reveals weaknesses
- Lessons learned are shared with relevant personnel

**Logging & Audit Requirements**:
- Court testimony register with case reference, date, witness, and outcome
- Improvement actions arising from testimony monitoring
- Training records linked to testimony feedback

**Related Workflows**: Court Testimony Monitoring, Competence Development

**Related Notebooks**: N/A

---

### JTBD-15-06: Manage Administrative Case Records

**Job Statement**: "When a forensic case is received and processed, I want to maintain comprehensive administrative and analytical records, so I can provide a complete evidentiary trail from receipt to reporting."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Forensic Analysts, Evidence Officers, Administrative Staff

**Acceptance Criteria**:
- Administrative records include: case-related conversations, evidence receipts, packaging descriptions, chain of custody seals, subpoenas, and all pertinent information
- Analytical records include: procedures used, tests performed, standards, controls, diagrams, instrument printouts, photographs, digital records, observations, results, and reports
- Records are organised to support case reconstruction
- Chain of custody is complete and unbroken from receipt to disposal

**Logging & Audit Requirements**:
- Complete chain of custody log with timestamps, handler identity, and transfer reasons
- Evidence receipt and packaging records with descriptions and photographs
- Cross-reference index between administrative and analytical records

**Related Workflows**: Evidence Receipt, Chain of Custody, Case Management

**Related Notebooks**: N/A

---

### JTBD-15-07: Control Record Amendments

**Job Statement**: "When original forensic data or records require amendment, I want to identify the person making the change and date all modifications, so I can maintain an unalterable audit trail and distinguish amendments from contemporaneous notes."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Forensic Analysts, Reviewers, Quality Manager

**Acceptance Criteria**:
- All changes to original data identify the person and date of each change
- Original data remains visible or recoverable (no overwriting without audit trail)
- Contemporaneous notes are exempt from amendment procedures but must have clear start and end markers
- It is clear where contemporaneous notes begin and end within case records
- Electronic records enforce audit trail for all modifications

**Logging & Audit Requirements**:
- Amendment log with original value, new value, person, date, and reason for change
- Audit trail enforced at system level for electronic records
- Contemporaneous note boundary markers recorded

**Related Workflows**: Record Amendment, Data Integrity Management

**Related Notebooks**: N/A

---

### JTBD-15-08: Manage Out-of-Hours Emergency Access

**Job Statement**: "When out-of-hours entry to the forensic facility is required within a host agency, I want to follow documented procedures including breaking storage seals and notifying authorised staff, so I can ensure emergency access is controlled, recorded, and accountable."

**ISO 17025 Clause**: Forensic Operations Module

**Source Spec**: Forensic-Operations-Module.pdf

**Actors**: Authorised Staff, Facility Director, Security Manager, Host Agency Personnel

**Acceptance Criteria**:
- Documented procedures exist for out-of-hours entry within the host agency facility
- Procedures include breaking storage seal to access key/code and notifying an authorised staff member
- Each out-of-hours access is recorded with date, time, person, reason, and seal broken
- Replacement seals are applied and recorded after emergency access
- Authorised staff member is notified as soon as practicable

**Logging & Audit Requirements**:
- Out-of-hours access register with full event details
- Seal break and replacement records
- Notification records confirming authorised staff were informed

**Related Workflows**: Emergency Access, Facility Security Management

**Related Notebooks**: N/A
