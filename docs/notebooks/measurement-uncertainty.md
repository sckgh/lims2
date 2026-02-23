# NB-01: Measurement Uncertainty Evaluation

**JTBD Reference**: JTBD-10-01, JTBD-10-02, JTBD-10-05
**Related Workflow**: test-execution, calibration-cycle
**Frequency**: Per test/calibration as needed

## Purpose

Evaluate measurement uncertainty using the GUM (Guide to Expression of Uncertainty in Measurement) framework and optionally validate via Monte Carlo simulation. Produces an uncertainty budget suitable for inclusion in accredited test and calibration reports.

## Inputs

| Input | Source | Format |
|---|---|---|
| Measurement data | CSV upload or LIMS query | Numeric series |
| Uncertainty sources list | Method SOP / analyst input | Tabular |
| Coverage factor k | Typically k=2 for ~95% confidence | Scalar |
| Correlation data | Between uncertainty sources (if applicable) | Matrix |

## Cell Structure

### 1. Setup & Imports

Libraries: `numpy`, `scipy.stats`, `uncertainties`, `matplotlib`.

### 2. Load Measurement Data

Parameterised cell (Papermill) accepting `{{METHOD_ID}}` and `{{SAMPLE_ID}}`. Queries LIMS database or reads CSV for the specified method and sample.

### 3. Identify Uncertainty Sources

Enumerate all sources contributing to the measurement result. Classify each as Type A (statistical evaluation) or Type B (other means — manufacturer specs, calibration certificates, reference data).

### 4. Type A Evaluation

Calculate standard deviation of repeated measurements. Determine degrees of freedom (n − 1). Compute standard uncertainty as s / √n.

### 5. Type B Evaluation

Assign probability distributions to each non-statistical source:

- **Rectangular** — equal probability within bounds, u = a / √3
- **Triangular** — u = a / √6
- **Normal** — u = stated uncertainty / k

### 6. Sensitivity Coefficients

Calculate partial derivatives (∂y/∂xᵢ) analytically or via numerical approximation for each input quantity.

### 7. Combined Standard Uncertainty

Apply the law of propagation of uncertainty: u_c² = Σ(cᵢ × uᵢ)² + 2×Σ(cᵢ × cⱼ × r_ij × uᵢ × uⱼ) where r_ij represents correlation coefficients.

### 8. Expanded Uncertainty

U = k × u_c where k is the coverage factor. Default k=2 provides approximately 95% confidence for a normal distribution.

### 9. Uncertainty Budget Table

Generate a structured budget:

| Source | Type | Distribution | Value | Sensitivity | Contribution | % Contribution |
|---|---|---|---|---|---|---|
| (populated per source) | A/B | Normal/Rect/Tri | u(xᵢ) | cᵢ | cᵢ×u(xᵢ) | percentage |

### 10. Monte Carlo Validation (Optional)

Run N ≥ 10,000 simulations drawing from the assigned distributions. Compare the Monte Carlo expanded uncertainty with the GUM analytical result. Flag if discrepancy exceeds 5%.

### 11. Visualization

- Uncertainty budget bar chart showing percentage contribution of each source
- Monte Carlo histogram with 95% confidence interval overlay

### 12. Export Results

- Markdown table for insertion into report template
- JSON object for LIMS database storage

## Outputs

| Output | Format | Destination |
|---|---|---|
| Expanded uncertainty value (U) | Scalar | Report template, LIMS |
| Uncertainty budget table | Markdown | Report template |
| Budget contribution chart | PNG | Report attachment |
