# DrSQL
### Autonomous SQL Injection Analysis, AI Code Repair & Security Verification System

**DrSQL** is a local-first DevSecOps security agent that automates the complete **Detect → Understand → Repair → Verify → Report** workflow on source code repositories before a developer commits and pushes code to Git.

It includes:
- **DrSQL Engine & CLI (`drsql`)** — Python + Typer + Rich
- **DrSQL Platform Backend & Dashboard** — FastAPI + SQLite + React + TypeScript + Tailwind + Recharts

Target applications (such as `../website/`) live outside `DrSQL/` and are analyzed as independent projects.

---

## 1. Prerequisites

- **Python 3.11+** (tested on Python 3.13)
- **Node.js 18+** and **npm**
- **Git**
- **Gemini API Key** (configured in `DrSQL/.env`)

---

## 2. One-Time Installation & Setup (Windows PowerShell)

Open PowerShell inside `DrSQL/`:

### Step A: Python Virtual Environment
```powershell
cd DrSQL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e . --no-deps
```

### Step B: Configure `.env`
Copy `.env.example` to `.env` and set your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

### Step C: Install Dashboard Frontend Dependencies
```powershell
cd frontend
npm install
```

---

## 3. Running DrSQL Services

### Terminal 1 — DrSQL Platform Backend (Port `8000`)
```powershell
cd DrSQL
.\.venv\Scripts\uvicorn.exe backend.app.main:app --port 8000
```
- **API Health:** `http://127.0.0.1:8000/health`
- **Swagger Docs:** `http://127.0.0.1:8000/docs`

### Terminal 2 — DrSQL Cybersecurity Dashboard (Port `5173`)
```powershell
cd DrSQL\frontend
npm run dev
```
- **Open in Browser:** `http://localhost:5173`
- Default target path in the launcher bar is `../website`.

---

## 4. DrSQL CLI Commands

Run from inside `DrSQL/`:

| Command | What It Does |
|---|---|
| `.\.venv\Scripts\drsql.exe --help` | Show all supported commands |
| `.\.venv\Scripts\drsql.exe audit ..\website` | Detect vulnerabilities **without** modifying source files |
| `.\.venv\Scripts\drsql.exe scan ..\website` | Detect → AI Repair → Verify → Generate JSON & PDF Reports |
| `.\.venv\Scripts\drsql.exe scan ..\website --filter "SQL Injection"` | Scan & repair only vulnerabilities matching the filter |
| `.\.venv\Scripts\drsql.exe verify ..\website` | Re-run AST syntax check, security rescan, and Pytest verification |
| `.\.venv\Scripts\drsql.exe report ..\website` | Display the latest security report in the terminal |

---

## 5. How DrSQL Works

1. **Project Analysis (`drsql_engine/analyzer/`)**: Validates the target directory, detects languages, locates `tests/`, and inspects Git status (read-only).
2. **Detection Engine (`drsql_engine/scanners/`)**:
   - **Built-in Python AST SAST (`DrSQL-SAST`)**: Parses Python ASTs to detect SQL Injection (`CWE-89`) and other common flaws.
   - **Semgrep**: Runs custom rules in `security-rules/custom/` when installed (falls back cleanly to `DrSQL-SAST` on Windows).
   - **Secrets & Dependency Scanners**: Checks for hardcoded credentials (`CWE-798`) and vulnerable dependencies (`pip-audit`).
   - **Optional OWASP ZAP (`ZAP_ENABLED=true`)**: Connects to a local ZAP daemon for passive DAST alerts.
3. **AI Repair Agent (`drsql_engine/agent/`)**:
   - Extracts safe file context, builds a structured `RepairPlan` via Gemini, creates a timestamped backup in `DrSQL/backups/`, and applies a minimal search-and-replace patch (converting concatenated SQL into parameterized `?` queries).
   - Validates Python syntax via `ast.parse()` before writing.
4. **Evidence-Based Verification (`drsql_engine/verification/`)**:
   - Validates syntax across all `.py` files, re-runs scanners, executes Pytest security & regression suites in the target project, and issues `VERIFIED — READY FOR DEVELOPER REVIEW`, `PARTIALLY VERIFIED — REVIEW REQUIRED`, or `VERIFICATION FAILED — NOT READY FOR PUSH`.
5. **Reporting (`drsql_engine/reports/`)**:
   - Saves detailed JSON (`DRSQL-RPT-*.json`) and ReportLab PDF (`DRSQL-RPT-*.pdf`) reports inside `DrSQL/reports/`.

---

## 6. Running DrSQL Automated Tests
```powershell
cd DrSQL
.\.venv\Scripts\pytest.exe tests -v
```

---

## 7. Directory Structure

```text
DrSQL/
├── drsql_engine/     # Core CLI, scanners, AI repair agent, verification & PDF reports
├── backend/          # FastAPI + SQLite Platform API (Port 8000)
├── frontend/         # React + TypeScript + Recharts Dashboard (Port 5173)
├── security-rules/   # Custom YAML security rules
├── tests/            # Unit, integration, and decision-engine tests
├── reports/          # Generated JSON & PDF security reports
├── backups/          # Timestamped pre-patch source file backups
└── docs/             # Architecture, installation, workflow, and demo docs
```
