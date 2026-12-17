from typing import List

from securegate_engine.models.vulnerability import (
    ScannerExecutionStatus,
    Severity,
    VerificationDecision,
    VerificationResult,
    VulnerabilityFinding,
)


def evaluate_verification(
    syntax_valid: bool,
    syntax_errors: List[str],
    initial_findings: List[VulnerabilityFinding],
    final_findings: List[VulnerabilityFinding],
    unit_tests_passed: bool,
    unit_tests_summary: str,
    regression_tests_passed: bool,
    regression_tests_summary: str,
    scanner_statuses: List[ScannerExecutionStatus],
) -> VerificationResult:
    """Evidence-based verification decision engine."""
    incomplete_checks: List[str] = []
    optional_tools = {"Semgrep", "Gitleaks", "OWASP ZAP"}
    for st in scanner_statuses:
        if not st.executed and st.scanner not in optional_tools:
            incomplete_checks.append(f"{st.scanner}: {st.message}")

    high_or_crit_remaining = [
        f for f in final_findings if f.severity in (Severity.CRITICAL, Severity.HIGH)
    ]

    if not syntax_valid or not unit_tests_passed or not regression_tests_passed or high_or_crit_remaining:
        decision = VerificationDecision.VERIFICATION_FAILED
        label = "VERIFICATION FAILED — NOT READY FOR PUSH"
        git_msg = "Verification failed. Unresolved security issues remain. Do not treat this project as ready for Git push."
    elif final_findings or incomplete_checks:
        decision = VerificationDecision.PARTIALLY_VERIFIED
        label = "PARTIALLY VERIFIED — REVIEW REQUIRED"
        git_msg = "Partial verification completed. Review unresolved findings or skipped optional scanners before pushing to GitHub."
    else:
        decision = VerificationDecision.VERIFIED
        label = "VERIFIED — READY FOR DEVELOPER REVIEW"
        git_msg = "SecureGate AI verification completed. Review the modified files and security report before manually pushing your changes to GitHub."

    resolved_count = max(0, len(initial_findings) - len(final_findings))

    return VerificationResult(
        decision=decision,
        decision_label=label,
        syntax_valid=syntax_valid,
        syntax_errors=syntax_errors,
        initial_findings_count=len(initial_findings),
        final_findings_count=len(final_findings),
        resolved_count=resolved_count,
        unresolved_findings=final_findings,
        unit_tests_passed=unit_tests_passed,
        unit_tests_summary=unit_tests_summary,
        regression_tests_passed=regression_tests_passed,
        regression_tests_summary=regression_tests_summary,
        scanner_statuses=scanner_statuses,
        incomplete_checks=incomplete_checks,
        git_message=git_msg,
    )
