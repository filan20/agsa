# Green IT Metrics and Carbon Compliance

AGSA measures carbon footprint metrics in compliance with global standards, exporting them directly as governance documents for executive stakeholders.

---

## 1. Software Carbon Intensity (SCI) Calculation
Calculations follow **ISO/IEC 21031** directives using the standard Green Software Foundation equation:
$$\text{SCI} = \frac{(E \times I) + M}{R}$$

- **$E$ (Energy in kWh)**: Estimated consumption of the server executing the target function.
  - Calculated based on a CPU execution baseline and adds overhead for each nested loop and database roundtrip.
- **$I$ (Grid Intensity in gCO2eq/kWh)**: Relies on the location's electricity grid mix (defaulting to `450.0`).
- **$M$ (Embodied Carbon)**: Baseline hardware manufacturing carbon allocated per run.
- **$R$ (Functional Unit)**: Scaled per execution run (usually 10,000 runs to see marginal gains).

---

## 2. IT Governance Mapping

### COBIT Framework Alignment
- **BAI09.02 (Asset Optimization)**: Decreased CPU cycles lower hardware wearing and thermal dissipation.
- **APO13.01 (Data Sovereignty)**: Running entirely on-premises using FOSS guarantees no proprietary code leaves the internal LAN.

### ISO 14001 Standards (Environmental Management)
- Integrates green checks into local DevOps lifecycles.
- Targets Scope 3 GHG emissions by optimizing code efficiency on local servers.
