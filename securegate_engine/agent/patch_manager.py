import ast
import difflib
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Tuple

from securegate_engine.config.settings import get_settings


def _validate_target_path(project_path: Path, rel_file: str) -> Path:
    root = project_path.resolve()
    target = (root / rel_file).resolve()
    if not str(target).startswith(str(root)):
        raise ValueError(f"Path traversal blocked: {rel_file}")
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"Target file does not exist: {rel_file}")
    return target


def create_backup(project_path: Path, rel_file: str) -> Path:
    settings = get_settings()
    target = _validate_target_path(project_path, rel_file)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dest = settings.backups_dir / project_path.name / stamp / rel_file
    backup_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target, backup_dest)
    return backup_dest


def validate_python_syntax(source: str, filename: str) -> Optional[str]:
    if not filename.endswith(".py"):
        return None
    try:
        ast.parse(source, filename=filename)
        return None
    except SyntaxError as exc:
        return f"SyntaxError at line {exc.lineno}: {exc.msg}"


def apply_targeted_patch(
    project_path: Path,
    rel_file: str,
    old_snippet: str,
    new_snippet: str,
    extra_import: str = "",
) -> Tuple[bool, str, str, Optional[str]]:
    """
    Apply a targeted replacement patch to rel_file, validate syntax, and return:
    (success, diff_text, reason, backup_path_str)
    """
    target = _validate_target_path(project_path, rel_file)
    original = target.read_text(encoding="utf-8", errors="replace")

    if not old_snippet or old_snippet not in original:
        return False, "", "Original code snippet not found in target file for targeted patch.", None

    updated = original.replace(old_snippet, new_snippet, 1)

    if extra_import and extra_import.strip() not in updated:
        updated = extra_import.strip() + "\n" + updated

    if updated == original:
        return False, "", "Patch produced no file changes.", None

    syntax_err = validate_python_syntax(updated, rel_file)
    if syntax_err:
        return False, "", f"Patch rejected due to invalid Python syntax: {syntax_err}", None

    backup_path = create_backup(project_path, rel_file)
    target.write_text(updated, encoding="utf-8")

    diff_lines = difflib.unified_diff(
        original.splitlines(keepends=True),
        updated.splitlines(keepends=True),
        fromfile=f"a/{rel_file}",
        tofile=f"b/{rel_file}",
    )
    diff_text = "".join(diff_lines)
    return True, diff_text, "Patch applied and syntax-verified.", str(backup_path)
