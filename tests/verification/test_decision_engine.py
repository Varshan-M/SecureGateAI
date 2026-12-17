from drsql_engine.models.vulnerability import (
    ScannerExecutionStatus,
    Severity,
    VerificationDecision,
    VulnerabilityFinding,
)
from drsql_engine.verification.decision_engine import evaluate_verification


def test_decision_verified_when_all_clean():
    statuses = [
        ScannerExecutionStatus(scanner="DrSQL-SAST", available=True, executed=True, success=True)
    ]
    res = evaluate_verification(
        syntax_valid=True,
        syntax_errors=[],
        initial_findings=[],
        final_findings=[],
        unit_tests_passed=True,
        unit_tests_summary="5 passed",
        regression_tests_passed=True,
        regression_tests_summary="5 passed",
        scanner_statuses=statuses,
    )
    assert res.decision == VerificationDecision.VERIFIED
    assert "READY FOR DEVELOPER REVIEW" in res.decision_label


def test_decision_failed_when_high_finding_remains():
    remaining = [
        VulnerabilityFinding(
            id="DRSQL-001",
            type="SQL Injection",
            severity=Severity.HIGH,
            file="app.py",
            line=10,
            description="SQLi",
            scanner="DrSQL-SAST",
        )
    ]
    res = evaluate_verification(
        syntax_valid=True,
        syntax_errors=[],
        initial_findings=remaining,
        final_findings=remaining,
        unit_tests_passed=False,
        unit_tests_summary="1 failed",
        regression_tests_passed=True,
        regression_tests_summary="5 passed",
        scanner_statuses=[],
    )
    assert res.decision == VerificationDecision.VERIFICATION_FAILED
    assert "NOT READY FOR PUSH" in res.decision_label
