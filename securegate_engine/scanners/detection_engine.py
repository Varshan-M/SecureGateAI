from pathlib import Path
from typing import Dict, List, Tuple

from securegate_engine.models.vulnerability import (
    ScannerExecutionStatus,
    VulnerabilityFinding,
)
from securegate_engine.scanners.dependency_scanner import run_dependency_scan
from securegate_engine.scanners.secrets_scanner import run_secrets_scan
from securegate_engine.scanners.semgrep_scanner import run_semgrep_scan
from securegate_engine.scanners.zap_scanner import run_zap_scan


def run_all_scanners(project_path: Path) -> Tuple[List[VulnerabilityFinding], List[ScannerExecutionStatus]]:
    """Run all configured security scanners, deduplicate findings, and assign SG-XXX IDs."""
    raw_findings: List[VulnerabilityFinding] = []
    statuses: List[ScannerExecutionStatus] = []

    sast_findings, sast_statuses = run_semgrep_scan(project_path)
    raw_findings.extend(sast_findings)
    statuses.extend(sast_statuses)

    dep_findings, dep_status = run_dependency_scan(project_path)
    raw_findings.extend(dep_findings)
    statuses.append(dep_status)

    sec_findings, sec_statuses = run_secrets_scan(project_path)
    raw_findings.extend(sec_findings)
    statuses.extend(sec_statuses)

    zap_findings, zap_status = run_zap_scan()
    raw_findings.extend(zap_findings)
    statuses.append(zap_status)

    # Deduplicate by (file, line, type)
    deduped: Dict[Tuple[str, int, str], VulnerabilityFinding] = {}
    for finding in raw_findings:
        key = (finding.file, finding.line, finding.type)
        if key not in deduped:
            deduped[key] = finding

    final_findings: List[VulnerabilityFinding] = []
    for idx, finding in enumerate(deduped.values(), start=1):
        finding.id = f"SG-{idx:03d}"
        final_findings.append(finding)

    return final_findings, statuses
