from securegate_engine.agent.context_builder import VulnerabilityContext
from securegate_engine.agent.llm_client import LLMClient
from securegate_engine.models.vulnerability import RepairPlan


SYSTEM_PROMPT = """You are SecureGate AI, a Senior Application Security Engineer.
Analyze the provided vulnerability and source code context, then output ONLY a JSON object with keys:
- "root_cause": concise technical explanation of why the code is vulnerable
- "required_modifications": exact minimal changes needed while preserving existing functionality
- "expected_secure_behavior": how the repaired code will behave safely
- "potential_impact": any impact on callers, tests, or config
- "verification_strategy": how to verify the fix with scanners and tests
"""


def generate_repair_plan(llm: LLMClient, ctx: VulnerabilityContext) -> RepairPlan:
    f = ctx.finding
    user_prompt = f"""Vulnerability ID: {f.id}
Type: {f.type} ({f.cwe or 'N/A'})
Severity: {f.severity.value}
File: {f.file} (Line {f.line})
Description: {f.description}

Imports:
{ctx.imports_block}

Surrounding Code:
{ctx.surrounding_snippet}
"""
    data = llm.generate_json(SYSTEM_PROMPT, user_prompt)
    return RepairPlan(
        vulnerability_id=f.id,
        root_cause=str(data.get("root_cause", f.description)),
        affected_file=f.file,
        required_modifications=str(data.get("required_modifications", f.remediation)),
        expected_secure_behavior=str(data.get("expected_secure_behavior", "")),
        potential_impact=str(data.get("potential_impact", "Minimal; preserves existing API contract.")),
        verification_strategy=str(data.get("verification_strategy", f.verification_method)),
    )
