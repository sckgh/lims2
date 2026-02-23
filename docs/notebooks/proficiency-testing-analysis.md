# NB-02: Proficiency Testing Analysis

**JTBD Reference**: JTBD-11-01, JTBD-11-03, JTBD-11-04
**Related Workflow**: proficiency-testing
**Frequency**: After each PT round + annual trend review

## Purpose

Analyse proficiency testing results, calculate z-scores and En numbers, track long-term performance trends, and identify scope areas lacking PT coverage. Supports compliance with ISO 17025 clause 7.7.

## Inputs

| Input | Source | Format |
|---|---|---|
| PT results history | LIMS database | Tabular (round, analyte, result, uncertainty) |
| Assigned values | PT provider report | Numeric per round |
| Standard deviations | PT provider (proficiency σ) | Numeric per round |

## Cell Structure

### 1. Setup & Imports

Libraries: `pandas`, `matplotlib`, `seaborn`, `scipy.stats`.

### 2. Load PT History

Query all PT rounds for the selected scope area. Parameterised by `{{SCOPE_AREA}}`. Returns a dataframe of rounds with lab results, assigned values, and provider standard deviations.

### 3. Calculate z-Score

z = (x − X) / σ

Where x = lab result, X = assigned value, σ = proficiency standard deviation from the PT provider.

### 4. Calculate En Number

For calibration PTs where uncertainties are available:

En = (x − X) / √(U_lab² + U_ref²)

Where U_lab and U_ref are expanded uncertainties of the lab and reference values respectively.

### 5. Performance Assessment

Apply ISO 13528 criteria:

| Criterion | Assessment |
|---|---|
| \|z\| ≤ 2.0 | Satisfactory |
| 2.0 < \|z\| < 3.0 | Questionable — investigate |
| \|z\| ≥ 3.0 | Unsatisfactory — corrective action required |

For En numbers: \|En\| ≤ 1.0 is satisfactory.

### 6. Trend Analysis

Plot z-scores over time with horizontal control limits at ±2 and ±3. Identify trends, shifts, or oscillations that may indicate developing problems before an unsatisfactory result occurs.

### 7. Detect Systematic Bias

- **Running mean** of z-scores — persistent positive or negative bias
- **CUSUM chart** — cumulative sum of deviations to detect small sustained shifts

### 8. Coverage Analysis

Map PT participation against the laboratory's scope of accreditation. Identify which scope areas have been covered by PT in the last 2 years, as required by NATA policy.

### 9. Gap Analysis

List scope areas without PT participation. Prioritise gaps by risk (high-volume tests, new methods, areas with previous issues).

### 10. Summary Statistics

- Percentage of satisfactory results (current round and rolling 3-year)
- Trend direction (improving, stable, deteriorating)
- Count of unsatisfactory results requiring investigation

### 11. Export

- Markdown summary table for PT report template
- Trend chart PNG for management review pack
- Coverage matrix for scope review

## Outputs

| Output | Format | Destination |
|---|---|---|
| z-Score / En results table | Markdown | PT report template |
| Trend chart | PNG | Management review, PT report |
| Coverage matrix | Markdown | Scope review documentation |
| Gap report | Markdown | Quality manager action list |
