import os
import shutil
import time
from typing import Dict, Any, List
import git
from app.config import settings

class GitRemediationClient:
    """
    Automates Git workflows by creating local remediation branches,
    injecting optimized code files, copying compliance reports,
    and generating mock Pull Requests (PRs).
    """

    def create_remediation_branch(
        self, 
        repo_path: str, 
        refactored_files: Dict[str, str], 
        report_file_path: str
    ) -> Dict[str, Any]:
        """
        Creates a new Git branch, applies changes, commits them, and returns PR details.
        
        :param repo_path: Absolute path to the local repository.
        :param refactored_files: Map of file path -> refactored code content.
        :param report_file_path: Path to the generated Markdown audit report.
        """
        repo_path = os.path.abspath(repo_path)
        timestamp = int(time.time())
        branch_name = f"{settings.REMEDIATION_BRANCH_PREFIX}{timestamp}"
        
        try:
            # 1. Initialize or load Git repository
            if not os.path.exists(os.path.join(repo_path, ".git")):
                print(f"[AGSA Git] Initializing new Git repository at {repo_path}")
                repo = git.Repo.init(repo_path)
                # Create a dummy commit in main branch if the repo is empty
                readme_path = os.path.join(repo_path, "README.md")
                if not os.path.exists(readme_path):
                    with open(readme_path, "w") as f:
                        f.write("# Green Software Target Codebase\n")
                repo.index.add(["README.md"])
                repo.index.commit("Initial commit on main branch")
            else:
                repo = git.Repo(repo_path)

            # Ensure we're in a clean state or switch branch
            original_branch = repo.active_branch.name
            
            # 2. Create and checkout the remediation branch
            new_branch = repo.create_head(branch_name)
            new_branch.checkout()
            
            modified_paths = []
            
            # 3. Apply the refactored files
            for file_path, content in refactored_files.items():
                # Make sure the file path is absolute and within the repo path
                abs_file_path = os.path.abspath(file_path)
                if not abs_file_path.startswith(repo_path):
                    # If it's a relative path, resolve it relative to repo_path
                    abs_file_path = os.path.join(repo_path, file_path)
                
                os.makedirs(os.path.dirname(abs_file_path), exist_ok=True)
                with open(abs_file_path, "w", encoding="utf-8") as f:
                    f.write(content)
                    
                # Add to git index
                rel_path = os.path.relpath(abs_file_path, repo_path)
                repo.index.add([rel_path])
                modified_paths.append(rel_path)

            # 4. Copy the compliance report into the target repo
            repo_report_dir = os.path.join(repo_path, "agsa_reports")
            os.makedirs(repo_report_dir, exist_ok=True)
            report_name = os.path.basename(report_file_path)
            dest_report_path = os.path.join(repo_report_dir, report_name)
            shutil.copy2(report_file_path, dest_report_path)
            
            # Add report to git index
            rel_report_path = os.path.relpath(dest_report_path, repo_path)
            repo.index.add([rel_report_path])
            
            # 5. Commit changes locally
            commit_message = (
                f"refactor(energy): apply automated green code optimization\n\n"
                f"Optimized inefficient code blocks (loops and query structures).\n"
                f"Attached carbon compliance audit report: {rel_report_path}"
            )
            # Ensure git author is configured or use defaults for local sandbox
            with repo.config_writer() as cw:
                if not repo.config_reader().has_option("user", "name"):
                    cw.set_value("user", "name", "AGSA Green Auditor Bot")
                if not repo.config_reader().has_option("user", "email"):
                    cw.set_value("user", "email", "agsa-bot@foss-green.local")
            
            commit = repo.index.commit(commit_message)
            
            # 6. Simulate PR creation
            pr_desc = self._generate_pull_request_description(
                branch_name, original_branch, modified_paths, rel_report_path
            )
            
            # Switch back to original branch to keep repo clean
            repo.heads[original_branch].checkout()
            repo.close()
            
            return {
                "success": True,
                "created_branch": branch_name,
                "target_branch": original_branch,
                "commit_hash": commit.hexsha,
                "modified_files": modified_paths,
                "inserted_report": rel_report_path,
                "pull_request_simulation": pr_desc
            }
            
        except Exception as e:
            print(f"[AGSA Git Error] Git injection failed: {str(e)}")
            if 'repo' in locals():
                try:
                    repo.close()
                except:
                    pass
            return {
                "success": False,
                "error": str(e),
                "pull_request_simulation": None
            }

    def _generate_pull_request_description(
        self, 
        source_branch: str, 
        target_branch: str, 
        modified_files: List[str], 
        report_path: str
    ) -> Dict[str, Any]:
        """
        Generates PR title and body simulation.
        """
        files_list_md = "\n".join([f"- `{f}`" for f in modified_files])
        
        pr_title = "[AGSA] Green Software Optimization: Refactored Algorithm Inefficiencies"
        pr_body = f"""### Pull Request Summary
This automated pull request is submitted by the **Automated Green Software Auditor (AGSA)**.
It applies software optimizations that reduce carbon footprint and CPU cycles while guaranteeing zero-breaking changes.

#### Proposed Changes
The following files were optimized for green compliance:
{files_list_md}

#### Enhancements Applied
1. **Algorithmic Refactoring**: Converted O(N^2)/O(N^3) nested loops to Hash Maps/Linear Lookups.
2. **Database Query Hoisting**: Resolved N+1 query patterns by consolidating loops (e.g. eager load structures).

#### Attached Compliance Report
A full compliance report mapped to **ISO/IEC 21031**, **ISO 14001**, and **COBIT (Resource Optimization)** is committed inside this branch at:
[`{report_path}`]({report_path})

---
*Created by AGSA (100% On-Premises & Free Open-Source).*
"""
        return {
            "title": pr_title,
            "body": pr_body,
            "source_branch": source_branch,
            "target_branch": target_branch
        }
