# Automated Remediation Git Injector

The **Git Injector** applies code optimizations directly to the repository and provides simulated pull requests (PR) to shorten developer review processes.

---

## Remediation Workflow
1. **Repository Check**:
   - Opens the local git path.
   - If not initialized, initializes a git repo for sandbox isolation.
2. **Branch Lifecycle**:
   - Spawns a remediation branch with the name `agsa-remediation-<timestamp>`.
   - Checks out the branch.
3. **File Modifications**:
   - Applies the refactored code blocks directly to source files.
   - Generates the carbon audit compliance report and copies it into the `/agsa_reports` folder.
4. **Git Commit**:
   - Configures local git credentials if none exist.
   - Commits files with standard commit messages:
     ```
     refactor(energy): apply automated green code optimization
     
     Optimized inefficient code blocks (loops and query structures).
     Attached carbon compliance audit report: agsa_reports/AGSA-AUDIT-<report_id>.md
     ```
5. **PR Simulation**:
   - Returns a structured PR description detailing diffs and compliance files to show to developers in their terminal/dashboard.
6. **Cleanup**:
   - Returns the active branch back to the original head, leaving the local workspace ready for review.
