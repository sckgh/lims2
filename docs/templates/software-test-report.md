# Software & Information System Test Report Template

<!-- Per Software Testing Annex §7.8.3 & §7.8.7.
     Replace all {{PLACEHOLDER}} fields before issuing. -->

---

| Field            | Value                    |
|------------------|--------------------------|
| **Report ID**    | {{REPORT_ID}}            |
| **Report Date**  | {{REPORT_DATE}}          |
| **Facility**     | {{FACILITY_NAME}}        |
| **Page**         | {{PAGE}} of {{TOTAL_PAGES}} |

---

## 1. Test Suite Identification

| Field                  | Value                    |
|------------------------|--------------------------|
| **Test Suite ID**      | {{TEST_SUITE_ID}}        |
| **Test Suite Version** | {{TEST_SUITE_VERSION}}   |

## 2. Product Under Test

| Field                  | Value                    |
|------------------------|--------------------------|
| **Product Name**       | {{PRODUCT_NAME}}         |
| **Product Version**    | {{PRODUCT_VERSION}}      |
| **Product Developer**  | {{PRODUCT_DEVELOPER}}    |

## 3. Test Environment

| Component              | Detail                   |
|------------------------|--------------------------|
| **Hardware**           | {{HARDWARE}}             |
| **Operating System**   | {{OS}}                   |
| **Network**            | {{NETWORK}}              |
| **Software Dependencies** | {{SW_DEPENDENCIES}}  |

## 4. Test Method / Plan Reference

| Field                | Value                  |
|----------------------|------------------------|
| **Test Plan ID**     | {{TEST_PLAN_ID}}       |
| **Test Plan Version**| {{TEST_PLAN_VERSION}}  |
| **Standard Ref**     | {{STANDARD_REF}}       |

## 5. Means of Testing (MOT) Identification

| MOT ID | Description | Version | Validation Status |
|--------|-------------|---------|-------------------|
| {{MOT_ID_1}} | {{MOT_DESC_1}} | {{MOT_VER_1}} | {{MOT_STATUS_1}} |

<!-- Add or remove rows as required. -->

## 6. Test Tool Validation Status

<!-- Document the validation status of all test tools used. -->

| Tool Name | Version | Validated | Validation Reference |
|-----------|---------|-----------|----------------------|
| {{TOOL_1}} | {{TOOL_VER_1}} | Yes / No | {{TOOL_REF_1}} |

## 7. Test Results

| Test Case ID | Description | Expected Result | Actual Result | Verdict |
|--------------|-------------|-----------------|---------------|---------|
| {{TC_ID_1}} | {{TC_DESC_1}} | {{TC_EXPECTED_1}} | {{TC_ACTUAL_1}} | Pass / Fail / Inconclusive |
| {{TC_ID_2}} | {{TC_DESC_2}} | {{TC_EXPECTED_2}} | {{TC_ACTUAL_2}} | Pass / Fail / Inconclusive |

<!-- Add or remove rows as required. -->

## 8. Defect Summary

| Defect ID | Severity | Description | Test Case |
|-----------|----------|-------------|-----------|
| {{DEF_ID_1}} | {{DEF_SEV_1}} | {{DEF_DESC_1}} | {{DEF_TC_1}} |

<!-- Add or remove rows as required. Leave empty if no defects found. -->

## 9. Coverage Summary

| Metric           | Count              |
|------------------|---------------------|
| **Total Test Cases** | {{TOTAL_CASES}} |
| **Passed**           | {{PASSED}}      |
| **Failed**           | {{FAILED}}      |
| **Inconclusive**     | {{INCONCLUSIVE}}|
| **Not Run**          | {{NOT_RUN}}     |

## 10. Opinions and Interpretations

<!-- Optional — include only when applicable. -->

{{OPINIONS_AND_INTERPRETATIONS}}

## 11. Remote Testing Details

<!-- Complete this section only if testing was performed remotely. -->

| Field                | Value                  |
|----------------------|------------------------|
| **Tester Location**  | {{TESTER_LOCATION}}    |
| **Access Method**    | {{ACCESS_METHOD}}      |
| **Environment Control** | {{ENV_CONTROL}}    |

---

## Authorisation

| Field               | Value                |
|----------------------|----------------------|
| **Signatory Name**   | {{SIGNATORY_NAME}}   |
| **Signatory Role**   | {{SIGNATORY_ROLE}}   |
| **Signature Date**   | {{SIGNATURE_DATE}}   |

---

*This report shall not be reproduced except in full, without written approval of the laboratory.*

Page {{PAGE}} of {{TOTAL_PAGES}}
