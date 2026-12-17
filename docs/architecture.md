# SecureGate AI Architecture

```text
Developer Terminal / React Dashboard (Port 5173)
        │
        ├──▶ Typer + Rich CLI (`securegate`)
        └──▶ FastAPI Platform API (Port 8000, SQLite)
                    │
                    ▼
          securegate_engine.pipeline
          ├── 1. Project Analyzer & GitManager (GitPython, read-only)
          ├── 2. Detection Engine (Semgrep / Built-in AST SAST / pip-audit / Gitleaks / ZAP)
          ├── 3. AI Repair Agent (Gemini API → RepairPlan → PatchManager + Backups)
          ├── 4. Verification Engine (AST Syntax → Rescan → Pytest Security & Regression → Decision)
          └── 5. Report Generator (JSON + ReportLab PDF in ./reports/)
```

The `demo-ecommerce/` application runs independently on FastAPI (Port 8001) + React (Port 5174) with its own SQLite database.
