import ast
from pathlib import Path
from typing import List, Tuple

from securegate_engine.analyzer.language_detector import list_source_files
from securegate_engine.models.vulnerability import ScannerExecutionStatus, VulnerabilityFinding
from securegate_engine.scanners.detection_engine import run_all_scanners


def validate_project_syntax(project_path: Path) -> Tuple[bool, List[str]]:
    """Validate Python syntax for all .py files in project_path."""
    errors: List[str] = []
    for py_file in list_source_files(project_path, extensions=[".py"]):
        try:
            src = py_file.read_text(encoding="utf-8", errors="replace")
            ast.parse(src, filename=str(py_file))
        except SyntaxError as exc:
            rel = py_file.relative_to(project_path).as_posix()
            errors.append(f"{rel}:{exc.lineno}: {exc.msg}")
    return len(errors) == 0, errors


def rescan_project(project_path: Path) -> Tuple[List[VulnerabilityFinding], List[ScannerExecutionStatus]]:
    """Re-run security detection engine after repairs."""
    return run_all_scanners(project_path)
