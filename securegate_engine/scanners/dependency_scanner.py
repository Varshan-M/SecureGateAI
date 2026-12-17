import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import (
    ScannerExecutionStatus,
    Severity,
    VulnerabilityFinding,
)


def _find_pip_audit() -> str | None:
    found = shutil.which("pip-audit")
    if found:
        return found
    venv_candidate = Path(sys.executable).parent / "pip-audit.exe"
    if venv_candidate.exists():
        return str(venv_candidate)
    venv_unix = Path(sys.executable).parent / "pip-audit"
    if venv_unix.exists():
        return str(venv_unix)
    return None


def run_dependency_scan(project_path: Path) -> Tuple[List[VulnerabilityFinding], ScannerExecutionStatus]:
    """Run pip-audit against requirements.txt files in project_path."""
    settings = get_settings()
    pip_audit_bin = _find_pip_audit()
    if not pip_audit_bin:
        return [], ScannerExecutionStatus(
            scanner="pip-audit",
            available=False,
            executed=False,
            success=False,
            message="pip-audit executable not found.",
        )

    req_files = [
        p for p in project_path.rglob("requirements.txt")
        if ".venv" not in p.parts and "node_modules" not in p.parts
    ]
    if not req_files:
        return [], ScannerExecutionStatus(
            scanner="pip-audit",
            available=True,
            executed=False,
            success=True,
            message="No requirements.txt found in target project.",
        )

    findings: List[VulnerabilityFinding] = []
    errors: List[str] = []

    for req_file in req_files:
        rel = req_file.relative_to(project_path).as_posix()
        try:
            proc = subprocess.run(
                [pip_audit_bin, "-r", str(req_file), "--format", "json"],
                capture_output=True,
                text=True,
                timeout=settings.pip_audit_timeout_seconds,
            )
            if proc.stdout.strip():
                data = json.loads(proc.stdout)
                for dep in data.get("dependencies", []):
                    for vuln in dep.get("vulns", []):
                        fix_versions = ", ".join(vuln.get("fix_versions", [])) or "No fix listed"
                        findings.append(
                            VulnerabilityFinding(
                                id="TEMP",
                                rule_id=vuln.get("id", "pip-audit"),
                                type="Vulnerable Dependency",
                                severity=Severity.HIGH,
                                file=rel,
                                line=1,
                                description=f"Package {dep.get('name')}=={dep.get('version')} has known vulnerability {vuln.get('id')}.",
                                impact=vuln.get("description", "Known CVE in declared Python dependency.")[:300],
                                remediation=f"Evaluate upgrading {dep.get('name')} to fixed version(s): {fix_versions}.",
                                verification_method="Re-run pip-audit after dependency update.",
                                scanner="pip-audit",
                                metadata={"package": dep.get("name"), "version": dep.get("version"), "fix_versions": vuln.get("fix_versions", [])},
                            )
                        )
        except Exception as exc:
            errors.append(f"{rel}: {exc}")

    if errors:
        return findings, ScannerExecutionStatus(
            scanner="pip-audit",
            available=True,
            executed=True,
            success=False,
            findings_count=len(findings),
            message=f"pip-audit encountered errors (offline or resolution issue): {'; '.join(errors)[:200]}",
        )

    return findings, ScannerExecutionStatus(
        scanner="pip-audit",
        available=True,
        executed=True,
        success=True,
        findings_count=len(findings),
        message=f"Scanned {len(req_files)} requirements file(s) with pip-audit.",
    )
