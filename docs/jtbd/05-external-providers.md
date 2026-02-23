# External Providers

**ISO 17025 Clause**: §6.6  
**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`, `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`  

This file defines the jobs related to managing external providers of products and services
within a NATA/ISO 17025 accredited facility. These jobs ensure that externally sourced
calibrations, testing services, and products meet accreditation requirements.

---

### JTBD-05-01: Evaluate External Provider Competence

**Job Statement**: "When engaging an external provider for calibration, testing, or other laboratory services, I want to verify their competence through NATA accreditation or IAF MLA signatory body accreditation, so I can ensure externally provided services meet the required quality standards."

**ISO 17025 Clause**: §6.6.1

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Quality Manager, Procurement Officer, Laboratory Manager

**Acceptance Criteria**:
- External providers are assessed for competence before engagement
- Preferred providers hold NATA accreditation or IAF MLA signatory body accreditation
- Provider accreditation scope is verified to cover the required services
- Approved provider list is maintained and accessible to procurement personnel
- Regular reviews of provider competence are scheduled and conducted

**Logging & Audit Requirements**:
- Provider competence evaluations are audit-logged with date, evaluator, and outcome
- Accreditation verification checks are recorded with reference numbers
- Approved provider list changes are logged with justification

**Related Workflows**: Provider Evaluation, Approved Provider List Management

**Related Notebooks**: N/A

---

### JTBD-05-02: Manage External Provider Reports

**Job Statement**: "When receiving reports from external providers, I want to manage report excerpts and ensure they are not misleading, so I can comply with NATA requirements for reporting externally provided results and maintain a complete audit trail."

**ISO 17025 Clause**: §6.6.1

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Quality Manager, Report Author, Laboratory Manager

**Acceptance Criteria**:
- Approval is sought before reporting excerpts from external provider reports
- Excerpts are reviewed to ensure they are not misleading or taken out of context
- A copy of the external provider's full report is retained in the system
- External provider results are clearly identified as such in facility reports

**Logging & Audit Requirements**:
- Receipt of external provider reports is logged with date and provider reference
- Excerpt approval decisions are audit-logged with approver and justification
- Links between facility reports and source external reports are maintained

**Related Workflows**: External Report Receipt, Excerpt Approval, Report Integration

**Related Notebooks**: N/A

---

### JTBD-05-03: Manage Externally Provided Products (Software Testing)

**Job Statement**: "When procuring software testing tools, hardware, consumables, or commercially available test tool validation services, I want to manage these as externally provided products, so I can ensure they meet quality requirements and are fit for their intended use in software testing."

**ISO 17025 Clause**: §6.6.1 (Software Testing Annex)

**Source Spec**: `specs/Manufactured-Goods-ISO-IEC-17025-Annex-Software-and-Information-System-Performance-Testing.pdf`

**Actors**: Software Test Engineer, Procurement Officer, Quality Manager

**Acceptance Criteria**:
- Commercially available test tool validation services are treated as externally provided products
- Software testing tools, hardware, and consumables are evaluated before use
- Incoming inspection or verification is performed on externally provided products
- Records of external product acceptance or rejection are maintained

**Logging & Audit Requirements**:
- Product receipt and inspection results are audit-logged
- Acceptance and rejection decisions are recorded with justification
- Product usage is traceable to specific test executions

**Related Workflows**: External Product Procurement, Incoming Inspection, Product Acceptance

**Related Notebooks**: N/A

---

### JTBD-05-04: Monitor External Provider Accreditation Currency

**Job Statement**: "When relying on external providers for accredited services, I want to regularly check their accreditation status via the NATA website or NATA offices, so I can ensure continued use of competent providers and take action if accreditation lapses."

**ISO 17025 Clause**: §6.6.2

**Source Spec**: `specs/ISO-IEC-17025-Standard-Application-Document.pdf`

**Actors**: Quality Manager, Procurement Officer

**Acceptance Criteria**:
- Accreditation status of external providers is checked at defined intervals
- System supports verification via NATA website or direct contact with NATA offices
- Lapsed or suspended accreditation triggers an alert and provider review
- Services received from providers with lapsed accreditation are assessed for impact
- Accreditation check results are recorded against the provider record

**Logging & Audit Requirements**:
- Each accreditation status check is logged with date, method, and result
- Alerts for lapsed accreditation are recorded with follow-up actions
- Impact assessments for services from lapsed providers are audit-logged

**Related Workflows**: Accreditation Status Check, Provider Review, Impact Assessment

**Related Notebooks**: N/A
