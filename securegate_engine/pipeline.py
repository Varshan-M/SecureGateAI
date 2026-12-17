from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, List, Optional, Tuple
import uuid

from securegate_engine.agent.repair_agent import repair_vulnerabilities
from securegate_engine.analyzer.project_analyzer import analyze_project
from securegate_engine.git.git_manager import GitManager
from securegate_engine.models.vulnerability import (
    ActivityEvent,
    RepairResult,
    SecurityReport,
    VerificationResult,
)
from securegate_engine.reports.report_generator import build_and_save_report
from securegate_engine.scanners.detection_engine import run_all_scanners
from securegate_engine.verification.verification_engine import run_verification


def run_scan_pipeline(
    project_dir: str | Path,
    auto_repair: bool = True,
    vuln_filter: Optional[str] = None,
    on_stage: Optional[Callable[[str], None]] = None,
    on_event: Optional[Callable[[ActivityEvent], None]] = None,
) -> Tuple[SecurityReport, Path, Path]:
    """Unified Detect -> Understand -> Repair -> Verify -> Report pipeline."""
    def notify(msg: str):
        if on_stage:
            on_stage(msg)

    started_at = datetime.now(timezone.utc).isoformat()
    report_id = f"SG-RPT-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
    activities: List[ActivityEvent] = []

    def record(ev: ActivityEvent):
        activities.append(ev)
        if on_event:
            on_event(ev)

    notify("Initializing SecureGate AI...")
    profile = analyze_project(project_dir)
    git_info = GitManager(profile.root_path).get_status()

    notify(f"Analyzing project structure ({profile.total_files} files)...")
    record(ActivityEvent(stage="Analysis", message=f"Analyzed {profile.name} ({profile.total_files} files)."))

    notify("Running vulnerability scanners...")
    findings, scanner_statuses = run_all_scanners(profile.root_path)
    if vuln_filter:
        needle = vuln_filter.strip().lower()
        findings = [
            f for f in findings
            if needle in f.type.lower() or needle in f.id.lower()
        ]
    for f in findings:
        record(ActivityEvent(stage="Detected", message=f"{f.id}: {f.type} ({f.severity.value}) in {f.file}:{f.line}", vulnerability_id=f.id, file=f.file))

    notify(f"Vulnerabilities detected: {len(findings)}")

    repair_results: List[RepairResult] = []
    verification: Optional[VerificationResult] = None

    if auto_repair and findings:
        notify("Starting AI repair agent...")
        repair_results, repair_events = repair_vulnerabilities(profile.root_path, findings, on_event=on_event)
        activities.extend(repair_events)

        notify("Running security verification...")
        verification = run_verification(profile.root_path, findings)
        record(ActivityEvent(stage="Verification", message=f"Verification completed: {verification.decision_label}"))
        notify(f"Verification result: {verification.decision_label}")
    elif auto_repair and not findings:
        notify("Running security verification...")
        verification = run_verification(profile.root_path, findings)
        record(ActivityEvent(stage="Verification", message=f"Verification completed: {verification.decision_label}"))

    report, json_path, pdf_path = build_and_save_report(
        report_id=report_id,
        project_name=profile.name,
        project_path=profile.root_path,
        started_at=started_at,
        scanner_statuses=scanner_statuses,
        initial_findings=findings,
        repair_results=repair_results,
        verification=verification,
        activities=activities,
        git_branch=git_info.branch,
        git_dirty=git_info.is_dirty,
    )
    notify(f"Report generated: {json_path.name}")
    return report, json_path, pdf_path
