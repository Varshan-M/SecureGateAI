from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized configuration for SecureGate AI."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    securegate_env: str = "development"
    securegate_log_level: str = "INFO"

    # Gemini API Configuration
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-3.5-flash-lite"

    # Scanner timeouts & settings
    semgrep_timeout_seconds: int = 120
    pip_audit_timeout_seconds: int = 120
    gitleaks_timeout_seconds: int = 60
    zap_base_url: str = "http://localhost:8001"
    zap_api_key: str = ""
    zap_enabled: bool = False

    # Dashboard Backend
    securegate_api_host: str = "127.0.0.1"
    securegate_api_port: int = 8000
    securegate_db_url: str = "sqlite:///./securegate.db"

    # Repair Safety
    max_repair_attempts: int = 2
    max_file_size_bytes: int = 524288

    # Workspace paths
    base_dir: Path = Path(__file__).resolve().parent.parent.parent
    reports_dir: Path = base_dir / "reports"
    backups_dir: Path = base_dir / "backups"
    logs_dir: Path = base_dir / "logs"
    rules_dir: Path = base_dir / "security-rules"


def get_settings() -> Settings:
    return Settings()
