import os
from datetime import datetime
from typing import List, Dict, Any
from fpdf import FPDF
from app.config import settings
from app.profiler.parser import EnergySmell

class SCICalculator:
    """
    Calculates Software Carbon Intensity (SCI) based on ISO/IEC 21031 standards
    and maps findings to COBIT Resource Optimization and ISO 14001 governance frameworks.
    """
    
    def __init__(self, location_carbon_intensity: float = 450.0):
        """
        :param location_carbon_intensity: Carbon intensity of the local grid in gCO2eq/kWh.
                                          Default is 450.0 gCO2eq/kWh (common average).
        """
        self.grid_intensity = location_carbon_intensity
        # Embodied hardware emissions baseline per 1,000 runs (in gCO2eq)
        self.embodied_carbon_baseline = 0.05 
        
    def calculate_sci(self, smells: List[EnergySmell], runs: int = 10000) -> Dict[str, Any]:
        """
        Calculates SCI before and after projected remediation.
        Formula (ISO/IEC 21031):
        SCI = ((E * I) + M) / R
        
        Where:
        - E: Energy consumed in kWh
        - I: Grid carbon intensity (gCO2eq/kWh)
        - M: Embodied carbon of hardware (gCO2eq)
        - R: Functional unit (per execution or batch runs)
        """
        nested_loops = sum(1 for s in smells if s.smell_type == "EXCESSIVE_NESTED_LOOP")
        n_plus_one = sum(1 for s in smells if s.smell_type == "N_PLUS_ONE_QUERY")
        
        # Energy calculation models (estimated kWh per 1,000 runs)
        # Base CPU/Memory execution baseline: 0.002 kWh
        # Each nested loop adds ~0.015 kWh due to CPU load
        # Each N+1 query adds ~0.045 kWh due to network, database memory, and disk I/O overhead
        base_energy = 0.002
        loop_energy_overhead = nested_loops * 0.015
        db_energy_overhead = n_plus_one * 0.045
        
        total_energy_kwh_per_k_runs = base_energy + loop_energy_overhead + db_energy_overhead
        total_energy_for_runs = (total_energy_kwh_per_k_runs / 1000) * runs
        
        # Embodied Carbon (M)
        m_carbon = (self.embodied_carbon_baseline / 1000) * runs
        
        # Before Remediation SCI
        sci_before = ((total_energy_for_runs * self.grid_intensity) + m_carbon) / runs
        
        # After Remediation SCI (Assuming all targeted smells are successfully resolved)
        optimized_energy_kwh_per_k_runs = base_energy # overhead is removed
        optimized_energy_for_runs = (optimized_energy_kwh_per_k_runs / 1000) * runs
        sci_after = ((optimized_energy_for_runs * self.grid_intensity) + m_carbon) / runs
        
        # Metrics comparison
        carbon_before = (total_energy_for_runs * self.grid_intensity) + m_carbon
        carbon_after = (optimized_energy_for_runs * self.grid_intensity) + m_carbon
        carbon_saved = max(0.0, carbon_before - carbon_after)
        reduction_percentage = (carbon_saved / carbon_before * 100) if carbon_before > 0 else 0.0
        
        return {
            "functional_unit": f"Per {runs:,} execution runs",
            "grid_intensity_gCO2_kWh": self.grid_intensity,
            "estimated_energy_before_kWh": total_energy_for_runs,
            "estimated_energy_after_kWh": optimized_energy_for_runs,
            "sci_before_gCO2_run": sci_before,
            "sci_after_gCO2_run": sci_after,
            "carbon_before_gCO2": carbon_before,
            "carbon_after_gCO2": carbon_after,
            "carbon_saved_gCO2": carbon_saved,
            "reduction_percentage": reduction_percentage
        }

    def generate_compliance_report(self, smells: List[EnergySmell], metrics: Dict[str, Any], repo_path: str) -> Dict[str, str]:
        """
        Generates professional Markdown audit reports mapping details to
        COBIT (Resource Optimization) and ISO 14001 standards.
        Returns a dict containing the paths of comprehensive, COBIT, and ISO reports.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report_id = datetime.now().strftime("%Y%m%d%H%M%S")
        
        # Construct smell details table
        smells_md = ""
        if not smells:
            smells_md = "*No energy smells detected. Codebase meets green standards.*"
        else:
            smells_md = "| File Path | Line | Smell Type | Severity | Description |\n"
            smells_md += "| :--- | :--- | :--- | :--- | :--- |\n"
            for s in smells:
                rel_path = os.path.relpath(s.file_path, repo_path) if os.path.isabs(s.file_path) else s.file_path
                smells_md += f"| `{rel_path}` | {s.line_number} | `{s.smell_type}` | **{s.severity}** | {s.description} |\n"

        # 1. Comprehensive Report
        report_content = f"""# Green IT Audit Compliance Report (AGSA)
