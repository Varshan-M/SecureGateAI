import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple

from securegate_engine.analyzer.language_detector import list_source_files
from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import (
    ScannerExecutionStatus,
    Severity,
    VulnerabilityFinding,
)

SECRET_PATTERNS = [
    (
        "Hardcoded Secret / JWT Key",
        re.compile(r'^\s*(JWT_SECRET_KEY|SECRET_KEY|API_KEY|DEV_SERVICE_TOKEN|PASSWORD)\s*=\s*["\']([A-Za-z0-9_\-!@#$%^&*]{12,})["\']'),
    ),
    (
        "Hardcoded API Token",
        re.compile(r'(ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}|sk-[A-Za-z0-9]{20,})'),
    ),
]


def _redact(secret: str) -> str:
    if len(secret) <= 8:
        return "****"
    return f"{secret[:4]}...{secret[-4:]}"


def _run_builtin_secret_scan(project_path: Path) -> List[VulnerabilityFinding]:
    findings: List[VulnerabilityFinding] = []
    files = list_source_files(project_path, extensions=[".py", ".ts", ".tsx", ".js", ".json", ".yml", ".yaml"])

    for file_path in files:
        rel = file_path.relative_to(project_path).as_posix()
        if "tests/" in rel or file_path.name.startswith("test_") or ".env.example" in file_path.name:
            continue
        lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
        for idx, line in enumerate(lines, start=1):
            if "os.getenv" in line or "os.environ" in line:
                continue
            for label, pattern in SECRET_PATTERNS:
                match = pattern.search(line)
                if match:
                    raw_val = match.group(match.lastindex or 0)
                    findings.append(
                        VulnerabilityFinding(
                            id="TEMP",
                            rule_id="securegate-hardcoded-secret",
                            type="Hardcoded Credentials",
                            severity=Severity.CRITICAL,
                            file=rel,
                            line=idx,
                            description=f"{label} detected in tracked source file (redacted: {_redact(raw_val)}).",
                            impact="Exposed credentials allow attackers to forge tokens or access protected services.",
                            remediation="Remove the hardcoded literal and load it via os.getenv(...) with a safe .env.example entry.",
                            verification_method="Confirm literal secret is absent from source and loaded from environment variables.",
                            scanner="SecureGate-Secrets",
                            code_snippet=f"{line.split('=')[0].strip()} = '<REDACTED>'",
                            cwe="CWE-798",
                        )
                    )
    return findings


def run_secrets_scan(project_path: Path) -> Tuple[List[VulnerabilityFinding], List[ScannerExecutionStatus]]:
    """Run Gitleaks if available, plus SecureGate built-in redacted secret scanner."""
    settings = get_settings()
    findings: List[VulnerabilityFinding] = []
    statuses: List[ScannerExecutionStatus] = []

    gitleaks_bin = shutil.which("gitleaks")
    if gitleaks_bin:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            report_file = Path(tmp.name)
        try:
            proc = subprocess.run(
                [
                    gitleaks_bin,
                    "detect",
                    "--source",
                    str(project_path),
                    "--no-git",
                    "--report-format",
                    "json",
                    "--report-path",
                    str(report_file),
                ],
                capture_output=True,
                text=True,
                timeout=settings.gitleaks_timeout_seconds,
            )
            if report_file.exists() and report_file.read_text(encoding="utf-8").strip():
                items = json.loads(report_file.read_text(encoding="utf-8"))
                for item in items:
                    rel = Path(item.get("File", "")).as_posix()
                    findings.append(
                        VulnerabilityFinding(
                            id="TEMP",
                            rule_id=item.get("RuleID", "gitleaks"),
                            type="Hardcoded Credentials",
                            severity=Severity.CRITICAL,
                            file=rel,
                            line=item.get("StartLine", 1),
                            description=f"Gitleaks detected potential secret ({item.get('Description', 'Secret')}).",
                            scanner="Gitleaks",
                            code_snippet="<REDACTED>",
                            cwe="CWE-798",
                        )
                    )
            statuses.append(
                ScannerExecutionStatus(
                    scanner="Gitleaks",
                    available=True,
                    executed=True,
                    success=proc.returncode in (0, 1),
                    findings_count=len(findings),
                    message="Gitleaks secret scan completed.",
                )
            )
        except Exception as exc:
            statuses.append(
                ScannerExecutionStatus(
                    scanner="Gitleaks",
                    available=True,
                    executed=True,
                    success=False,
                    message=f"Gitleaks error: {exc}",
                )
            )
        finally:
            report_file.unlink(missing_ok=True)
    else:
        statuses.append(
            ScannerExecutionStatus(
                scanner="Gitleaks",
                available=False,
                executed=False,
                success=False,
                message="Gitleaks CLI not installed on Windows PATH; using SecureGate Built-in Secret Scanner.",
            )
        )

    builtin_findings = _run_builtin_secret_scan(project_path)
    findings.extend(builtin_findings)
    statuses.append(
        ScannerExecutionStatus(
            scanner="SecureGate-Secrets",
            available=True,
            executed=True,
            success=True,
            findings_count=len(builtin_findings),
            message="Built-in redacted secret scan completed.",
        )
    )
    return findings, statuses
