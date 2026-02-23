# Calibration Certificate Template

<!-- ISO 17025 §7.8.4 compliant calibration certificate template.
     Replace all {{PLACEHOLDER}} fields before issuing. -->

---

| Field              | Value                    |
|--------------------|--------------------------|
| **Certificate ID** | {{CERTIFICATE_ID}}       |
| **Issue Date**     | {{ISSUE_DATE}}           |
| **Facility**       | {{FACILITY_NAME}}        |
| **Address**        | {{FACILITY_ADDRESS}}     |
| **Page**           | {{PAGE}} of {{TOTAL_PAGES}} |

### NATA Endorsement

Accredited for compliance with ISO/IEC 17025 — Calibration.
NATA Accreditation Number: {{NATA_ACCREDITATION_NUMBER}}

Calibration Label Reference: {{CALIBRATION_LABEL_REF}}

---

## 1. Equipment Under Calibration

| Field              | Value              |
|--------------------|--------------------|
| **Equipment ID**   | {{EQUIPMENT_ID}}   |
| **Manufacturer**   | {{MANUFACTURER}}   |
| **Model**          | {{MODEL}}          |
| **Serial Number**  | {{SERIAL_NUMBER}}  |

**Condition of Equipment on Receipt:**

{{EQUIPMENT_CONDITION}}

## 2. Reference Standards Used

| Standard | ID | Calibration Certificate | Calibrated By | Cal Due Date |
|----------|----|-------------------------|---------------|--------------|
| {{STD_1}} | {{STD_ID_1}} | {{STD_CERT_1}} | {{STD_CAL_BY_1}} | {{STD_DUE_1}} |
| {{STD_2}} | {{STD_ID_2}} | {{STD_CERT_2}} | {{STD_CAL_BY_2}} | {{STD_DUE_2}} |

<!-- Add or remove rows as required. -->

## 3. Calibration Method

| Field              | Value              |
|--------------------|--------------------|
| **Method ID**      | {{CAL_METHOD_ID}}  |
| **Method Title**   | {{CAL_METHOD_TITLE}} |

## 4. Environmental Conditions

| Parameter            | Value             |
|----------------------|-------------------|
| Temperature (°C)     | {{TEMPERATURE}}   |
| Humidity (%RH)       | {{HUMIDITY}}      |
| Barometric Pressure (hPa) | {{PRESSURE}} |

## 5. Calibration Results

| Nominal Value | Measured Value | Correction | Expanded Uncertainty (k=2) | Unit |
|---------------|----------------|------------|----------------------------|------|
| {{NOM_1}} | {{MEAS_1}} | {{CORR_1}} | {{UNCERT_1}} | {{UNIT_1}} |
| {{NOM_2}} | {{MEAS_2}} | {{CORR_2}} | {{UNCERT_2}} | {{UNIT_2}} |
| {{NOM_3}} | {{MEAS_3}} | {{CORR_3}} | {{UNCERT_3}} | {{UNIT_3}} |

<!-- Add or remove rows as required. -->

## 6. Metrological Traceability

Measurements traceable to {{TRACEABILITY_REFERENCE}} via {{TRACEABILITY_CHAIN}}.

## 7. Next Calibration

| Field                    | Value              |
|--------------------------|--------------------|
| **Next Calibration Due** | {{NEXT_CAL_DUE}}   |

## 8. Calibration Label Information

<!-- Attach or reference the calibration label affixed to the equipment. -->

| Field               | Value                |
|----------------------|----------------------|
| **Label Number**     | {{LABEL_NUMBER}}     |
| **Label Applied By** | {{LABEL_APPLIED_BY}} |
| **Label Date**       | {{LABEL_DATE}}       |

---

## Authorisation

| Field               | Value                |
|----------------------|----------------------|
| **Signatory Name**   | {{SIGNATORY_NAME}}   |
| **Signatory Role**   | {{SIGNATORY_ROLE}}   |
| **Signature Date**   | {{SIGNATURE_DATE}}   |

---

*This certificate shall not be reproduced except in full, without written approval of the laboratory.*

Page {{PAGE}} of {{TOTAL_PAGES}}
