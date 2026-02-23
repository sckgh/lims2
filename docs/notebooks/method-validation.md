# NB-04: Method Validation

**JTBD Reference**: JTBD-06-03, JTBD-06-04
**Related Workflow**: test-execution
**Frequency**: New method validation, periodic re-validation

## Purpose

Perform comprehensive method validation covering linearity, precision, accuracy, LOD/LOQ, robustness, and selectivity. Generates a structured validation summary suitable for inclusion in the method validation report and submission to NATA.

## Inputs

| Input | Source | Format |
|---|---|---|
| Validation experiment data | CSV upload (concentration, response, replicates) | Tabular |
| Reference values | Certified reference materials | Numeric |
| Acceptance criteria | Method SOP / regulatory requirement | Criteria table |

## Cell Structure

### 1. Setup & Imports

Libraries: `numpy`, `scipy`, `pandas`, `matplotlib`, `statsmodels`.

### 2. Load Validation Data

Parameterised by `{{METHOD_ID}}`. Reads validation experiment data from CSV or LIMS query. Structures data into concentration levels, replicate measurements, and reference values.

### 3. Linearity

- Plot calibration curve (response vs concentration)
- Calculate coefficient of determination R²
- Perform residual analysis — plot residuals, check for systematic patterns
- Apply Mandel's fitting test to compare linear vs quadratic model

### 4. Precision

Evaluate at three levels:

| Level | Description | Metric |
|---|---|---|
| Repeatability | Within-run, same analyst, same equipment | RSD% |
| Intermediate precision | Between runs, different days or analysts | RSD% |
| Reproducibility | Between laboratories (if applicable) | RSD% |

Calculate pooled standard deviation and relative standard deviation (RSD%) at each concentration level.

### 5. Accuracy

- **Recovery studies** — spike known amounts, calculate % recovery
- **Reference method comparison** — paired t-test or Bland-Altman analysis
- **Bias assessment** — systematic difference from reference value

### 6. Limit of Detection (LOD)

Calculate using one or more approaches:

- **Blank method**: LOD = 3.3 × σ_blank / slope
- **Signal-to-noise**: S/N ≥ 3
- **Calibration curve**: based on residual standard deviation

### 7. Limit of Quantitation (LOQ)

LOQ = 10 × σ_blank / slope

Verify by demonstrating acceptable precision (RSD% < criterion) and accuracy (recovery within limits) at the LOQ concentration.

### 8. Measurement Range

Define the verified working range where both precision and accuracy meet acceptance criteria. Report lower bound (≥ LOQ) and upper bound (highest validated concentration).

### 9. Robustness

- **Youden ruggedness test** — systematically vary 7 factors in 8 experiments
- **Plackett-Burman design** — screen multiple factors for significant effects
- Identify critical parameters that must be tightly controlled

### 10. Selectivity / Specificity

Summarise interference studies: potential interferents tested, concentrations, and observed effects on the measurement result.

### 11. Validation Summary Table

| Parameter | Acceptance Criterion | Result | Pass/Fail |
|---|---|---|---|
| Linearity (R²) | ≥ 0.995 | (calculated) | ✓/✗ |
| Repeatability (RSD%) | ≤ 5% | (calculated) | ✓/✗ |
| Accuracy (recovery) | 90–110% | (calculated) | ✓/✗ |
| LOD | ≤ required | (calculated) | ✓/✗ |
| LOQ | ≤ required | (calculated) | ✓/✗ |
| Robustness | No significant effect | (assessed) | ✓/✗ |

### 12. Export

- Validation report as markdown for method file
- Calibration curve and precision/accuracy charts as PNG
- Summary data as JSON for LIMS method record

## Outputs

| Output | Format | Destination |
|---|---|---|
| Validation summary table | Markdown | Method validation report |
| Calibration curve plot | PNG | Method file attachment |
| Precision and accuracy charts | PNG | Method file attachment |
| Validation data (JSON) | JSON | LIMS method record |
