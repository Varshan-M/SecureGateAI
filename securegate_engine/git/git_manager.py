from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from git import InvalidGitRepositoryError, Repo


@dataclass
class GitStatusSummary:
    is_repo: bool
    branch: Optional[str] = None
    is_dirty: bool = False
    modified_files: List[str] = None
    untracked_files: List[str] = None

    def __post_init__(self):
        if self.modified_files is None:
            self.modified_files = []
        if self.untracked_files is None:
            self.untracked_files = []


class GitManager:
    """Read-only and safe branch inspection via GitPython. Never auto-commits or pushes."""

    def __init__(self, project_path: Path):
        self.project_path = Path(project_path).resolve()
        self.repo: Optional[Repo] = None
        try:
            self.repo = Repo(self.project_path, search_parent_directories=True)
        except (InvalidGitRepositoryError, Exception):
            self.repo = None

    def get_status(self) -> GitStatusSummary:
        if not self.repo:
            return GitStatusSummary(is_repo=False)
        try:
            branch = self.repo.active_branch.name
        except Exception:
            branch = "DETACHED_HEAD"
        modified = [item.a_path for item in self.repo.index.diff(None)]
        untracked = list(self.repo.untracked_files)
        return GitStatusSummary(
            is_repo=True,
            branch=branch,
            is_dirty=self.repo.is_dirty(untracked_files=True),
            modified_files=modified,
            untracked_files=untracked,
        )

    def get_diff(self, file_path: Optional[str] = None) -> str:
        if not self.repo:
            return ""
        try:
            if file_path:
                return self.repo.git.diff("--", file_path)
            return self.repo.git.diff()
        except Exception:
            return ""
