from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from securegate_engine.analyzer.language_detector import detect_languages, list_source_files


@dataclass
class ProjectProfile:
    """Structural summary of a target software project."""

    name: str
    root_path: Path
    languages: Dict[str, int] = field(default_factory=dict)
    total_files: int = 0
    has_python_requirements: bool = False
    requirements_files: List[Path] = field(default_factory=list)
    has_package_json: bool = False
    has_tests: bool = False
    test_dirs: List[Path] = field(default_factory=list)
    is_git_repo: bool = False


def validate_project_directory(project_dir: str | Path) -> Path:
    """Validate that the target project directory exists and is a directory."""
    path = Path(project_dir).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Project directory does not exist: {path}")
    if not path.is_dir():
        raise NotADirectoryError(f"Target path is not a directory: {path}")
    return path


def analyze_project(project_dir: str | Path) -> ProjectProfile:
    """Analyze target project structure, languages, dependencies, and test layout."""
    root = validate_project_directory(project_dir)
    languages = detect_languages(root)
    all_files = list_source_files(root)

    req_files = [
        p for p in all_files
        if p.name in ("requirements.txt", "pyproject.toml")
    ]
    has_pkg_json = any(p.name == "package.json" for p in all_files)

    test_dirs: List[Path] = []
    for candidate in root.rglob("tests"):
        if candidate.is_dir() and "node_modules" not in candidate.parts and ".venv" not in candidate.parts:
            test_dirs.append(candidate)

    return ProjectProfile(
        name=root.name,
        root_path=root,
        languages=languages,
        total_files=len(all_files),
        has_python_requirements=bool(req_files),
        requirements_files=req_files,
        has_package_json=has_pkg_json,
        has_tests=bool(test_dirs),
        test_dirs=test_dirs,
        is_git_repo=(root / ".git").exists(),
    )
