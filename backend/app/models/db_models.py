from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.app.database.db import Base


class ProjectRecord(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    path = Column(String(1024), unique=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    scans = relationship("ScanRecord", back_populates="project", cascade="all, delete-orphan")


class ScanRecord(Base):
    __tablename__ = "scans"

    id = Column(String(64), primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    mode = Column(String(32), default="scan", nullable=False)
    status = Column(String(32), default="running", nullable=False)
    progress_message = Column(String(512), default="Queued", nullable=False)
    total_vulnerabilities = Column(Integer, default=0)
    repaired_count = Column(Integer, default=0)
    unresolved_count = Column(Integer, default=0)
    final_decision = Column(String(128), default="PENDING")
    report_json_path = Column(String(1024), default="")
    report_pdf_path = Column(String(1024), default="")
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    project = relationship("ProjectRecord", back_populates="scans")
