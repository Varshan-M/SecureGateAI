from pathlib import Path
from typing import List

from securegate_engine.models.vulnerability import VerificationResult, VulnerabilityFinding
from securegate_engine.verification.decision_engine import evaluate_verification
from securegate_engine.verification.security_retester import rescan_project, validate_project_syntax
from securegate_engine.verification.test_runner import run_pytest_suite


def run_verification(
    project_path: Path,
    initial_findings: List[VulnerabilityFinding],
) -> VerificationResult:
    """Run full 5-stage evidence-based verification after repairs."""
    syntax_valid, syntax_errors = validate_project_syntax(project_path)
    final_findings, scanner_statuses = rescan_project(project_path)

    tests_dir = project_path / "tests"
    sec_test_file = tests_dir / "test_security.py"
    reg_test_file = tests_dir / "test_ecommerce.py"

    if sec_test_file.exists():
        unit_ok, unit_summary = run_pytest_suite(sec_test_file)
    elif tests_dir.exists():
        unit_ok, unit_summary = run_pytest_suite(tests_dir)
    else:
        unit_ok, unit_summary = False, "No security/unit test suite found in target project."

    if reg_test_file.exists():
        reg_ok, reg_summary = run_pytest_suite(reg_test_file)
    elif tests_dir.exists():
        reg_ok, reg_summary = unit_ok, unit_summary
    else:
        reg_ok, reg_summary = False, "No regression test suite found in target project."

    return evaluate_verification(
        syntax_valid=syntax_valid,
        syntax_errors=syntax_errors,
        initial_findings=initial_findings,
        final_findings=final_findings,
        unit_tests_passed=unit_ok,
        unit_tests_summary=unit_summary,
        regression_tests_passed=reg_ok,
        regression_tests_summary=reg_summary,
        scanner_statuses=scanner_statuses,
    )
