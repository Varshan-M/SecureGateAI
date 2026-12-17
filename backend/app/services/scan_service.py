import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
import uuid

from backend.app.database.db import SessionLocal
from backend.app.models.db_models import ProjectRecord, ScanRecord
from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import SecurityReport
from securegate_engine.pipeline import run_scan_pipeline


def execute_scan_job(scan_id: str, project_path: str, auto_repair: bool = True) -> None:
    """Background worker that executes the SecureGate pipeline and updates SQLite."""
    db = SessionLocal()
    try:
        scan = db.query(ScanRecord).filter(ScanRecord.id == scan_id).first()
        if not scan:
            return

        def on_stage(msg: str):
            scan.progress_message = msg
            db.commit()

        report, json_path, pdf_path = run_scan_pipeline(
            project_dir=project_path,
            auto_repair=auto_repair,
            on_stage=on_stage,
        )

        repaired = sum(1 for r in report.repair_results if r.success)
        unresolved = (
            report.verification.final_findings_count
            if report.verification
            else max(0, report.total_vulnerabilities - repaired)
        )

        scan.status = "completed"
        scan.progress_message = "Completed"
        scan.total_vulnerabilities = report.total_vulnerabilities
        scan.repaired_count = repaired
        scan.unresolved_count = unresolved
        scan.final_decision = report.final_decision
        scan.report_json_path = str(json_path)
        scan.report_pdf_path = str(pdf_path)
        scan.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        scan = db.query(ScanRecord).filter(ScanRecord.id == scan_id).first()
        if scan:
            scan.status = "failed"
            scan.progress_message = f"Error: {exc}"
            scan.final_decision = "VERIFICATION FAILED — NOT READY FOR PUSH"
            scan.completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()


def load_all_reports() -> List[SecurityReport]:
    settings = get_settings()
    reports: List[SecurityReport] = []
    if not settings.reports_dir.exists():
        return reports
    for p in sorted(settings.reports_dir.glob("SG-RPT-*.json"), reverse=True):
        try:
            reports.append(SecurityReport.model_validate(json.loads(p.read_text(encoding="utf-8"))))
        except Exception:
            continue
    return reports


def load_report_by_id(report_id: str) -> Optional[SecurityReport]:
    settings = get_settings()
    path = settings.reports_dir / f"{report_id}.json"
    if not path.exists():
        return None
    return SecurityReport.model_validate(json.loads(path.read_text(encoding="utf-8")))
