import os
import re
import json
from typing import List, Dict, Any, Optional

class EnergySmell:
    def __init__(self, file_path: str, line_number: int, smell_type: str, severity: str, description: str, snippet: str):
        self.file_path = file_path
        self.line_number = line_number
        self.smell_type = smell_type
        self.severity = severity
        self.description = description
        self.snippet = snippet

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_path": self.file_path,
            "line_number": self.line_number,
            "smell_type": self.smell_type,
            "severity": self.severity,
            "description": self.description,
            "snippet": self.snippet
        }

class StaticProfilerParser:
    """
    Parser for Static Code Profilers (ecoCode / SonarQube Community Edition).
    Includes deterministic fallback parser for PHP and Python source codes to
    detect energy smells without LLM invocation.
    """
    
    def __init__(self):
        # Patterns for ORM query or database call inside loops
        # PHP Laravel/CodeIgniter DB queries
        self.php_query_pattern = re.compile(
            r'(\$this->db->query|\$db->|DB::|->where\b|->get\b|->select\b|->first\b|->find\b|->update\b|->insert\b)', 
            re.IGNORECASE
        )
        # Python Django/SQLAlchemy DB queries
        self.py_query_pattern = re.compile(
            r'(\.objects\.(filter|get|all|create|update)|execute\(|select\(|session\.query)', 
            re.IGNORECASE
        )

        # Loop definitions
        self.php_loop_pattern = re.compile(r'\b(for|foreach|while)\s*\(', re.IGNORECASE)
        self.py_loop_pattern = re.compile(r'^\s*\b(for|while)\b', re.IGNORECASE)

    def parse_sonarqube_report(self, report_path: str) -> List[EnergySmell]:
        """
        Parses ecoCode / SonarQube JSON exports containing code smells.
        """
        smells = []
        if not os.path.exists(report_path):
            return smells
            
        try:
            with open(report_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)
                
            # Parse SonarQube standard issues schema
            issues = report_data.get("issues", [])
            for issue in issues:
                # ecoCode tags are typically "green-it", "energy-efficiency", "ecocode"
                tags = issue.get("tags", [])
                is_energy_smell = any(tag in ["green-it", "energy-efficiency", "ecocode", "sustainability"] for tag in tags)
                
                # Check for rules related to loop nesting or queries in loops
                rule = issue.get("rule", "")
                if is_energy_smell or "nested-loop" in rule or "n-plus-one" in rule:
                    text_range = issue.get("textRange", {})
                    smells.append(EnergySmell(
                        file_path=issue.get("component", ""),
                        line_number=text_range.get("startLine", 0),
                        smell_type=rule.split(":")[-1] if ":" in rule else rule,
                        severity=issue.get("severity", "MAJOR"),
                        description=issue.get("message", "Detected energy smell from static analysis"),
                        snippet=""
                    ))
        except Exception as e:
            print(f"Error parsing SonarQube report: {str(e)}")
            
        return smells

    def scan_local_repository(self, repo_path: str) -> List[EnergySmell]:
        """
        Scans a local repository directory dynamically for energy smells in PHP and Python files.
        Detects:
        1. Nested loops (depth >= 3)
        2. Database queries/ORM calls inside loop blocks (N+1 queries)
        """
        smells = []
        if not os.path.exists(repo_path):
            return smells

        for root, _, files in os.walk(repo_path):
            for file in files:
                if file.endswith(('.php', '.py')):
                    file_path = os.path.join(root, file)
                    normalized_path = file_path.replace("\\", "/")
                    smells.extend(self._scan_file(normalized_path))
        return smells

    def _scan_file(self, file_path: str) -> List[EnergySmell]:
        smells = []
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Failed to read file {file_path}: {e}")
            return smells

        is_php = file_path.endswith('.php')
        is_python = file_path.endswith('.py')

        if is_php:
            smells.extend(self._scan_php(file_path, lines))
        elif is_python:
            smells.extend(self._scan_python(file_path, lines))

        return smells

    def _scan_php(self, file_path: str, lines: List[str]) -> List[EnergySmell]:
        smells = []
        # A simple stack-based parser to track braces and find loops
        loop_braces = []  # indices of loops in stack
        brace_count = 0

        for idx, line in enumerate(lines):
            line_num = idx + 1
            cleaned = line.strip()

            # Track open braces and loops
            if '{' in cleaned:
                brace_count += 1
            
            # Simple check for loop start
            if self.php_loop_pattern.search(cleaned):
                loop_braces.append({
                    "line": line_num,
                    "depth": len(loop_braces) + 1,
                    "brace_level": brace_count
                })
                # Check for nested loops (depth >= 3)
                if len(loop_braces) >= 3:
                    snippet = self._get_snippet(lines, idx)
                    smells.append(EnergySmell(
                        file_path=file_path,
                        line_number=line_num,
                        smell_type="EXCESSIVE_NESTED_LOOP",
                        severity="CRITICAL",
                        description=f"Deeply nested loop (Depth: {len(loop_braces)}). High CPU utilization.",
                        snippet=snippet
                    ))

            # Check for N+1 queries in loops
            if len(loop_braces) > 0:
                if self.php_query_pattern.search(cleaned):
                    snippet = self._get_snippet(lines, idx)
                    smells.append(EnergySmell(
                        file_path=file_path,
                        line_number=line_num,
                        smell_type="N_PLUS_ONE_QUERY",
                        severity="CRITICAL",
                        description="Database query / ORM call executed inside a loop. Triggers N+1 overhead.",
                        snippet=snippet
                    ))

            # Detect closing of loops
            if '}' in cleaned:
                # Find matching loop
                loop_braces = [l for l in loop_braces if l["brace_level"] < brace_count]
                brace_count -= 1

        return smells

    def _scan_python(self, file_path: str, lines: List[str]) -> List[EnergySmell]:
        smells = []
        # Python relies on indentation. Track indentation of active loops.
        loop_indentations = []  # list of indentation spaces count

        for idx, line in enumerate(lines):
            line_num = idx + 1
            # Skip empty lines or comments
            if not line.strip() or line.strip().startswith('#'):
                continue

            current_indent = len(line) - len(line.lstrip())

            # Clear out loops that have higher indentation than current line
            loop_indentations = [ind for ind in loop_indentations if ind < current_indent]

            # Detect loop start
            if self.py_loop_pattern.search(line):
                loop_indentations.append(current_indent)
                # Check depth
                if len(loop_indentations) >= 3:
                    snippet = self._get_snippet(lines, idx)
                    smells.append(EnergySmell(
                        file_path=file_path,
                        line_number=line_num,
                        smell_type="EXCESSIVE_NESTED_LOOP",
                        severity="CRITICAL",
                        description=f"Deeply nested Python loop (Depth: {len(loop_indentations)}). High CPU utilization.",
                        snippet=snippet
                    ))

            # Detect N+1 queries in loops
            if len(loop_indentations) > 0:
                if self.py_query_pattern.search(line):
                    snippet = self._get_snippet(lines, idx)
                    smells.append(EnergySmell(
                        file_path=file_path,
                        line_number=line_num,
                        smell_type="N_PLUS_ONE_QUERY",
                        severity="CRITICAL",
                        description="Local database or ORM invocation detected inside Python loop context.",
                        snippet=snippet
                    ))

        return smells

    def _get_snippet(self, lines: List[str], current_idx: int) -> str:
        start = max(0, current_idx - 2)
        end = min(len(lines), current_idx + 3)
        return "".join(lines[start:end])