**Report ID**: AGSA-AUDIT-{report_id}  
**Timestamp**: {timestamp}  
**Target Repository**: `{repo_path}`  
**Standard Framework Mapping**: ISO/IEC 21031, ISO 14001, COBIT (Resource Optimization)

---

## 1. Executive Summary
This energy audit evaluates the target repository's algorithms and data patterns to measure green efficiency scores. The calculation model maps code-level executions to electricity loads and carbon equivalents to align with standard organizational environmental governance.

---

## 2. Software Carbon Intensity (SCI) Metrics (ISO/IEC 21031)
Below is the evaluation of emissions before and after applying the recommended automated agent refactorizations.

| Metric | Before Refactoring | After Refactoring (Projected) | Delta / Savings |
| :--- | :--- | :--- | :--- |
| **SCI Score** | {metrics['sci_before_gCO2_run']:.6f} gCO2eq/run | {metrics['sci_after_gCO2_run']:.6f} gCO2eq/run | **-{metrics['sci_before_gCO2_run'] - metrics['sci_after_gCO2_run']:.6f} gCO2eq/run** |
| **Total Carbon Load** | {metrics['carbon_before_gCO2']:.4f} gCO2eq | {metrics['carbon_after_gCO2']:.4f} gCO2eq | **-{metrics['carbon_saved_gCO2']:.4f} gCO2eq ({metrics['reduction_percentage']:.1f}%)** |
| **Energy Consumption** | {metrics['estimated_energy_before_kWh']:.6f} kWh | {metrics['estimated_energy_after_kWh']:.6f} kWh | **-{metrics['estimated_energy_before_kWh'] - metrics['estimated_energy_after_kWh']:.6f} kWh** |
| **Grid Emission Intensity**| {metrics['grid_intensity_gCO2_kWh']} gCO2eq/kWh | {metrics['grid_intensity_gCO2_kWh']} gCO2eq/kWh | *Static Grid Baseline* |
| **Functional Unit Scale** | {metrics['functional_unit']} | {metrics['functional_unit']} | - |

---

## 3. Energy Smells Detail (ecoCode / Static Scanner)
The audit scanned code patterns for excessive nested loops and N+1 database queries:

{smells_md}

---

## 4. IT Governance & Standard Mapping

### 4.1 COBIT Framework (Resource Optimization - BAI09 & APO13)
* **BAI09.02 (Manage Assets)**: Optimization of software assets decreases the physical processor requirements in on-premises data centers, extending hardware lifespans.
* **APO13.01 (Manage Security/Compliance)**: By implementing local LLMs (Ollama/vLLM) without data transport to external cloud APIs, corporate data sovereignty is preserved.
* **Resource Optimization Alignment**: The projected **{metrics['reduction_percentage']:.1f}%** drop in software CPU runtime reduces the electrical load on server farms.

### 4.2 ISO 14001 Compliance (Environmental Management Systems)
* **Clause 8.1 (Operational Planning and Control)**: AGSA embeds green coding rules directly into git repositories and CI/CD pipelines to prevent "dirty" code from running in production.
* **Scope 3 Greenhouse Gas Emissions**: Reducing backend calculations and database query overhead yields absolute power savings, moving the company closer to its net-zero target.

---

