# Structural & General Requirements

**ISO 17025 Clause**: §5  
**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`, `specs/NATA-Emblem.pdf`  

This file defines the jobs related to structural and general requirements for a NATA/ISO 17025
accredited facility. These jobs ensure the laboratory operates as a legally recognised entity with
a clearly documented scope of accreditation, organisational structure, and compliant use of the
NATA emblem and endorsement marks.

---

### JTBD-01-01: Maintain Scope of Accreditation Documentation

**Job Statement**: "When our facility undergoes accreditation assessment or scope changes, I want to document and reference our scope of accreditation and NATA endorsement policy, so I can demonstrate compliance with NATA requirements and ensure all laboratory activities fall within the endorsed scope."

**ISO 17025 Clause**: §5.3

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Quality Manager, Laboratory Manager

**Acceptance Criteria**:
- Scope of accreditation document is maintained and version-controlled
- All laboratory activities are mapped to the endorsed scope
- Changes to scope trigger a review and update workflow
- Current scope is accessible to all relevant personnel

**Logging & Audit Requirements**:
- All scope document changes are recorded with timestamp, author, and reason for change
- Access to scope documentation is logged

**Related Workflows**: Scope Change Request, NATA Assessment Preparation

**Related Notebooks**: N/A

---

### JTBD-01-02: Manage Facility Organisational Structure

**Job Statement**: "When personnel or roles change within the laboratory, I want to define and update roles, responsibilities, and authority for all laboratory activities, so I can ensure clear accountability and that only authorised personnel perform or approve critical functions."

**ISO 17025 Clause**: §5.5

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Laboratory Director, Quality Manager, HR Manager

**Acceptance Criteria**:
- Organisation chart is maintained and reflects current structure
- Each role has documented responsibilities and authority levels
- Delegation of authority is formally recorded
- Personnel can view their assigned responsibilities

**Logging & Audit Requirements**:
- Changes to organisational structure are audit-logged with effective date
- Role assignment and removal events are recorded

**Related Workflows**: Personnel Onboarding, Role Change Request

**Related Notebooks**: N/A

---

### JTBD-01-03: Ensure Legal Entity Compliance

**Job Statement**: "When establishing or renewing accreditation, I want to verify and document that the facility is a legal entity or a defined part thereof, so I can satisfy the foundational NATA requirement for accreditation eligibility."

**ISO 17025 Clause**: §5.1

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Laboratory Director, Legal/Compliance Officer

**Acceptance Criteria**:
- Legal entity documentation (ABN, incorporation certificate) is stored in the system
- Legal entity status is verified and recorded during accreditation cycles
- Any changes to legal entity status trigger a notification to the Quality Manager

**Logging & Audit Requirements**:
- Legal entity verification events are recorded with date and verifier
- Document uploads and changes are audit-logged

**Related Workflows**: Accreditation Renewal, Entity Change Notification

**Related Notebooks**: N/A

---

### JTBD-01-04: Manage NATA Emblem Usage

**Job Statement**: "When producing reports, certificates, or marketing materials, I want to control the use of the NATA emblem, endorsement marks, and accreditation references, so I can ensure compliance with NATA emblem policy and avoid misrepresentation of accreditation status."

**ISO 17025 Clause**: §5.4

**Source Spec**: `specs/NATA-Emblem.pdf`

**Actors**: Quality Manager, Report Authors, Marketing Personnel

**Acceptance Criteria**:
- Only endorsed reports benefit from Mutual Recognition Arrangement (MRA) status
- Endorsement cannot imply accreditation beyond the facility's defined scope
- Appropriate controls exist for electronic reports bearing the NATA emblem
- System prevents application of NATA emblem to out-of-scope results
- Emblem usage is restricted to authorised document templates

**Logging & Audit Requirements**:
- Each use of the NATA emblem on a report is logged with report ID and endorsement status
- Unauthorised emblem usage attempts are flagged and recorded
- Template changes involving the emblem are audit-logged

**Related Workflows**: Report Generation, Endorsement Review, Template Management

**Related Notebooks**: N/A
