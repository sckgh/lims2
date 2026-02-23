# Measurement Uncertainty

**ISO 17025 Clause**: §7.6

**Source Specs**:
- [ISO-IEC-17025-Standard-Application-Document.pdf](/specs/ISO-IEC-17025-Standard-Application-Document.pdf)
- [Manufactured-Goods-ISO-IEC-17025-Annex-Electrotechnology-Testing-General.pdf](/specs/Manufactured-Goods-ISO-IEC-17025-Annex-Electrotechnology-Testing-General.pdf)
- [User-Checks-and-Maintenance-of-Laboratory-Balances.pdf](/specs/User-Checks-and-Maintenance-of-Laboratory-Balances.pdf)

This section covers the evaluation, calculation, and documentation of measurement
uncertainty. Laboratories must identify all significant sources of uncertainty,
quantify their contributions, and report combined uncertainty in accordance with
the GUM methodology. Special requirements apply to calibration facilities and
equipment such as laboratory balances.

---

### JTBD-10-01: Evaluate Measurement Uncertainty

**Job Statement**: "When performing calibrations or tests where uncertainty is relevant, I want to evaluate measurement uncertainty using GUM methodology, so I can provide clients with a quantified statement of confidence in the reported results."

**ISO 17025 Clause**: §7.6.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Laboratory Analyst, Technical Manager, Metrologist

**Acceptance Criteria**:
- Measurement uncertainty is evaluated for all calibrations
- For testing, uncertainty is evaluated where relevant to the validity or application of results
- GUM (Guide to Expression of Uncertainty in Measurement) methodology is applied
- Uncertainty evaluation is documented and linked to the corresponding test or calibration record

**Logging & Audit Requirements**:
- Log uncertainty evaluation with method reference, input quantities, and calculated result
- Log reviewer approval of each uncertainty evaluation

**Related Workflows**: Calibration Execution, Test Reporting

**Related Notebooks**: N/A

---

### JTBD-10-02: Determine Calibration & Measurement Capability (CMC)

**Job Statement**: "When defining the scope of accreditation for a calibration facility, I want to determine and report the Calibration and Measurement Capability for each measurement, so I can clearly communicate the best measurement capability achievable under accredited conditions."

**ISO 17025 Clause**: §7.6.2

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Metrologist, Technical Manager, Quality Manager

**Acceptance Criteria**:
- CMC is determined for each calibration within the accreditation scope
- CMC values are expressed in accordance with NATA and ILAC requirements
- CMC is reviewed and updated when equipment, methods, or environmental conditions change
- CMC is reported in the scope of accreditation documentation

**Logging & Audit Requirements**:
- Log CMC determination with measurement parameter, value, and contributing factors
- Log CMC reviews and updates with justification and approval

**Related Workflows**: Accreditation Scope Management, Equipment Calibration

**Related Notebooks**: N/A

---

### JTBD-10-03: Calculate Limit of Performance (Balances)

**Job Statement**: "When commissioning or verifying a laboratory balance, I want to calculate the Limit of Performance from repeatability readings and maximum scale error, so I can determine the upper limit of measurement error when operating without corrections and with a single reading."

**ISO 17025 Clause**: §7.6

**Source Spec**: User-Checks-and-Maintenance-of-Laboratory-Balances.pdf

**Actors**: Laboratory Analyst, Metrologist

**Acceptance Criteria**:
- Limit of Performance is calculated using repeatability readings plus maximum scale error
- Calculation represents the upper limit of measurement error with no corrections applied and a single reading taken
- Limit of Performance can be approximately recalculated from user check results
- Results are recorded against the specific balance identifier

**Logging & Audit Requirements**:
- Log Limit of Performance calculation with input data, formula applied, and result
- Log balance identifier, calculation date, and calculating personnel

**Related Workflows**: Equipment Verification, User Checks

**Related Notebooks**: N/A

---

### JTBD-10-04: Determine Minimum Mass

**Job Statement**: "When setting up a weighing device for use, I want to determine the minimum mass for which it provides meaningful measurements, so I can prevent reporting results below the device's reliable measurement threshold."

**ISO 17025 Clause**: §7.6

**Source Spec**: User-Checks-and-Maintenance-of-Laboratory-Balances.pdf

**Actors**: Laboratory Analyst, Metrologist

**Acceptance Criteria**:
- Minimum mass is determined for each weighing device based on its uncertainty characteristics
- The minimum mass value is recorded in the equipment register
- The system prevents or warns when a measurement is attempted below the minimum mass threshold
- Minimum mass is re-evaluated when the balance is recalibrated or serviced

**Logging & Audit Requirements**:
- Log minimum mass determination with device identifier, calculated value, and method
- Log any measurement attempts below minimum mass threshold

**Related Workflows**: Equipment Commissioning, User Checks, Test Execution

**Related Notebooks**: N/A

---

### JTBD-10-05: Document Uncertainty Budgets

**Job Statement**: "When establishing or reviewing a measurement procedure, I want to create and maintain an uncertainty budget that identifies all significant sources of uncertainty with their magnitudes and combined result, so I can provide a transparent and defensible basis for reported measurement uncertainty."

**ISO 17025 Clause**: §7.6.1

**Source Spec**: ISO-IEC-17025-Standard-Application-Document.pdf

**Actors**: Metrologist, Technical Manager, Quality Manager

**Acceptance Criteria**:
- Uncertainty budget identifies all significant sources of uncertainty for the measurement
- Each source has a quantified magnitude and stated distribution type
- Sources are combined using appropriate methods (e.g., root sum of squares) to produce combined standard uncertainty
- Expanded uncertainty is calculated with a stated coverage factor
- Budgets are reviewed when methods, equipment, or conditions change

**Logging & Audit Requirements**:
- Log uncertainty budget creation and each revision with author, date, and change summary
- Log review and approval events with reviewer identity and outcome

**Related Workflows**: Method Validation, Calibration Execution, Management Review

**Related Notebooks**: N/A
