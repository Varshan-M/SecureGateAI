import subprocess
import sys
from pathlib import Path
from typing import Tuple


def run_pytest_suite(test_target: Path) -> Tuple[bool, str]:
    """Execute pytest on a specific test file or directory and return (passed, summary)."""
    if not test_target.exists():
        return False, f"Test target not found: {test_target}"

    try:
        project_root = test_target.parent.parent if test_target.is_file() else test_target.parent
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", str(test_target), "-q", "--tb=short", f"--rootdir={project_root}"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = (proc.stdout + "\n" + proc.stderr).strip()
        last_line = output.splitlines()[-1] if output else f"Exit code {proc.returncode}"
        return proc.returncode == 0, last_line
    except Exception as exc:
        return False, f"Pytest execution failed: {exc}"
