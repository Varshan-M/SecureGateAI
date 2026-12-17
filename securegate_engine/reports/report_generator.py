import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import (
    ActivityEvent,
    RepairResult,
    ScannerExecutionStatus,
    SecurityReport,
    Severity,
    VerificationResult,
    VulnerabilityFinding,
)
from securegate_engine.reports.pdf_generator import generate_pdf_report


def compute_severity_distribution(findings: List[VulnerabilityFinding]) -> Dict[str, int]:
    dist = {s.value: 0 for s in Severity}
    for f in findings:
        dist[f.severity.value] = dist.get(f.severity.value, 0) + 1
    return dist


def build_and_save_report(
    report_id: str,
    project_name: str,
    project_path: Path,
    started_at: str,
    scanner_statuses: List[ScannerExecutionStatus],
    initial_findings: List[VulnerabilityFinding],
    repair_results: List[RepairResult],
    verification: Optional[VerificationResult],
    activities: List[ActivityEvent],
    git_branch: Optional[str] = None,
    git_dirty: Optional[bool] = None,
) -> Tuple[SecurityReport, Path, Path]:
    settings = get_settings()
    settings.reports_dir.mkdir(parents=True, exist_ok=True)

    modified_files = sorted({r.affected_file for r in repair_results if r.success})
    tools_used = [s.scanner for s in scanner_statuses if s.executed]
    final_decision = verification.decision_label if verification else "AUDIT ONLY — NO REPAIRS APPLIED"

    report = SecurityReport(
        report_id=report_id,
        project_name=project_name,
        project_path=str(project_path),
        started_at=started_at,
        completed_at=datetime.now(timezone.utc).isoformat(),
        tools_used=tools_used,
        scanner_statuses=scanner_statuses,
        total_vulnerabilities=len(initial_findings),
        severity_distribution=compute_severity_distribution(initial_findings),
        initial_findings=initial_findings,
        repair_results=repair_results,
        modified_files=modified_files,
        verification=verification,
        activities=activities,
        final_decision=final_decision,
        git_branch=git_branch,
        git_dirty=git_dirty,
    )

    json_path = settings.reports_dir / f"{report_id}.json"
    pdf_path = settings.reports_dir / f"{report_id}.pdf"
    json_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    generate_pdf_report(report, pdf_path)

    # Also update latest pointer
    latest_path = settings.reports_dir / f"latest_{project_name}.json"
    latest_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")

    return report, json_path, pdf_path
