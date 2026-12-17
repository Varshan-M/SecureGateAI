import json
import shutil
import subprocess
from pathlib import Path
from typing import List, Tuple

from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import (
    ScannerExecutionStatus,
    Severity,
    VulnerabilityFinding,
)
from securegate_engine.scanners.builtin_sast import run_builtin_sast

SEMGREP_SEVERITY_MAP = {
    "ERROR": Severity.HIGH,
    "WARNING": Severity.MEDIUM,
    "INFO": Severity.LOW,
}


def run_semgrep_scan(project_path: Path) -> Tuple[List[VulnerabilityFinding], List[ScannerExecutionStatus]]:
    """Run Semgrep CLI if installed, plus SecureGate's built-in AST SAST analyzer."""
    settings = get_settings()
    findings: List[VulnerabilityFinding] = []
    statuses: List[ScannerExecutionStatus] = []

    semgrep_bin = shutil.which("semgrep")
    if semgrep_bin:
        rules_path = settings.rules_dir / "custom"
        cmd = [
            semgrep_bin,
            "--config",
            str(rules_path) if rules_path.exists() else "auto",
            "--json",
            "--quiet",
            str(project_path),
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=settings.semgrep_timeout_seconds,
            )
            if proc.returncode in (0, 1) and proc.stdout.strip():
                data = json.loads(proc.stdout)
                for res in data.get("results", []):
                    rel = Path(res["path"]).resolve().relative_to(project_path.resolve()).as_posix()
                    extra = res.get("extra", {})
                    meta = extra.get("metadata", {})
                    findings.append(
                        VulnerabilityFinding(
                            id="TEMP",
                            rule_id=res.get("check_id", "semgrep-rule"),
                            type=meta.get("category", res.get("check_id", "SAST Finding")),
                            severity=SEMGREP_SEVERITY_MAP.get(extra.get("severity", "WARNING"), Severity.MEDIUM),
                            file=rel,
                            line=res.get("start", {}).get("line", 1),
                            end_line=res.get("end", {}).get("line"),
                            description=extra.get("message", "Semgrep security finding"),
                            scanner="Semgrep",
                            code_snippet=extra.get("lines", "").strip(),
                            cwe=meta.get("cwe"),
                        )
                    )
                statuses.append(
                    ScannerExecutionStatus(
                        scanner="Semgrep",
                        available=True,
                        executed=True,
                        success=True,
                        findings_count=len(findings),
                        message="Semgrep static analysis completed.",
                    )
                )
            else:
                statuses.append(
                    ScannerExecutionStatus(
                        scanner="Semgrep",
                        available=True,
                        executed=True,
                        success=False,
                        message=f"Semgrep exited with code {proc.returncode}: {proc.stderr[:200]}",
                    )
                )
        except Exception as exc:
            statuses.append(
                ScannerExecutionStatus(
                    scanner="Semgrep",
                    available=True,
                    executed=True,
                    success=False,
                    message=f"Semgrep execution error: {exc}",
                )
            )
    else:
        statuses.append(
            ScannerExecutionStatus(
                scanner="Semgrep",
                available=False,
                executed=False,
                success=False,
                message="Semgrep CLI not installed on Windows PATH; using SecureGate Built-in AST SAST.",
            )
        )

    # Always run SecureGate Built-in AST SAST for deep FastAPI/Python checks
    builtin_findings = run_builtin_sast(project_path)
    findings.extend(builtin_findings)
    statuses.append(
        ScannerExecutionStatus(
            scanner="SecureGate-SAST",
            available=True,
            executed=True,
            success=True,
            findings_count=len(builtin_findings),
            message="Built-in Python AST & pattern security analysis completed.",
        )
    )

    return findings, statuses
