from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from drsql_engine.models.vulnerability import SecurityReport


def generate_pdf_report(report: SecurityReport, output_path: Path) -> Path:
    """Render a SecurityReport into a clean PDF document using ReportLab."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output_path), pagesize=LETTER)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("DrSQL — SQL Injection & Security Assessment Report", styles["Title"]))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(f"<b>Report ID:</b> {report.report_id}", styles["Normal"]))
    elements.append(Paragraph(f"<b>Project:</b> {report.project_name} ({report.project_path})", styles["Normal"]))
    elements.append(Paragraph(f"<b>Started:</b> {report.started_at} | <b>Completed:</b> {report.completed_at}", styles["Normal"]))
    elements.append(Paragraph(f"<b>Final Decision:</b> {report.final_decision}", styles["Heading3"]))
    elements.append(Spacer(1, 12))

    # Summary Table
    sev = report.severity_distribution
    summary_data = [
        ["Total Findings", "Critical", "High", "Medium", "Low", "Modified Files"],
        [
            str(report.total_vulnerabilities),
            str(sev.get("Critical", 0)),
            str(sev.get("High", 0)),
            str(sev.get("Medium", 0)),
            str(sev.get("Low", 0)),
            str(len(report.modified_files)),
        ],
    ]
    tbl = Table(summary_data, hAlign="LEFT")
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(tbl)
    elements.append(Spacer(1, 14))

    elements.append(Paragraph("Detected Vulnerabilities & Repair Outcomes", styles["Heading2"]))
    if report.initial_findings:
        rows = [["ID", "Type", "Severity", "File:Line", "Status"]]
        for f in report.initial_findings:
            rows.append([f.id, f.type[:28], f.severity.value, f"{f.file}:{f.line}"[:36], f.status.value])
        vtbl = Table(rows, hAlign="LEFT")
        vtbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#334155")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("PADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        elements.append(vtbl)
    else:
        elements.append(Paragraph("No vulnerabilities detected.", styles["Normal"]))

    elements.append(Spacer(1, 14))
    if report.verification:
        elements.append(Paragraph("Verification Summary", styles["Heading2"]))
        elements.append(Paragraph(f"Syntax Valid: {report.verification.syntax_valid}", styles["Normal"]))
        elements.append(Paragraph(f"Security/Unit Tests: {report.verification.unit_tests_passed} ({report.verification.unit_tests_summary})", styles["Normal"]))
        elements.append(Paragraph(f"Regression Tests: {report.verification.regression_tests_passed} ({report.verification.regression_tests_summary})", styles["Normal"]))
        elements.append(Paragraph(f"Remaining Unresolved Findings: {report.verification.final_findings_count}", styles["Normal"]))

    doc.build(elements)
    return output_path
