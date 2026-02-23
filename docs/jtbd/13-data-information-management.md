# Data & Information Management

**ISO 17025 Clause**: §7.11  
**Source Specs**: Software Testing Annex, Electrotechnology Annex  
**Module**: Management of laboratory data, electronic records, computerised systems, and information security.

Laboratories increasingly depend on computerised systems for data capture, storage, and retrieval. ISO 17025 §7.11 requires that these systems be validated, controlled, and protected. Software testing and remote work scenarios introduce additional requirements for data sovereignty, access, and traceability.

---

### JTBD-13-01: Control Computerised Systems

**Job Statement**: "When using computerised systems for laboratory activities, I want to have documented procedures addressing configuration management, traceability between related documents, and integration of manual and computer-based approaches, so I can ensure data integrity and system reliability."

**ISO 17025 Clause**: §7.11.3

**Source Spec**: Software Testing Annex

**Actors**: IT Administrator, Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Procedures document configuration management for all computerised systems
- Traceability is maintained between related documents across systems
- Integration points between manual and computer-based processes are defined and controlled
- System changes follow a controlled change management process
- Validated systems are re-validated after significant changes

**Logging & Audit Requirements**:
- Configuration change log with date, author, description, and approval
- System validation and re-validation records
- Traceability mapping between related documents

**Related Workflows**: Change Management, System Validation

**Related Notebooks**: N/A

---

### JTBD-13-02: Manage Remote Data Storage

**Job Statement**: "When testers working remotely store records or documentation outside the central repository, I want to enforce that remote storage is temporary only, so I can maintain the central repository as the single authoritative source of all records."

**ISO 17025 Clause**: §7.11.1

**Source Spec**: Software Testing Annex

**Actors**: Test Manager, Software Testers, Quality Manager

**Acceptance Criteria**:
- Remote storage of records is permitted only on a temporary basis (e.g., remote tester revising documentation)
- System enforces or alerts when records remain in remote storage beyond a defined period
- Central repository is designated and recognised as the authoritative source
- Procedures define the process for syncing remote records back to central repository

**Logging & Audit Requirements**:
- Log of records stored remotely including tester, location, date created, and date returned to central repository
- Alerts for records exceeding temporary storage thresholds

**Related Workflows**: Remote Testing Operations, Records Synchronisation

**Related Notebooks**: N/A

---

### JTBD-13-03: Ensure Remote Access to Documentation

**Job Statement**: "When testers are working remotely, I want to ensure they have access to all necessary documentation, so I can maintain test quality and compliance regardless of tester location."

**ISO 17025 Clause**: §7.11.5

**Source Spec**: Software Testing Annex

**Actors**: IT Administrator, Test Manager, Software Testers

**Acceptance Criteria**:
- Remote testers can access current versions of all required procedures, methods, and reference documents
- Access mechanisms are secure and authenticated
- Document availability is verified before remote testing activities commence
- Offline access provisions exist for situations with unreliable connectivity

**Logging & Audit Requirements**:
- Remote access logs recording user, documents accessed, and timestamps
- Verification records confirming document availability for remote assignments

**Related Workflows**: Remote Testing Setup, Document Control

**Related Notebooks**: N/A

---

### JTBD-13-04: Manage Data Backup and Recovery

**Job Statement**: "When electronic records are at risk of loss due to hardware failure, corruption, or disaster, I want to have tested backup and recovery procedures, so I can ensure continuity of laboratory operations and compliance with record retention requirements."

**ISO 17025 Clause**: §7.11

**Source Spec**: Software Testing Annex, Electrotechnology Annex

**Actors**: IT Administrator, Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Backup procedures cover all electronic records including LIMS data, reports, and raw data
- Backup frequency is defined based on data criticality and volume
- Recovery procedures are documented and tested at defined intervals (at least annually)
- Recovery testing confirms data integrity and completeness
- Off-site or cloud backup storage is secured and access-controlled

**Logging & Audit Requirements**:
- Backup execution logs with date, scope, and success/failure status
- Recovery test records with date, scope, results, and any issues identified

**Related Workflows**: IT Disaster Recovery, Business Continuity Planning

**Related Notebooks**: N/A

---

### JTBD-13-05: Control Data Access and Permissions

**Job Statement**: "When multiple personnel interact with the LIMS, I want to implement role-based access control, so I can ensure only authorised personnel can view or modify records appropriate to their role."

**ISO 17025 Clause**: §7.11

**Source Spec**: Software Testing Annex, Electrotechnology Annex

**Actors**: IT Administrator, Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Role-based access control (RBAC) is implemented for all LIMS functions
- Roles are defined based on job function and competence level
- Access permissions are reviewed at defined intervals and upon personnel changes
- Segregation of duties is enforced for critical functions (e.g., result entry vs authorisation)
- Privileged access is restricted and monitored

**Logging & Audit Requirements**:
- Access control changes logged with date, administrator, and justification
- Failed access attempts recorded and monitored
- Periodic access review records

**Related Workflows**: User Management, Access Review

**Related Notebooks**: N/A

---

### JTBD-13-06: Maintain Document Version Control

**Job Statement**: "When documents are revised, I want to track all versions and ensure only current approved versions are in use, so I can prevent the use of obsolete documents and maintain a complete revision history."

**ISO 17025 Clause**: §7.11

**Source Spec**: Software Testing Annex

**Actors**: Quality Manager, Document Controller, All Laboratory Personnel

**Acceptance Criteria**:
- All documents are version-controlled with unique version identifiers
- Only current approved versions are accessible for operational use
- Superseded versions are archived and clearly marked as obsolete
- Version history records author, reviewer, approver, date, and summary of changes
- Distribution of new versions triggers recall or replacement of superseded versions

**Logging & Audit Requirements**:
- Complete version history for each controlled document
- Distribution and acknowledgement records for new versions
- Archive of all superseded versions with retention dates

**Related Workflows**: Document Control, Document Review and Approval

**Related Notebooks**: N/A