## 5. Auditor Recommendations & Next Steps
1. **Merge Remediation Branches**: Review the created Git branches and PRs initiated by AGSA.
2. **Setup ecoCode in CI**: Integrate ecoCode / SonarQube Community Edition in the local GitLab Runner/GitHub Runner.
3. **Run on Off-Peak Hours**: Configure cron schedules to trigger mass software audits during night hours when grid carbon intensity is lower.

*This document was generated automatically by the Automated Green Software Auditor (AGSA).*
"""

        # 2. COBIT Specific Report
        cobit_content = f"""# COBIT IT Governance Compliance Report: Resource Optimization (BAI09 / APO13)
**Report ID**: COBIT-AUDIT-{report_id}  
**Timestamp**: {timestamp}  
**Target Repository**: `{repo_path}`  

---

## 1. COBIT Control Mapping & Scorecard
* **BAI09.02 (Manage Assets)**: Optimization of software assets decreases the physical processor requirements in on-premises data centers, extending hardware lifespans.
* **APO13.01 (Manage Security/Compliance)**: By implementing local LLMs (Ollama/vLLM) without data transport to external cloud APIs, corporate data sovereignty is preserved.

## 2. Resource Optimization KPIs
* **Estimated Resource Optimization**: **{metrics['reduction_percentage']:.1f}%** drop in software execution overhead.
* **Projected Energy Savings**: **{metrics['estimated_energy_before_kWh'] - metrics['estimated_energy_after_kWh']:.6f} kWh** saved per {metrics['functional_unit']}.
* **Audited FOSS Stack**: FastAPI core, local LLM orchestration (CrewAI), ecoCode scanner.

## 3. Asset Audit Details (Energy Smells)
Below is the registry of software assets failing energy parameters:

{smells_md}
"""

        # 3. ISO 14001 Specific Report
        iso_content = f"""# ISO 14001 Environmental Management Systems Audit
**Report ID**: ISO14001-AUDIT-{report_id}  
**Timestamp**: {timestamp}  
**Target Repository**: `{repo_path}`  

---

## 1. Environmental Aspect & Impact Assessment
* **Aspect**: Electrical energy consumed by software deployments.
* **Impact**: Scope 3 Greenhouse Gas Emissions.
* **Standard Baseline**: ISO/IEC 21031 (Software Carbon Intensity).

## 2. Software Carbon Intensity (SCI) Metrics
* **Before Optimization SCI**: {metrics['sci_before_gCO2_run']:.6f} gCO2eq/run
* **Projected Optimized SCI**: {metrics['sci_after_gCO2_run']:.6f} gCO2eq/run
* **Net Carbon Reduction**: **{metrics['carbon_saved_gCO2']:.4f} gCO2eq ({metrics['reduction_percentage']:.1f}%)**
* **Local Grid Emission Intensity**: {metrics['grid_intensity_gCO2_kWh']} gCO2eq/kWh

