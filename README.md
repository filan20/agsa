# 🍃 Automated Green Software Auditor (AGSA)

<p align="center">
  <img src="https://img.shields.io/badge/Stack-100%25%20FOSS-success?style=for-the-badge&logo=open-source-initiative&logoColor=white&color=3fb950" alt="FOSS Stack">
  <img src="https://img.shields.io/badge/Runtime-Local%20LLM-blue?style=for-the-badge&logo=ollama&logoColor=white&color=38bdf8" alt="Local LLM">
  <img src="https://img.shields.io/badge/Compliance-ISO%2014001%20%7C%20COBIT-cyan?style=for-the-badge&logo=databricks&logoColor=white" alt="Standards">
  <img src="https://img.shields.io/badge/API-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
</p>

---

## 📋 Overview

**AGSA (Automated Green Software Auditor)** is a 100% on-premises, Free and Open-Source Software (FOSS) solution designed to automatically audit software codebase energy efficiency, estimate carbon load under **ISO/IEC 21031 (Software Carbon Intensity)** guidelines, output structured **COBIT (Resource Optimization)** and **ISO 14001** reports in PDF format, and automatically inject optimized code using Git branch and Pull Request simulation cycles.

By running entirely locally (connecting to **Ollama / vLLM**), AGSA ensures absolute corporate data sovereignty and Zero SaaS billing spend.

---

## 📁 Repository Structure

```
agsa/
├── main.py                     # FastAPI Web Server entry point
├── requirements.txt            # FOSS dependencies (FastAPI, CrewAI, fpdf2, etc.)
├── run_verification.py         # Automated test & validation check script
│
├── app/
│   ├── config.py               # Global parameters and environment settings
│   ├── api/
│   │   └── routes.py           # REST endpoints and download handlers
│   ├── profiler/
│   │   └── parser.py           # ecoCode/SonarQube JSON parser & fallback regex scanner
│   ├── agents/
│   │   ├── orchestration.py    # CrewAI Agent Orchestrator (Auditor & Refactor Experts)
│   │   └── prompts.py          # LLM instructions & templates
│   ├── metrics/
│   │   └── calculator.py       # SCI ISO/IEC 21031 Calculator & FPDF PDF Generator
│   ├── git_injector/
│   │   └── git_client.py       # GitPython Branching & PR Generator
│   └── templates/
│       └── index.html          # Sleek glassmorphism dark-theme web dashboard
│
└── docs/
    ├── STATIC_PROFILER.md      # Scanner internals & regex boundaries
    ├── AGENT_ORCHESTRATION.md  # Multi-agent pipelines & local LLM parameters
    ├── METRICS_COMPLIANCE.md   # SCI formulas & IT governance mappings
    └── GIT_REMEDIATION.md      # Auto-branching & PR simulation lifecycle
```

---

## 🚀 Getting Started

### Prerequisites
- **Python**: 3.9 - 3.11 installed.
- **Git**: Installed and configured in path.
- **Ollama / vLLM** (Optional, fallback mock active): Active local model for agent refactoring.
  ```bash
  ollama run deepseek-coder:6.7b-instruct
  ```

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)
Customize LLM endpoints using environment variables:
```powershell
# Windows (PowerShell)
$env:AGSA_OLLAMA_BASE_URL="http://localhost:11434"
$env:AGSA_LLM_MODEL="deepseek-coder:6.7b-instruct"
```

### 3. Run the Server
```bash
python main.py
```
Or execute with absolute path:
```bash
C:\Users\Lenovo\AppData\Local\Programs\Python\Python311\python.exe main.py
```
Open **`http://127.0.0.1:8000`** in your browser to access the beautiful interactive dashboard.

---

## 🖥️ Web Dashboard (User-Friendly Interface)

The dashboard provides a premium dark-themed interface designed for both developers and IT auditors:

1. **Configure Audit**: Input the path to a local project directory (e.g. `c:/xampp/htdocs/agsa/tests/sample_code`) or paste a raw code snippet.
2. **Review Metrics**: View carbon savings, baseline vs. optimized SCI scores side-by-side.
3. **Detail Recommendations**: Check specific code lines, severity ratings, and optimization tips.
4. **Interactive Diff**: Inspect side-by-side differences of original vs. remediated code.
5. **Download Reports**: Instantly download **COBIT** (Governance/Asset) and **ISO 14001** (Environmental) compliance reports in **PDF** format.
6. **Git Remediation**: View created branch details and simulated Pull Request bodies.

---

## 🔌 REST API endpoints

### POST `/api/v1/audit`
Performs static code audits and multi-agent refactoring.

#### Request payload:
```json
{
  "repo_path": "c:/path/to/local/codebase",
  "grid_intensity": 450.0,
  "scaling_runs": 10000
}
```

---

## 📄 Standards Mapping

### 1. Software Carbon Intensity (ISO/IEC 21031)
Calculates carbon footprints using the standard Green Software Foundation formula:
$$\text{SCI} = \frac{(E \times I) + M}{R}$$
*Optimizing algorithm structures reduces $E$ (Energy consumption) by resolving nested loops and N+1 query storms.*

### 2. COBIT Controls (Resource Optimization)
- **BAI09.02**: Manages and optimizes physical computer assets.
- **APO13.01**: Maintains security and sovereignty by processing LLM inference entirely locally.

### 3. ISO 14001 (EMS)
- **Clause 8.1**: Controls environmental aspects of digital operations.
- **Scope 3 Emissions**: Directly cuts electrical energy loads by reducing processor instruction counts.
