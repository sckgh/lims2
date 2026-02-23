# NB-05: Balance User Checks

**JTBD Reference**: JTBD-03-05, JTBD-10-03, JTBD-10-04
**Related Workflow**: equipment-assurance
**Frequency**: Per checking schedule (monthly single-point, 6-monthly repeatability)

## Purpose

Evaluate balance user checks per NATA guidance — single-point verification, repeatability assessment, limit of performance calculation, and minimum mass determination. Ensures balances remain fit for purpose between calibrations.

## Inputs

| Input | Source | Format |
|---|---|---|
| User check data | Weighing records (known mass readings) | Numeric series |
| Last calibration report | Calibration certificate data in LIMS | Tabular |
| Balance specifications | Manufacturer stated performance | Numeric (readability, linearity, repeatability) |

## Cell Structure

### 1. Setup & Imports

Libraries: `numpy`, `pandas`, `matplotlib`.

### 2. Load Balance Data

Parameterised by `{{EQUIPMENT_ID}}`. Queries LIMS for all user check records, calibration history, and balance specification data.

### 3. Single-Point Check

Compare the balance reading of a known reference mass against the accepted value. Evaluate the difference against the acceptance criterion derived from the balance's limit of performance.

- Measured value vs known mass value
- Difference = measured − known
- Pass if |difference| ≤ acceptance criterion

### 4. Repeatability Check

Perform n ≥ 6 weighings of the same mass under repeatability conditions. Calculate the standard deviation of the readings.

- Standard deviation s of n readings
- Compare with manufacturer's stated repeatability
- Compare with repeatability from last calibration certificate

### 5. Maximum Scale Error

Extract the maximum scale error from the last calibration certificate. This represents the worst-case error across the calibrated range of the balance.

### 6. Limit of Performance

Calculate the limit of performance (LoP):

**LoP = maximum scale error + 2 × repeatability standard deviation (from user check)**

The factor of 2 provides approximately 95% confidence. The user check repeatability is used (rather than calibration repeatability) as it reflects actual operating conditions.

### 7. Minimum Mass

Calculate the minimum mass the balance can weigh to a required accuracy:

**Minimum mass = LoP / (required accuracy × 2)**

Where required accuracy is expressed as a fraction (e.g. 0.001 for 0.1% accuracy). The factor of 2 accounts for the uncertainty applying to both tare and gross weighings.

### 8. Repeatability Degradation Check

Compare current user check repeatability with the repeatability recorded at last calibration:

| Condition | Assessment |
|---|---|
| User repeatability ≤ calibration repeatability | Balance performing as expected |
| User repeatability > calibration repeatability | Possible degradation — investigate |
| User repeatability > 2× calibration repeatability | Significant degradation — remove from service |

### 9. Trend Chart

Plot repeatability results and single-point check differences over time. Overlay acceptance limits to visualise long-term stability and identify developing issues before they cause failures.

### 10. Pass/Fail Assessment

Evaluate all checks against the balance's stated specifications and the laboratory's requirements:

- Single-point within acceptance criterion
- Repeatability within specification
- Limit of performance adequate for intended use
- Minimum mass below lightest sample typically weighed

### 11. Export

- Check results as markdown for equipment records
- Trend chart as PNG for equipment file
- Pass/fail status and calculated values as JSON for LIMS

## Outputs

| Output | Format | Destination |
|---|---|---|
| Limit of performance | Scalar | Equipment record, LIMS |
| Minimum mass | Scalar | Method SOPs, equipment record |
| Pass/fail assessment | Text | Equipment check log |
| Trend charts | PNG | Equipment file, quality review |
