# NB-03: Equipment Drift Analysis

**JTBD Reference**: JTBD-03-02, JTBD-03-05, JTBD-03-10
**Related Workflow**: equipment-assurance, calibration-cycle
**Frequency**: At each calibration cycle + quarterly review

## Purpose

Analyse calibration history to detect equipment drift, predict when drift will exceed tolerance, and recommend calibration interval adjustments. Supports evidence-based interval management per NATA requirements.

## Inputs

| Input | Source | Format |
|---|---|---|
| Calibration history | LIMS database (corrections, readings, dates) | Tabular |
| Tolerance limits | Equipment specification / method requirement | Numeric bounds |
| Calibration intervals | General Equipment Table | Duration (months) |

## Cell Structure

### 1. Setup & Imports

Libraries: `numpy`, `scipy.stats`, `pandas`, `matplotlib`.

### 2. Load Calibration History

Parameterised by `{{EQUIPMENT_ID}}`. Queries LIMS for all calibration records including measured values, corrections applied, reference values, and dates.

### 3. Plot Measured Values Over Time

Time-series plot of calibration results with tolerance bands overlaid. Visual identification of drift direction and magnitude.

### 4. Calculate Drift Rate

Perform linear regression on corrections over time. Report slope (drift rate per unit time), R² (goodness of fit), and confidence interval on the slope.

### 5. Predict Time-to-Tolerance

Extrapolate the linear drift model to estimate when the correction will exceed tolerance limits. Compare with the current calibration interval.

- If predicted exceedance is before next scheduled calibration → flag risk
- If predicted exceedance is well beyond next calibration → interval may be extendable

### 6. Compare Actual vs Recommended Interval

Cross-reference the current calibration interval against the General Equipment Table recommendation. Flag any deviations and note justification requirements.

### 7. Intermediate Check Results

Plot intermediate (user) check results between calibrations. Overlay on the same timeline as calibration data. Assess consistency between check results and calibration drift.

### 8. Statistical Process Control

Generate a Shewhart control chart with:

- Centre line (mean correction)
- Warning limits (±2σ)
- Action limits (±3σ)

Flag any out-of-control points. Apply Western Electric rules for pattern detection.

### 9. Recommendation Engine

Based on drift analysis and SPC results, generate one of:

| Condition | Recommendation |
|---|---|
| Drift stable, well within tolerance | Consider extending interval (with justification) |
| Drift approaching tolerance | Maintain current interval |
| Drift exceeding tolerance before next cal | Shorten interval, investigate root cause |
| Erratic behaviour detected | Investigate equipment condition, consider repair |

### 10. Export

- Drift summary as markdown for equipment records
- Trend charts as PNG for calibration file
- Recommendation text for equipment review

## Outputs

| Output | Format | Destination |
|---|---|---|
| Drift rate and prediction | Markdown | Equipment calibration record |
| Predicted next calibration date | Scalar | LIMS scheduling |
| Interval recommendation | Text | Equipment review, quality manager |
| SPC chart | PNG | Equipment file, management review |
