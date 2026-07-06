import os
import shutil
import tempfile
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

from app.profiler.parser import StaticProfilerParser
from app.agents.orchestration import AgentOrchestrator
from app.metrics.calculator import SCICalculator
from app.git_injector.git_client import GitRemediationClient
from app.config import settings

router = APIRouter()

class AuditRequest(BaseModel):
    repo_path: Optional[str] = Field(None, description="Local folder path of the target code repository")
    code_payload: Optional[Dict[str, str]] = Field(None, description="Key-value mapping of file paths to source code content")
    sonarqube_report_path: Optional[str] = Field(None, description="Path to a pre-generated ecoCode/SonarQube JSON report")
    grid_intensity: Optional[float] = Field(450.0, description="Carbon intensity of local electricity grid in gCO2eq/kWh")
    scaling_runs: Optional[int] = Field(10000, description="Number of execution runs for scaling the SCI metric")

class RefactorResult(BaseModel):
    file_path: str
    original_snippet: str
    refactored_code: str
    explanation: str

class AuditResponse(BaseModel):
    status: str
    smells_found_count: int
    detected_smells: List[Dict[str, Any]]
    sci_metrics: Dict[str, Any]
    refactored_files: List[RefactorResult]
    git_remediation: Optional[Dict[str, Any]] = None
    compliance_report_path: str
    cobit_report_path: str
    iso_report_path: str
    cobit_pdf_path: str
    iso_pdf_path: str

@router.post("/audit", response_model=AuditResponse)
async def run_audit(payload: AuditRequest):
    """
    Triggers the Green Software Audit workflow:
    1. Runs static scans to detect energy smells (nested loops, N+1 queries).
    2. Invokes local LLM multi-agents to refactor inefficient code blocks.
    3. Calculates Software Carbon Intensity (SCI) under ISO/IEC 21031.
    4. Generates a COBIT/ISO 14001 compliance report.
    5. Injects fixes into a new local Git branch with a mock Pull Request.
    """
    
    # 1. Setup workspace (use temp directory if only code_payload is sent)
    temp_dir = None
    repo_path = payload.repo_path
    
    if not repo_path and not payload.code_payload:
        raise HTTPException(status_code=400, detail="Must provide either 'repo_path' or 'code_payload'")

    if not repo_path:
        temp_dir = tempfile.mkdtemp(prefix="agsa-temp-")
        repo_path = temp_dir
        # Write files from code_payload to temp workspace
        for rel_file_path, content in payload.code_payload.items():
            full_path = os.path.join(repo_path, rel_file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)

    # Resolve absolute path
    repo_path = os.path.abspath(repo_path)

    try:
        # 2. Static Scanning (Parser)
        parser = StaticProfilerParser()
        smells = []
        
        # Read from SonarQube report if specified
        if payload.sonarqube_report_path:
            smells.extend(parser.parse_sonarqube_report(payload.sonarqube_report_path))
            
        # Scan local repository directory for php/py files
        smells.extend(parser.scan_local_repository(repo_path))
        
        # 3. Agent Orchestration (Auditor & Refactor Agents)
        orchestrator = AgentOrchestrator()
        refactored_results = []
        refactored_files_map = {}
        
        for smell in smells:
            # Optimize critical severity smells
            refactored_code, audit_report = orchestrator.run_remediation_pipeline(smell)
            
            refactored_results.append(RefactorResult(
                file_path=smell.file_path,
                original_snippet=smell.snippet,
                refactored_code=refactored_code,
                explanation=audit_report
            ))
            
            refactored_files_map[smell.file_path] = refactored_code

        # 4. Metrics & Compliance Calculations (SCI)
        calculator = SCICalculator(location_carbon_intensity=payload.grid_intensity)
        sci_metrics = calculator.calculate_sci(smells, runs=payload.scaling_runs)
        
        report_paths = calculator.generate_compliance_report(smells, sci_metrics, repo_path)

        # 5. Git Remediation Injector
        git_remediation_info = None
        if refactored_files_map:
            git_client = GitRemediationClient()
            git_remediation_info = git_client.create_remediation_branch(
                repo_path=repo_path,
                refactored_files=refactored_files_map,
                report_file_path=report_paths["comprehensive"]
            )

        response = AuditResponse(
            status="success",
            smells_found_count=len(smells),
            detected_smells=[s.to_dict() for s in smells],
            sci_metrics=sci_metrics,
            refactored_files=refactored_results,
            git_remediation=git_remediation_info,
            compliance_report_path=report_paths["comprehensive"],
            cobit_report_path=report_paths["cobit"],
            iso_report_path=report_paths["iso"],
            cobit_pdf_path=report_paths["cobit_pdf"],
            iso_pdf_path=report_paths["iso_pdf"]
        )
        
        return response

    finally:
        # Clean up temp directory if we created one
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except Exception as cleanup_err:
                print(f"Error cleaning up temp directory {temp_dir}: {cleanup_err}")

@router.get("/download/cobit")
async def download_cobit(path: str):
    if os.path.exists(path) and "COBIT" in path:
        filename = "COBIT_Compliance_Report.pdf" if path.endswith(".pdf") else "COBIT_Compliance_Report.md"
        media_type = "application/pdf" if path.endswith(".pdf") else "text/markdown"
        return FileResponse(path, filename=filename, media_type=media_type)
    raise HTTPException(status_code=400, detail="Invalid or unauthorized report path")

@router.get("/download/iso")
async def download_iso(path: str):
    if os.path.exists(path) and "ISO14001" in path:
        filename = "ISO14001_Compliance_Report.pdf" if path.endswith(".pdf") else "ISO14001_Compliance_Report.md"
        media_type = "application/pdf" if path.endswith(".pdf") else "text/markdown"
        return FileResponse(path, filename=filename, media_type=media_type)
    raise HTTPException(status_code=400, detail="Invalid or unauthorized report path")
