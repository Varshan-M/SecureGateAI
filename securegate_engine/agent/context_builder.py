from dataclasses import dataclass
from pathlib import Path
from typing import List

from securegate_engine.config.settings import get_settings
from securegate_engine.models.vulnerability import VulnerabilityFinding


@dataclass
class VulnerabilityContext:
    finding: VulnerabilityFinding
    file_path: Path
    full_source: str
    imports_block: str
    surrounding_snippet: str
    total_lines: int


def build_context(project_path: Path, finding: VulnerabilityFinding) -> VulnerabilityContext:
    """Safely read the affected source file and extract imports and surrounding code context."""
    settings = get_settings()
    root = project_path.resolve()
    target = (root / finding.file).resolve()

    if not str(target).startswith(str(root)):
        raise ValueError(f"Path traversal blocked: {finding.file}")
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"Vulnerable file not found: {finding.file}")
    if target.stat().st_size > settings.max_file_size_bytes:
        raise ValueError(f"File exceeds max size limit ({settings.max_file_size_bytes} bytes): {finding.file}")

    source = target.read_text(encoding="utf-8", errors="replace")
    lines = source.splitlines()

    import_lines: List[str] = [
        line for line in lines[:50]
        if line.startswith("import ") or line.startswith("from ")
    ]

    start_idx = max(0, finding.line - 15)
    end_idx = min(len(lines), finding.line + 25)
    numbered = [f"{i + 1}: {lines[i]}" for i in range(start_idx, end_idx)]

    return VulnerabilityContext(
        finding=finding,
        file_path=target,
        full_source=source,
        imports_block="\n".join(import_lines),
        surrounding_snippet="\n".join(numbered),
        total_lines=len(lines),
    )
