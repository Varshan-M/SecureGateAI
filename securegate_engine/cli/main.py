import typer

from securegate_engine.cli.commands import (
    audit_command,
    report_command,
    scan_command,
    verify_command,
)

app = typer.Typer(
    name="securegate",
    help="SecureGate AI — Autonomous Vulnerability Detection, Code Repair & Security Verification CLI.",
    no_args_is_help=True,
)

app.command(name="scan")(scan_command)
app.command(name="audit")(audit_command)
app.command(name="verify")(verify_command)
app.command(name="report")(report_command)


if __name__ == "__main__":
    app()
