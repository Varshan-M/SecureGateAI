import json
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import typer

from securegate_engine.analyzer.project_analyzer import validate_project_directory
from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import SecurityReport
from securegate_engine.pipeline import run_scan_pipeline
from securegate_engine.verification.verification_engine import run_verification

console = Console()


def _print_findings_table(report: SecurityReport) -> None:
    table = Table(title=f"Detected Vulnerabilities ({report.total_vulnerabilities})")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Type", style="white")
    table.add_column("Severity", style="bold")
    table.add_column("File:Line", style="dim")
    table.add_column("Scanner")
    table.add_column("Status", style="green")

    for f in report.initial_findings:
        sev_color = {"Critical": "red", "High": "bright_red", "Medium": "yellow", "Low": "blue"}.get(f.severity.value, "white")
        table.add_row(
            f.id,
            f.type,
            f"[{sev_color}]{f.severity.value}[/{sev_color}]",
            f"{f.file}:{f.line}",
            f.scanner,
            f.status.value,
        )
    console.print(table)


def scan_command(
    project_dir: str = typer.Argument(..., help="Path to target software project"),
    filter_type: str = typer.Option(None, "--filter", "-f", help="Only process vulnerabilities matching this type (e.g. 'SQL Injection')"),
):
    """Scan project, run AI autonomous repair, verify fixes, and generate security report."""
    try:
        validate_project_directory(project_dir)
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1)

    report, json_path, pdf_path = run_scan_pipeline(
        project_dir=project_dir,
        auto_repair=True,
        vuln_filter=filter_type,
        on_stage=lambda msg: console.print(f"[bold cyan]>[/bold cyan] {msg}"),
        on_event=lambda ev: console.print(f"  [dim][{ev.stage}][/dim] {ev.message}") if ev.stage in ("Analyzing", "Plan Generated", "Patch Applied", "Repair Failed") else None,
    )

    _print_findings_table(report)

    if report.modified_files:
        console.print(f"\n[bold]Modified Files:[/bold] {', '.join(report.modified_files)}")

    if report.verification:
        v = report.verification
        color = "green" if "READY FOR DEVELOPER REVIEW" in v.decision_label else ("yellow" if "PARTIALLY" in v.decision_label else "red")
        console.print(
            Panel(
                f"[bold {color}]{v.decision_label}[/bold {color}]\n\n"
                f"Syntax Valid: {v.syntax_valid}\n"
                f"Security/Unit Tests: {v.unit_tests_passed} ({v.unit_tests_summary})\n"
                f"Regression Tests: {v.regression_tests_passed} ({v.regression_tests_summary})\n"
                f"Unresolved Findings: {v.final_findings_count}\n\n"
                f"{v.git_message}",
                title="Verification Result",
            )
        )
    console.print(f"[dim]JSON Report:[/dim] {json_path}")
    console.print(f"[dim]PDF Report:[/dim]  {pdf_path}")


def audit_command(
    project_dir: str = typer.Argument(..., help="Path to target software project"),
    filter_type: str = typer.Option(None, "--filter", "-f", help="Only include vulnerabilities matching this type (e.g. 'SQL Injection')"),
):
    """Perform vulnerability detection only without modifying source files."""
    try:
        validate_project_directory(project_dir)
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1)

    report, json_path, pdf_path = run_scan_pipeline(
        project_dir=project_dir,
        auto_repair=False,
        vuln_filter=filter_type,
        on_stage=lambda msg: console.print(f"[bold cyan]>[/bold cyan] {msg}"),
    )
    _print_findings_table(report)
    console.print(f"[dim]Audit JSON:[/dim] {json_path}")
    console.print(f"[dim]Audit PDF:[/dim]  {pdf_path}")


def verify_command(project_dir: str = typer.Argument(..., help="Path to target software project")):
    """Run security scans and test suites to verify the current project state."""
    try:
        root = validate_project_directory(project_dir)
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print("[bold cyan]>[/bold cyan] Running security verification...")
    result = run_verification(root, initial_findings=[])
    color = "green" if "READY FOR DEVELOPER REVIEW" in result.decision_label else ("yellow" if "PARTIALLY" in result.decision_label else "red")
    console.print(
        Panel(
            f"[bold {color}]{result.decision_label}[/bold {color}]\n\n"
            f"Syntax Valid: {result.syntax_valid}\n"
            f"Security/Unit Tests: {result.unit_tests_passed} ({result.unit_tests_summary})\n"
            f"Regression Tests: {result.regression_tests_passed} ({result.regression_tests_summary})\n"
            f"Findings Remaining: {result.final_findings_count}\n\n"
            f"{result.git_message}",
            title="Verification Status",
        )
    )


def report_command(project_dir: str = typer.Argument(..., help="Path to target software project")):
    """Display the latest security report for a project."""
    try:
        root = validate_project_directory(project_dir)
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1)

    settings = get_settings()
    latest = settings.reports_dir / f"latest_{root.name}.json"
    if not latest.exists():
        console.print(f"[yellow]No report found for {root.name}. Run 'securegate scan {project_dir}' first.[/yellow]")
        raise typer.Exit(code=1)

    report = SecurityReport.model_validate(json.loads(latest.read_text(encoding="utf-8")))
    console.print(Panel(f"Project: {report.project_name}\nReport ID: {report.report_id}\nDecision: {report.final_decision}", title="Latest Security Report"))
    _print_findings_table(report)
