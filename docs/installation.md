# Installation & Setup (Windows)

## 1. Python Environment (`DrSQL/`)

```powershell
cd DrSQL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e . --no-deps
```

## 2. Environment Configuration

Copy `.env.example` to `.env` inside `DrSQL/` and configure your Gemini API key:

```env
GEMINI_API_KEY=<your-key>
GEMINI_MODEL=gemini-3.5-flash-lite
```

## 3. Optional External Scanners

- **Semgrep**: `pip install semgrep` (on Linux/WSL; on Windows DrSQL automatically falls back to its built-in Python AST SAST engine and reports Semgrep CLI availability honestly).
- **pip-audit**: Included in `requirements.txt`.
- **Gitleaks**: Install binary from https://github.com/gitleaks/gitleaks/releases and add to `PATH`.
- **OWASP ZAP**: Start local ZAP daemon on `http://localhost:8001` and set `ZAP_ENABLED=true`.

## 4. Frontend Dashboards

```powershell
cd DrSQL\frontend
npm install
npm run dev

cd ..\..\website\frontend
npm install
npm run dev
```
