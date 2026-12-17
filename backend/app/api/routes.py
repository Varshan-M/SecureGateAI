from pathlib import Path
from typing import Optional
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.database.db import get_db
from backend.app.models.db_models import ProjectRecord, ScanRecord
from backend.app.services.scan_service import (
    execute_scan_job,
    load_all_reports,
    load_report_by_id,
)
from securegate_engine.analyzer.project_analyzer import validate_project_directory
from securegate_engine.config.settings import get_settings
from securegate_engine.verification.verification_engine import run_verification

router = APIRouter(prefix="/api", tags=["SecureGate API"])


class ProjectRegisterRequest(BaseModel):
    name: Optional[str] = None
    path: str


class ScanStartRequest(BaseModel):
    project_path: str
    auto_repair: bool = True


@router.get("/dashboard/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    projects_count = db.query(ProjectRecord).count()
    reports = load_all_reports()

    latest = reports[0] if reports else None
    total_detected = sum(r.total_vulnerabilities for r in reports)
    total_repaired = sum(sum(1 for rr in r.repair_results if rr.success) for r in reports)
    total_unresolved = sum(
        (r.verification.final_findings_count if r.verification else r.total_vulnerabilities)
        for r in reports
    )
    verified_runs = sum(1 for r in reports if r.verification and "READY FOR DEVELOPER REVIEW" in r.verification.decision_label)
    success_rate = round((verified_runs / len(reports)) * 100, 1) if reports else 0.0

    return {
        "total_projects_scanned": max(projects_count, len({r.project_path for r in reports})),
        "total_vulnerabilities_detected": total_detected,
        "vulnerabilities_repaired": total_repaired,
        "vulnerabilities_unresolved": total_unresolved,
        "verification_success_rate": success_rate,
        "latest_scan": latest.model_dump() if latest else None,
        "severity_distribution": latest.severity_distribution if latest else {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0},
    }


@router.post("/projects/register")
def register_project(payload: ProjectRegisterRequest, db: Session = Depends(get_db)):
    try:
        root = validate_project_directory(payload.path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    existing = db.query(ProjectRecord).filter(ProjectRecord.path == str(root)).first()
    if existing:
        return existing

    proj = ProjectRecord(name=payload.name or root.name, path=str(root))
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return proj


@router.get("/projects")
def list_projects(db: Session = Depends(get_db)):
    return db.query(ProjectRecord).order_by(ProjectRecord.created_at.desc()).all()


@router.get("/projects/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(ProjectRecord).filter(ProjectRecord.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return proj


@router.post("/scans/start")
def start_scan(payload: ScanStartRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    try:
        root = validate_project_directory(payload.project_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    proj = db.query(ProjectRecord).filter(ProjectRecord.path == str(root)).first()
    if not proj:
        proj = ProjectRecord(name=root.name, path=str(root))
        db.add(proj)
        db.commit()
        db.refresh(proj)

    scan_id = f"SCAN-{uuid.uuid4().hex[:10].upper()}"
    scan = ScanRecord(
        id=scan_id,
        project_id=proj.id,
        mode="scan" if payload.auto_repair else "audit",
        status="running",
        progress_message="Initializing SecureGate AI...",
    )
    db.add(scan)
    db.commit()

    background_tasks.add_task(execute_scan_job, scan_id, str(root), payload.auto_repair)
    return {"scan_id": scan_id, "status": "running", "project": proj.name}


@router.get("/scans")
def list_scans(db: Session = Depends(get_db)):
    return db.query(ScanRecord).order_by(ScanRecord.started_at.desc()).all()


@router.get("/scans/{scan_id}")
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    scan = db.query(ScanRecord).filter(ScanRecord.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan


@router.get("/scans/{scan_id}/progress")
def get_scan_progress(scan_id: str, db: Session = Depends(get_db)):
    scan = db.query(ScanRecord).filter(ScanRecord.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return {
        "scan_id": scan.id,
        "status": scan.status,
        "progress_message": scan.progress_message,
        "final_decision": scan.final_decision,
    }


@router.get("/vulnerabilities")
def list_vulnerabilities(severity: Optional[str] = None, status: Optional[str] = None):
    reports = load_all_reports()
    if not reports:
        return []
    findings = reports[0].initial_findings
    if severity:
        findings = [f for f in findings if f.severity.value.lower() == severity.lower()]
    if status:
        findings = [f for f in findings if f.status.value.lower() == status.lower()]
    return [f.model_dump() for f in findings]


@router.get("/vulnerabilities/{vuln_id}")
def get_vulnerability(vuln_id: str):
    reports = load_all_reports()
    if reports:
        for f in reports[0].initial_findings:
            if f.id == vuln_id:
                return f.model_dump()
    raise HTTPException(status_code=404, detail="Vulnerability not found")


@router.post("/repairs/start")
def start_repair(payload: ScanStartRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    payload.auto_repair = True
    return start_scan(payload, background_tasks, db)


@router.get("/repairs/{repair_id}")
def get_repair(repair_id: str):
    reports = load_all_reports()
    if reports:
        for rr in reports[0].repair_results:
            if rr.vulnerability_id == repair_id:
                return rr.model_dump()
    raise HTTPException(status_code=404, detail="Repair record not found")


@router.get("/repairs/{repair_id}/diff")
def get_repair_diff(repair_id: str):
    reports = load_all_reports()
    if reports:
        for rr in reports[0].repair_results:
            if rr.vulnerability_id == repair_id:
                return {"vulnerability_id": rr.vulnerability_id, "file": rr.affected_file, "diff": rr.diff}
    raise HTTPException(status_code=404, detail="Repair diff not found")


@router.post("/verification/start")
def start_verification(payload: ProjectRegisterRequest):
    try:
        root = validate_project_directory(payload.path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    result = run_verification(root, initial_findings=[])
    return result.model_dump()


@router.get("/verification/{verification_id}")
def get_verification(verification_id: str):
    report = load_report_by_id(verification_id)
    if not report or not report.verification:
        raise HTTPException(status_code=404, detail="Verification report not found")
    return report.verification.model_dump()


@router.get("/reports")
def list_reports():
    reports = load_all_reports()
    return [
        {
            "report_id": r.report_id,
            "project_name": r.project_name,
            "started_at": r.started_at,
            "completed_at": r.completed_at,
            "total_vulnerabilities": r.total_vulnerabilities,
            "modified_files": r.modified_files,
            "final_decision": r.final_decision,
        }
        for r in reports
    ]


@router.get("/reports/{report_id}")
def get_report(report_id: str):
    report = load_report_by_id(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report.model_dump()


@router.get("/reports/{report_id}/download")
def download_report(report_id: str, format: str = "pdf"):
    settings = get_settings()
    if format.lower() == "json":
        path = settings.reports_dir / f"{report_id}.json"
        if not path.exists():
            raise HTTPException(status_code=404, detail="JSON report not found")
        return FileResponse(path, media_type="application/json", filename=f"{report_id}.json")

    path = settings.reports_dir / f"{report_id}.pdf"
    if not path.exists():
        raise HTTPException(status_code=404, detail="PDF report not found")
    return FileResponse(path, media_type="application/pdf", filename=f"{report_id}.pdf")