## 3. Clause 8.1 - Operational Planning & Remediation Plan
Deploying automated agent-based green code blocks in CI/CD pipeline triggers:
1. Initialize local remediation branch to prevent polluting production main.
2. Optimize nested loops to lower compute cycles.
3. Consolidate database connections.
"""

        # Save reports
        os.makedirs(settings.REPORT_OUTPUT_DIR, exist_ok=True)
        report_path = os.path.join(settings.REPORT_OUTPUT_DIR, f"AGSA-AUDIT-{report_id}.md")
        cobit_path = os.path.join(settings.REPORT_OUTPUT_DIR, f"COBIT-REPORT-{report_id}.md")
        iso_path = os.path.join(settings.REPORT_OUTPUT_DIR, f"ISO14001-REPORT-{report_id}.md")
        
        cobit_pdf_path = os.path.join(settings.REPORT_OUTPUT_DIR, f"COBIT-REPORT-{report_id}.pdf")
        iso_pdf_path = os.path.join(settings.REPORT_OUTPUT_DIR, f"ISO14001-REPORT-{report_id}.pdf")
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        with open(cobit_path, "w", encoding="utf-8") as f:
            f.write(cobit_content)
        with open(iso_path, "w", encoding="utf-8") as f:
            f.write(iso_content)
            
        # COBIT Sections for PDF
        cobit_sections = [
            ("1. COBIT Control Mapping & Scorecard", 
             "BAI09.02 (Manage Assets): Optimization of software assets decreases the physical processor requirements in on-premises data centers, extending hardware lifespans.\n\n"
             "APO13.01 (Manage Security/Compliance): By implementing local LLMs (Ollama/vLLM) without data transport to external cloud APIs, corporate data sovereignty is preserved."),
            ("2. Resource Optimization KPIs", 
             f"Estimated Resource Optimization: {metrics['reduction_percentage']:.1f}% drop in software execution overhead.\n"
             f"Projected Energy Savings: {metrics['estimated_energy_before_kWh'] - metrics['estimated_energy_after_kWh']:.6f} kWh saved per {metrics['functional_unit']}.\n"
             "Audited FOSS Stack: FastAPI core, local LLM orchestration (CrewAI), ecoCode scanner."),
            ("3. Asset Audit Details (Energy Smells)", 
             "\n".join([f"- File: {os.path.relpath(s.file_path, repo_path) if os.path.isabs(s.file_path) else s.file_path} (Line {s.line_number}) | Smell: {s.smell_type} | Severity: {s.severity} | Desc: {s.description}" for s in smells]) if smells else "No energy smells detected.")
        ]
        self._export_pdf_report(f"COBIT Resource Optimization Audit (ID: {report_id})", cobit_sections, cobit_pdf_path)

        # ISO Sections for PDF
        iso_sections = [
            ("1. Environmental Aspect & Impact Assessment", 
             "Aspect: Electrical energy consumed by software deployments.\n"
             "Impact: Scope 3 Greenhouse Gas Emissions.\n"
             "Standard Baseline: ISO/IEC 21031 (Software Carbon Intensity)."),
            ("2. Software Carbon Intensity (SCI) Metrics", 
             f"Before Optimization SCI: {metrics['sci_before_gCO2_run']:.6f} gCO2eq/run\n"
             f"Projected Optimized SCI: {metrics['sci_after_gCO2_run']:.6f} gCO2eq/run\n"
             f"Net Carbon Reduction: {metrics['carbon_saved_gCO2']:.4f} gCO2eq ({metrics['reduction_percentage']:.1f}%)\n"
             f"Local Grid Emission Intensity: {metrics['grid_intensity_gCO2_kWh']} gCO2eq/kWh"),
            ("3. Clause 8.1 - Operational Planning & Remediation Plan", 
             "Deploying automated agent-based green code blocks in CI/CD pipeline triggers:\n"
             "1. Initialize local remediation branch to prevent polluting production main.\n"
             "2. Optimize nested loops to lower compute cycles.\n"
             "3. Consolidate database connections.")
        ]
        self._export_pdf_report(f"ISO 14001 Environmental Systems Audit (ID: {report_id})", iso_sections, iso_pdf_path)
            
        return {
            "comprehensive": report_path,
            "cobit": cobit_path,
            "iso": iso_path,
            "cobit_pdf": cobit_pdf_path,
            "iso_pdf": iso_pdf_path
        }

    def _export_pdf_report(self, title: str, sections: list, output_path: str):
        pdf = FPDF()
        pdf.add_page()
        
        # Header title
        pdf.set_font("helvetica", "B", 15)
        pdf.cell(0, 10, title, ln=True, align="C")
        pdf.ln(8)
        
        # Sections rendering
        for section_title, content in sections:
            pdf.set_font("helvetica", "B", 12)
            pdf.cell(0, 8, section_title, ln=True)
            pdf.ln(2)
            
            pdf.set_font("helvetica", "", 10)
            # Remove any non-latin1 characters
            clean_content = content.replace("🌱", "").replace("`", "'").replace("* ", "- ")
            pdf.multi_cell(0, 6, clean_content)
            pdf.ln(4)
            
        pdf.output(output_path)
