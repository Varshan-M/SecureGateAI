from pathlib import Path
from typing import Callable, List, Optional, Tuple

from drsql_engine.agent.context_builder import VulnerabilityContext, build_context
from drsql_engine.agent.llm_client import LLMClient
from drsql_engine.agent.patch_manager import apply_targeted_patch
from drsql_engine.agent.repair_planner import generate_repair_plan
from drsql_engine.config.settings import get_settings
from drsql_engine.models.vulnerability import (
    ActivityEvent,
    RepairPlan,
    RepairResult,
    VulnerabilityFinding,
    VulnerabilityStatus,
)


PATCH_SYSTEM_PROMPT = """You are DrSQL, an expert DevSecOps code repair agent specializing in SQL Injection and application security.
Given a security vulnerability, its repair plan, and the full source file, generate a minimal, targeted search-and-replace patch that fixes the vulnerability while preserving all existing application functionality.

Rules:
1. Respond ONLY with a valid JSON object containing:
   - "extra_import": optional single import line if needed (e.g. "import html" or "import os"), or ""
   - "old_code": exact verbatim substring from the provided source file to replace (must match character-for-character)
   - "new_code": the secure replacement code
2. Do NOT rewrite the entire file; keep "old_code" focused on the vulnerable function or config block.
3. Preserve all FastAPI route paths, response models, and normal application behavior.
4. For SQL Injection in sqlite3: use '?' placeholders and pass parameters as a tuple to conn.execute(query, (...)).
5. For Reflected XSS in HTMLResponse: import html and wrap user input with html.escape(...).
6. For Broken Access Control in admin routes: check `if current_user.role != "admin": raise HTTPException(status_code=403, detail="Admin privileges required")`.
7. For IDOR in order lookup: check `if order.user_id != current_user.id: raise HTTPException(status_code=403, detail="Not authorized to access this order")`.
8. For Hardcoded Secrets: import os and secrets, and replace literal secret strings with `os.getenv("VAR_NAME") or secrets.token_urlsafe(32)`. Never raise RuntimeError at module import time so local dev and tests continue to boot cleanly.
9. For Insecure Configuration: load DEBUG_MODE from `os.getenv("DEBUG_MODE", "false").lower() == "true"` and CORS_ALLOW_ORIGINS from env with a safe local default like `["http://localhost:5174"]`.
"""


def _generate_patch_from_llm(
    llm: LLMClient, ctx: VulnerabilityContext, plan: RepairPlan, feedback: str = ""
) -> Tuple[str, str, str]:
    retry_note = f"\nPrevious attempt failed: {feedback}\nEnsure old_code is an EXACT verbatim substring from the file above.\n" if feedback else ""
    user_prompt = f"""Vulnerability ID: {ctx.finding.id}
Type: {ctx.finding.type}
File: {ctx.finding.file} (Line {ctx.finding.line})
Root Cause: {plan.root_cause}
Required Modifications: {plan.required_modifications}
{retry_note}
Full Source File ({ctx.finding.file}):
```python
{ctx.full_source}
```
"""
    data = llm.generate_json(PATCH_SYSTEM_PROMPT, user_prompt)
    return (
        str(data.get("old_code", "")),
        str(data.get("new_code", "")),
        str(data.get("extra_import", "")),
    )


def repair_vulnerabilities(
    project_path: Path,
    findings: List[VulnerabilityFinding],
    on_event: Optional[Callable[[ActivityEvent], None]] = None,
) -> Tuple[List[RepairResult], List[ActivityEvent]]:
    """Run the autonomous AI repair loop across eligible findings."""
    settings = get_settings()
    llm = LLMClient()
    results: List[RepairResult] = []
    events: List[ActivityEvent] = []

    def emit(stage: str, message: str, vuln_id: Optional[str] = None, file: Optional[str] = None, details: dict | None = None):
        ev = ActivityEvent(stage=stage, message=message, vulnerability_id=vuln_id, file=file, details=details or {})
        events.append(ev)
        if on_event:
            on_event(ev)

    for finding in findings:
        if finding.type == "Vulnerable Dependency":
            emit("Skipped", f"Skipping automatic upgrade for dependency {finding.file} (manual review recommended).", finding.id, finding.file)
            finding.status = VulnerabilityStatus.UNRESOLVED
            results.append(
                RepairResult(
                    vulnerability_id=finding.id,
                    affected_file=finding.file,
                    success=False,
                    reason="Dependency upgrades require manual compatibility testing; not auto-patched.",
                )
            )
            continue

        emit("Analyzing", f"Reading source context for {finding.id} ({finding.type}) in {finding.file}", finding.id, finding.file)
        try:
            ctx = build_context(project_path, finding)
        except Exception as exc:
            emit("Failed", f"Failed to read context for {finding.id}: {exc}", finding.id, finding.file)
            finding.status = VulnerabilityStatus.FAILED
            results.append(RepairResult(vulnerability_id=finding.id, affected_file=finding.file, success=False, reason=str(exc)))
            continue

        finding.status = VulnerabilityStatus.ANALYZED

        try:
            plan = generate_repair_plan(llm, ctx)
            emit("Plan Generated", f"Root cause identified for {finding.id}: {plan.root_cause[:120]}", finding.id, finding.file)
        except Exception as exc:
            emit("Failed", f"AI repair planning failed for {finding.id}: {exc}", finding.id, finding.file)
            finding.status = VulnerabilityStatus.FAILED
            results.append(RepairResult(vulnerability_id=finding.id, affected_file=finding.file, success=False, reason=f"Planning failed: {exc}"))
            continue

        repaired = False
        last_reason = ""
        diff_text = ""
        backup_path = None
        attempts_used = 0

        for attempt in range(1, settings.max_repair_attempts + 1):
            attempts_used = attempt
            # Re-read context on each attempt in case previous finding modified the same file
            ctx = build_context(project_path, finding)
            try:
                old_code, new_code, extra_import = _generate_patch_from_llm(llm, ctx, plan, feedback=last_reason)
                ok, diff_text, reason, backup_path = apply_targeted_patch(
                    project_path=project_path,
                    rel_file=finding.file,
                    old_snippet=old_code,
                    new_snippet=new_code,
                    extra_import=extra_import,
                )
                if ok:
                    repaired = True
                    last_reason = reason
                    break
                last_reason = reason
            except Exception as exc:
                last_reason = str(exc)

        if repaired:
            finding.status = VulnerabilityStatus.REPAIRED
            emit("Patch Applied", f"Modified {finding.file} for {finding.id}", finding.id, finding.file, {"diff": diff_text})
        else:
            finding.status = VulnerabilityStatus.UNRESOLVED
            emit("Repair Failed", f"Could not safely patch {finding.id}: {last_reason}", finding.id, finding.file)

        results.append(
            RepairResult(
                vulnerability_id=finding.id,
                affected_file=finding.file,
                success=repaired,
                plan=plan,
                backup_path=backup_path,
                diff=diff_text,
                reason=last_reason,
                attempts=attempts_used,
            )
        )

    return results, events
