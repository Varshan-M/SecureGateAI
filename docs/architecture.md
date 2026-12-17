# DrSQL Architecture

```text
Developer Terminal / React Dashboard (Port 5173)
        │
        ├──▶ Typer + Rich CLI (`drsql`)
        └──▶ FastAPI Platform API (Port 8000, SQLite)
                    │
                    ▼
          drsql_engine.pipeline
          ├── 1. Project Analyzer & GitManager (GitPython, read-only)
          ├── 2. Detection Engine (Semgrep / Built-in AST SAST / pip-audit / Gitleaks / ZAP)
          ├── 3. AI Repair Agent (Gemini API → RepairPlan → PatchManager + Backups)
          ├── 4. Verification Engine (AST Syntax → Rescan → Pytest Security & Regression → Decision)
          └── 5. Report Generator (JSON + ReportLab PDF in ./reports/)
```

The target vulnerable storefront (`../website/`) runs independently on FastAPI (Port 8001) + React (Port 5174) with its own SQLite database.
