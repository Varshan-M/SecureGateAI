import ast
import re
from pathlib import Path
from typing import List

from securegate_engine.analyzer.language_detector import list_source_files
from securegate_engine.models.vulnerability import Severity, VulnerabilityFinding


def _read_lines(path: Path) -> List[str]:
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return []


def run_builtin_sast(project_path: Path) -> List[VulnerabilityFinding]:
    """AST and pattern-based static analysis for Python FastAPI/SQLite projects."""
    findings: List[VulnerabilityFinding] = []
    py_files = list_source_files(project_path, extensions=[".py"])

    for file_path in py_files:
        rel_path = file_path.relative_to(project_path).as_posix()
        # Skip test files during vulnerability scanning
        if "tests/" in rel_path or file_path.name.startswith("test_"):
            continue

        content = file_path.read_text(encoding="utf-8", errors="replace")
        lines = content.splitlines()

        # 1. AST analysis for SQL Injection (BinOp/JoinedStr in execute() or query assignment)
        try:
            tree = ast.parse(content, filename=str(file_path))
        except SyntaxError:
            continue

        for node in ast.walk(tree):
            # Detect query = "SELECT ..." + var or f"SELECT ... {var}"
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and "query" in target.id.lower():
                        if isinstance(node.value, (ast.BinOp, ast.JoinedStr)):
                            line_no = getattr(node, "lineno", 1)
                            snippet = lines[line_no - 1].strip() if line_no <= len(lines) else ""
                            if any(kw in snippet.upper() for kw in ("SELECT ", "INSERT ", "UPDATE ", "DELETE ")):
                                findings.append(
                                    VulnerabilityFinding(
                                        id="TEMP",
                                        rule_id="securegate-python-sqli-concat",
                                        type="SQL Injection",
                                        severity=Severity.HIGH,
                                        file=rel_path,
                                        line=line_no,
                                        description="Unsafe SQL query construction using string concatenation or interpolation.",
                                        impact="Attackers can manipulate SQL syntax to bypass filters or exfiltrate database records.",
                                        remediation="Replace string-concatenated SQL with parameterized queries using '?' placeholders and a parameter tuple.",
                                        verification_method="Verify parameterized query usage and test SQLi payload rejection via Pytest.",
                                        scanner="SecureGate-SAST",
                                        code_snippet=snippet,
                                        cwe="CWE-89",
                                    )
                                )

            # Detect HTMLResponse(content=f"...") without html.escape
            if isinstance(node, ast.Call):
                func_name = ""
                if isinstance(node.func, ast.Name):
                    func_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    func_name = node.func.attr

                if func_name == "HTMLResponse":
                    line_no = getattr(node, "lineno", 1)
                    block = "\n".join(lines[max(0, line_no - 4): min(len(lines), line_no + 2)])
                    if "html.escape" not in block and "escape(" not in block:
                        findings.append(
                            VulnerabilityFinding(
                                id="TEMP",
                                rule_id="securegate-python-xss-htmlresponse",
                                type="Cross-Site Scripting (XSS)",
                                severity=Severity.HIGH,
                                file=rel_path,
                                line=line_no,
                                description="Unescaped user-controlled input rendered inside HTMLResponse.",
                                impact="Attackers can inject arbitrary JavaScript into the browser context.",
                                remediation="Escape user-controlled variables with html.escape() before interpolating into HTML.",
                                verification_method="Verify <script> payloads are HTML-entity escaped in HTTP response.",
                                scanner="SecureGate-SAST",
                                code_snippet=lines[line_no - 1].strip() if line_no <= len(lines) else "",
                                cwe="CWE-79",
                            )
                        )

        # 2. Function-level checks for Broken Access Control & IDOR
        for idx, line in enumerate(lines, start=1):
            if re.search(r'@router\.(get|post|put|delete)\(["\'](/users|/orders|/products)', line) and "admin" in rel_path.lower():
                func_lines = [l for l in lines[idx - 1 : min(len(lines), idx + 14)] if not l.strip().startswith("#")]
                func_body = "\n".join(func_lines).split(":\n", 1)[-1]
                if "current_user.role" not in func_body:
                    findings.append(
                        VulnerabilityFinding(
                            id="TEMP",
                            rule_id="securegate-python-broken-access-control",
                            type="Broken Access Control",
                            severity=Severity.HIGH,
                            file=rel_path,
                            line=idx,
                            description="Admin route handler lacks server-side role/permission verification.",
                            impact="Any authenticated regular customer can invoke privileged administrative operations.",
                            remediation="Enforce `if current_user.role != 'admin': raise HTTPException(status_code=403, ...)` on the server side.",
                            verification_method="Verify regular customer token receives HTTP 403 on admin endpoint.",
                            scanner="SecureGate-SAST",
                            code_snippet=line.strip(),
                            cwe="CWE-284",
                        )
                    )

            if re.search(r'def get_order_details\(', line):
                func_lines = [l for l in lines[idx - 1 : min(len(lines), idx + 15)] if not l.strip().startswith("#")]
                func_body = "\n".join(func_lines)
                if "current_user.id" not in func_body:
                    findings.append(
                        VulnerabilityFinding(
                            id="TEMP",
                            rule_id="securegate-python-idor-order",
                            type="Insecure Direct Object Reference (IDOR)",
                            severity=Severity.HIGH,
                            file=rel_path,
                            line=idx,
                            description="Order lookup by ID does not verify that the order belongs to current_user.",
                            impact="Authenticated users can read other users' private orders by incrementing order_id.",
                            remediation="Filter by `Order.user_id == current_user.id` or verify `order.user_id == current_user.id` before returning.",
                            verification_method="Verify User B receives 403/404 when requesting User A's order ID.",
                            scanner="SecureGate-SAST",
                            code_snippet=line.strip(),
                            cwe="CWE-639",
                        )
                    )

            # 3. Insecure Configuration checks
            if re.match(r'^\s*CORS_ALLOW_ORIGINS\s*=\s*\[\s*["\']\*["\']\s*\]', line):
                findings.append(
                    VulnerabilityFinding(
                        id="TEMP",
                        rule_id="securegate-python-insecure-cors",
                        type="Insecure Configuration",
                        severity=Severity.MEDIUM,
                        file=rel_path,
                        line=idx,
                        description="Wildcard CORS_ALLOW_ORIGINS = ['*'] permits arbitrary cross-origin requests.",
                        impact="Increases exposure to cross-origin data access in browser sessions.",
                        remediation="Restrict CORS_ALLOW_ORIGINS to explicit local/trusted origin URLs via environment configuration.",
                        verification_method="Verify CORS_ALLOW_ORIGINS does not contain '*' in config.",
                        scanner="SecureGate-SAST",
                        code_snippet=line.strip(),
                        cwe="CWE-942",
                    )
                )

            if re.match(r'^\s*DEBUG_MODE\s*=\s*True\b', line):
                findings.append(
                    VulnerabilityFinding(
                        id="TEMP",
                        rule_id="securegate-python-debug-true",
                        type="Insecure Configuration",
                        severity=Severity.LOW,
                        file=rel_path,
                        line=idx,
                        description="DEBUG_MODE is hardcoded to True in application configuration.",
                        impact="Verbose stack traces and internal state may be exposed on errors.",
                        remediation="Load DEBUG_MODE from environment variables with a default of False.",
                        verification_method="Verify DEBUG_MODE defaults to False when env var is unset.",
                        scanner="SecureGate-SAST",
                        code_snippet=line.strip(),
                        cwe="CWE-489",
                    )
                )

    return findings
