# SecureGate AI
### Autonomous Vulnerability Detection, Intelligent Code Repair & Security Verification System

SecureGate AI is a local-first DevSecOps security agent that automates the full **Detect → Understand → Repair → Verify → Report** workflow before a developer manually commits and pushes code to GitHub.

It includes:
- **SecureGate AI Engine & CLI** (`securegate`) — Python + Typer + Rich
- **SecureGate AI Platform Backend & Dashboard** — FastAPI + SQLite + React + TypeScript + Tailwind + Recharts
- **NovaMart Demo E-Commerce Lab (`demo-ecommerce/`)** — Separate local FastAPI + React storefront with controlled SQL Injection for live demonstration

---

## 1. Prerequisites

- **Python 3.11+** (tested on Python 3.13)
- **Node.js 18+** and **npm**
- **Git**
- **Gemini API Key** (configured in `.env`)

---

## 2. One-Time Installation & Setup (Windows PowerShell)

Open PowerShell in `d:\SecureGateAI`:

### Step A: Set up Python Virtual Environment
```powershell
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

### Step C: Install Frontend Dependencies
```powershell
# SecureGate AI Dashboard
cd d:\SecureGateAI\frontend
npm install

# Demo E-Commerce Frontend
cd d:\SecureGateAI\demo-ecommerce\frontend
npm install
```

---

## 3. Running the Full System (Terminal-by-Terminal Guide)

Open **4 separate PowerShell terminals** in `d:\SecureGateAI` to run all services simultaneously:

### Terminal 1 — Demo E-Commerce Backend (Port `8001`)
```powershell
cd d:\SecureGateAI\demo-ecommerce\backend
..\..\.venv\Scripts\uvicorn.exe main:app --port 8001 --reload
```
- **API & Swagger Docs**: `http://127.0.0.1:8001/docs`
- `--reload` ensures the server automatically picks up code changes when SecureGate AI repairs `product_routes.py` or when you run `.\reset_demo.ps1`.

### Terminal 2 — Demo E-Commerce Frontend / NovaMart Storefront (Port `5174`)
```powershell
cd d:\SecureGateAI\demo-ecommerce\frontend
npm run dev
```
- **Open in Browser**: `http://localhost:5174`
- **Seeded Accounts**:
  - Customer: `customer@example.com` / `CustomerPass123!`
  - Customer 2: `bob@example.com` / `BobPass123!`
  - Admin: `admin@example.com` / `AdminPass123!`

### Terminal 3 — SecureGate AI Dashboard Backend (Port `8000`)
```powershell
cd d:\SecureGateAI
.\.venv\Scripts\uvicorn.exe backend.app.main:app --port 8000
```
- **API Health**: `http://127.0.0.1:8000/health`

### Terminal 4 — SecureGate AI Cybersecurity Dashboard (Port `5173`)
```powershell
cd d:\SecureGateAI\frontend
npm run dev
```
- **Open in Browser**: `http://localhost:5173`

---

## 4. SecureGate AI CLI Commands (Terminal 5)

Open a 5th PowerShell terminal in `d:\SecureGateAI` to run SecureGate AI manually:

| Command | What It Does |
|---|---|
| `.\.venv\Scripts\securegate.exe --help` | Show all supported commands |
| `.\.venv\Scripts\securegate.exe audit ./demo-ecommerce` | Detect vulnerabilities **without** modifying source files |
| `.\.venv\Scripts\securegate.exe scan ./demo-ecommerce` | Detect → AI Repair → Verify → Generate JSON & PDF Reports |
| `.\.venv\Scripts\securegate.exe scan ./demo-ecommerce --filter "SQL Injection"` | Scan & repair only vulnerabilities matching the filter |
| `.\.venv\Scripts\securegate.exe verify ./demo-ecommerce` | Re-run syntax, security scan, and Pytest verification |
| `.\.venv\Scripts\securegate.exe report ./demo-ecommerce` | Display the latest security report in the terminal |

---

## 5. Step-by-Step Live Presentation / Demo Flow

### Step 0: Reset Demo to Vulnerable State (Before Presenting)
```powershell
cd d:\SecureGateAI
.\reset_demo.ps1
```

### Step 1: Normal User Flow (`http://localhost:5174`)
1. Browse products, filter by category (`Electronics`), and search `Headphones`.
2. Log in as `customer@example.com` / `CustomerPass123!`.
3. Add a product to cart → Checkout (simulated payment) → View Order History.

### Step 2: Hacker Flow (`http://localhost:5174`)
1. In the **Search products...** box at the top, paste this SQL Injection `UNION SELECT` payload and press **Enter**:
   ```sql
   ' UNION SELECT id, email, role, full_name, 0.0, 1, 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=600' FROM users --
   ```
2. **Result**: All user emails, full names, and roles (`admin` / `customer`) from the `users` table are exposed directly on the storefront cards.

### Step 3: Autonomous Detection, Repair & Verification
In Terminal 5:
```powershell
cd d:\SecureGateAI
.\.venv\Scripts\securegate.exe scan ./demo-ecommerce
```
1. Detects the SQL Injection vulnerabilities in `demo-ecommerce/backend/routes/product_routes.py`.
2. Gemini analyzes the code, creates a backup in `backups/`, and patches the queries to parameterized `?` queries.
3. Runs AST syntax checks, security re-scans, and Pytest security + regression tests.
4. Outputs **`VERIFIED — READY FOR DEVELOPER REVIEW`** and saves JSON + PDF reports in `reports/`.

### Step 4: Inspect Dashboard (`http://localhost:5173`)
Click **Refresh** (`↻`) to view:
- **Overview**: KPI cards & Severity Distribution chart
- **Vulnerabilities**: Filterable table of findings and statuses
- **AI Repair Activity**: Chronological log & syntax-highlighted before/after code diffs
- **Verification**: Syntax, security test, and regression test evidence
- **Reports**: Download PDF or JSON assessment reports

### Step 5: Prove the Fix (`http://localhost:5174`)
1. Paste the same `UNION SELECT` payload (or `' OR '1'='1`) into the **Search products...** box → **0 results** (attack blocked).
2. Search `Headphones` → **Apex Wireless Noise-Canceling Headphones** appears normally.
3. Developer reviews changes (`git diff`) and manually pushes to GitHub (SecureGate AI never auto-pushes).

---

## 6. Running Automated Tests

```powershell
# Run SecureGate AI unit, integration, and decision-engine tests
.\.venv\Scripts\pytest.exe d:\SecureGateAI\tests -v

# Run Demo E-Commerce functional tests
.\.venv\Scripts\pytest.exe d:\SecureGateAI\demo-ecommerce\tests\test_ecommerce.py -v
```

---

## 7. Project Structure

```text
SecureGateAI/
├── frontend/               # SecureGate AI React + TypeScript + Recharts Dashboard (Port 5173)
├── backend/                # SecureGate AI FastAPI + SQLite Platform API (Port 8000)
├── securegate_engine/      # Core CLI, SAST/Secret/Dependency Scanners, Gemini Repair Agent, Verification & PDF Reports
├── demo-ecommerce/         # Local NovaMart E-Commerce Lab (Backend Port 8001, Frontend Port 5174)
├── security-rules/         # Custom YAML security rules
├── tests/                  # Unit, integration, and verification tests
├── reports/                # Generated JSON & PDF security reports
├── backups/                # Automatic pre-patch file backups
├── docs/                   # Architecture, installation, workflow, and demo docs
└── reset_demo.ps1          # One-command reset for the SQL Injection live demo
```
