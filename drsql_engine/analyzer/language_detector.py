from pathlib import Path
from typing import Dict, List


EXTENSION_LANGUAGE_MAP: Dict[str, str] = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".json": "JSON",
}

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
    "backups",
    "reports",
    "logs",
}


def detect_languages(project_path: Path) -> Dict[str, int]:
    """Count source files by programming language inside project_path."""
    counts: Dict[str, int] = {}
    if not project_path.exists():
        return counts

    for path in project_path.rglob("*"):
        if path.is_dir():
            continue
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        lang = EXTENSION_LANGUAGE_MAP.get(path.suffix.lower())
        if lang:
            counts[lang] = counts.get(lang, 0) + 1
    return counts


def list_source_files(project_path: Path, extensions: List[str] | None = None) -> List[Path]:
    """List non-ignored source files within project_path."""
    files: List[Path] = []
    for path in project_path.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if extensions is None or path.suffix.lower() in extensions:
            files.append(path)
    return sorted(files)
