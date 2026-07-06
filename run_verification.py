import os
import sys
import json
import shutil
from app.profiler.parser import StaticProfilerParser
from app.agents.orchestration import AgentOrchestrator
from app.metrics.calculator import SCICalculator
from app.git_injector.git_client import GitRemediationClient

def run_local_validation():
    print("=" * 60)
    print("AGSA LOCAL BOILERPLATE CODE VALIDATION RUN")
    print("=" * 60)

    # 1. Test target directories
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sample_dir = os.path.join(base_dir, "tests", "sample_code")
    print(f"[*] Scanning sample code directory: {sample_dir}")

    # 2. Trigger static scanner
    parser = StaticProfilerParser()
    smells = parser.scan_local_repository(sample_dir)
    print(f"[+] Static Scan finished. Detected {len(smells)} energy smells:")
    
    for idx, smell in enumerate(smells, 1):
        rel_path = os.path.relpath(smell.file_path, base_dir)
        print(f"    {idx}. [{smell.severity}] {smell.smell_type} in {rel_path} (Line {smell.line_number})")

    # Verify that we found loops and queries
    assert len(smells) > 0, "No energy smells detected in test fixtures!"
    print("[+] Verification Check 1: Static Code Scanner SUCCESS.")

    # 3. Trigger SCI Calculator
    print("[*] Calculating Software Carbon Intensity (SCI) scores (ISO/IEC 21031)...")
    calculator = SCICalculator(location_carbon_intensity=480.0) # 480 gCO2eq/kWh
    metrics = calculator.calculate_sci(smells, runs=25000)
    
    print(f"    - Baseline SCI Score: {metrics['sci_before_gCO2_run']:.6f} gCO2eq/run")
    print(f"    - Target Optimized SCI Score: {metrics['sci_after_gCO2_run']:.6f} gCO2eq/run")
    print(f"    - Carbon Reduction: {metrics['carbon_saved_gCO2']:.4f} gCO2eq ({metrics['reduction_percentage']:.1f}% reduction)")
    
    # 4. Generate Compliance Report
    print("[*] Generating COBIT & ISO 14001 compliance documentation...")
    report_path = calculator.generate_compliance_report(smells, metrics, sample_dir)
    print(f"[+] Carbon Compliance Report saved to: {report_path}")
    assert os.path.exists(report_path), "Failed to generate compliance report file!"
    print("[+] Verification Check 2: Metrics and Compliance Generator SUCCESS.")

    # 5. Agent Orchestrator Pipeline (Auditing & Refactoring)
    print("[*] Launching CrewAI multi-agent audit orchestration...")
    orchestrator = AgentOrchestrator()
    
    # Run orchestration for the first smell as a test
    test_smell = smells[0]
    print(f"[*] Running agent refactoring for smell: {test_smell.smell_type} in {os.path.basename(test_smell.file_path)}")
    refactored_code, audit_explanation = orchestrator.run_remediation_pipeline(test_smell)
    
    print("[+] Agent Audit Analysis Output snippet:")
    print("\n".join(audit_explanation.split("\n")[:4]) + "\n...")
    print("[+] Agent Refactored Code Output snippet:")
    print("\n".join(refactored_code.split("\n")[:4]) + "\n...")
    
    assert len(refactored_code) > 0, "Refactored code should not be empty!"
    print("[+] Verification Check 3: Multi-Agent Orchestrator SUCCESS.")

    def remove_readonly(func, path, excinfo):
        import stat
        os.chmod(path, stat.S_IWRITE)
        func(path)

    # 6. Git Injector and PR Simulator
    print("[*] Initializing local Git Injector simulation...")
    # Initialize a temporary folder to serve as the test repository
    test_repo_dir = os.path.join(base_dir, "tests", "temp_test_git_repo")
    if os.path.exists(test_repo_dir):
        shutil.rmtree(test_repo_dir, onerror=remove_readonly)
    os.makedirs(test_repo_dir)

    # Copy one of our files to simulate a real repo
    shutil.copy2(
        os.path.join(sample_dir, "UserController.php"),
        os.path.join(test_repo_dir, "UserController.php")
    )

    git_client = GitRemediationClient()
    refactored_files = {
        os.path.join(test_repo_dir, "UserController.php"): refactored_code
    }
    
    git_result = git_client.create_remediation_branch(
        repo_path=test_repo_dir,
        refactored_files=refactored_files,
        report_file_path=report_path
    )
    
    print(f"[+] Git Remediation SUCCESS:")
    print(f"    - Created Branch: {git_result['created_branch']}")
    print(f"    - Commit Hash: {git_result['commit_hash']}")
    print(f"    - PR Title: {git_result['pull_request_simulation']['title']}")
    
    assert git_result['success'] is True, "Git client branch injection failed!"
    print("[+] Verification Check 4: Git Injector Automation SUCCESS.")

    # Cleanup temp test git repo
    if os.path.exists(test_repo_dir):
        shutil.rmtree(test_repo_dir, onerror=remove_readonly)

    print("=" * 60)
    print("ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    run_local_validation()
