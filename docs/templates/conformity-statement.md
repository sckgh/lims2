# Statement of Conformity Template

<!-- ISO 17025 §7.8.6 compliant statement of conformity template.
     Replace all {{PLACEHOLDER}} fields before issuing. -->

---

| Field            | Value                    |
|------------------|--------------------------|
| **Statement ID** | {{STATEMENT_ID}}         |
| **Issue Date**   | {{ISSUE_DATE}}           |
| **Facility**     | {{FACILITY_NAME}}        |
| **Page**         | {{PAGE}} of {{TOTAL_PAGES}} |

---

## 1. Reference Report

| Field                      | Value                        |
|----------------------------|------------------------------|
| **Test/Calibration Report ID** | {{REFERENCE_REPORT_ID}}  |
| **Report Date**            | {{REFERENCE_REPORT_DATE}}    |

## 2. Specification Being Assessed

| Field                      | Value                        |
|----------------------------|------------------------------|
| **Specification ID**       | {{SPECIFICATION_ID}}         |
| **Specification Limits**   | {{SPECIFICATION_LIMITS}}     |
| **Parameter**              | {{PARAMETER}}                |

## 3. Measurement Result and Uncertainty

| Field                          | Value                    |
|--------------------------------|--------------------------|
| **Measured Value**             | {{MEASURED_VALUE}}       |
| **Expanded Uncertainty (k=2)** | {{EXPANDED_UNCERTAINTY}} |
| **Unit**                       | {{UNIT}}                 |
| **Coverage Factor (k)**        | {{COVERAGE_FACTOR}}      |

## 4. Decision Rule Applied

<!-- Select the applicable decision rule per ISO 17025 §7.8.6.1.
     Delete the options that do not apply. -->

- [ ] **Option 1:** Results are within specification by an amount greater than or equal to the measurement uncertainty.
- [ ] **Option 2:** Measurement uncertainty is within the maximum permissible uncertainty defined in the specification.
- [ ] **Option 3:** The test specification defines the compliance decision rule to be applied.
- [ ] **Option 4:** Customer/facility agreed decision rule. *(NOT applicable for regulatory compliance purposes.)*

**Decision Rule Description:**

{{DECISION_RULE_DESCRIPTION}}

## 5. Guard Band

<!-- Complete this section if a guard band has been applied. Otherwise state "Not applicable". -->

| Field                  | Value                    |
|------------------------|--------------------------|
| **Guard Band Applied** | Yes / No                 |
| **Guard Band Value**   | {{GUARD_BAND_VALUE}}     |
| **Guard Band Method**  | {{GUARD_BAND_METHOD}}    |

## 6. Conformity Statement

<!-- Select one: -->

> **☐ Conforms** — The measured result, taking account of measurement uncertainty and the stated decision rule, meets the specification.

> **☐ Does Not Conform** — The measured result, taking account of measurement uncertainty and the stated decision rule, does not meet the specification.

> **☐ Unable to Determine** — Conformity cannot be determined because the measurement uncertainty interval spans the specification limit.

## 7. Note on Measurement Uncertainty

<!-- This note must always be included. -->

> The reported measurement uncertainty has been taken into account when making this
> statement of conformity. The stated uncertainty is an expanded uncertainty calculated
> using a coverage factor of k={{COVERAGE_FACTOR}}, providing a confidence level of
> approximately 95%.

---

## Authorisation

| Field               | Value                |
|----------------------|----------------------|
| **Signatory Name**   | {{SIGNATORY_NAME}}   |
| **Signatory Role**   | {{SIGNATORY_ROLE}}   |
| **Signature Date**   | {{SIGNATURE_DATE}}   |

---

*This statement shall not be reproduced except in full, without written approval of the laboratory.*

Page {{PAGE}} of {{TOTAL_PAGES}}
