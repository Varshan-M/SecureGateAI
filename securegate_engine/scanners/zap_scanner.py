from typing import List, Tuple
import httpx

from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import (
    ScannerExecutionStatus,
    Severity,
    VulnerabilityFinding,
)


def run_zap_scan(target_url: str | None = None) -> Tuple[List[VulnerabilityFinding], ScannerExecutionStatus]:
    """Run safe passive/baseline check against configured local OWASP ZAP daemon if enabled."""
    settings = get_settings()
    if not settings.zap_enabled:
        return [], ScannerExecutionStatus(
            scanner="OWASP ZAP",
            available=False,
            executed=False,
            success=False,
            message="OWASP ZAP is disabled (ZAP_ENABLED=false). Start ZAP locally and enable to run DAST.",
        )

    base = target_url or settings.zap_base_url
    if not (base.startswith("http://localhost") or base.startswith("http://127.0.0.1")):
        return [], ScannerExecutionStatus(
            scanner="OWASP ZAP",
            available=False,
            executed=False,
            success=False,
            message="Refused DAST scan: target must be a local lab URL (localhost / 127.0.0.1).",
        )

    try:
        resp = httpx.get(f"{base}/JSON/core/view/alerts/", params={"apikey": settings.zap_api_key}, timeout=5.0)
        if resp.status_code != 200:
            return [], ScannerExecutionStatus(
                scanner="OWASP ZAP",
                available=False,
                executed=False,
                success=False,
                message=f"ZAP API returned HTTP {resp.status_code}.",
            )
        alerts = resp.json().get("alerts", [])
        findings: List[VulnerabilityFinding] = []
        risk_map = {"High": Severity.HIGH, "Medium": Severity.MEDIUM, "Low": Severity.LOW, "Informational": Severity.INFO}
        for alert in alerts[:20]:
            findings.append(
                VulnerabilityFinding(
                    id="TEMP",
                    rule_id=str(alert.get("pluginId", "zap")),
                    type=alert.get("name", "DAST Alert"),
                    severity=risk_map.get(alert.get("risk", "Medium"), Severity.MEDIUM),
                    file=alert.get("url", base),
                    line=1,
                    description=alert.get("description", "")[:300],
                    remediation=alert.get("solution", "")[:300],
                    scanner="OWASP ZAP",
                )
            )
        return findings, ScannerExecutionStatus(
            scanner="OWASP ZAP",
            available=True,
            executed=True,
            success=True,
            findings_count=len(findings),
            message=f"OWASP ZAP passive alerts retrieved from {base}.",
        )
    except Exception as exc:
        return [], ScannerExecutionStatus(
            scanner="OWASP ZAP",
            available=False,
            executed=False,
            success=False,
            message=f"OWASP ZAP unreachable at {base}: {exc}",
        )
