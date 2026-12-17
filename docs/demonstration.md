# End-to-End Demonstration Guide

1. **Reset Vulnerable Website (from `CS/`):**
   ```powershell
   .\reset_demo.ps1
   ```
2. **Start Target Website Backend & Frontend (`website/`):**
   ```powershell
   cd website\backend
   ..\..\DrSQL\.venv\Scripts\uvicorn.exe main:app --port 8001 --reload
   ```
   In a second terminal:
   ```powershell
   cd website\frontend
   npm run dev
   ```
3. **Start DrSQL Backend & Dashboard (`DrSQL/`):**
   ```powershell
   cd DrSQL
   .\.venv\Scripts\uvicorn.exe backend.app.main:app --port 8000
   ```
   In a second terminal:
   ```powershell
   cd DrSQL\frontend
   npm run dev
   ```
4. **Run Audit Only:**
   ```powershell
   cd DrSQL
   .\.venv\Scripts\drsql.exe audit ..\website
   ```
5. **Run Autonomous Scan, Repair & Verification:**
   ```powershell
   cd DrSQL
   .\.venv\Scripts\drsql.exe scan ..\website
   ```
6. **Inspect Dashboard & Reports:**
   Open `http://localhost:5173` to view severity charts, vulnerability statuses, AI repair diffs, verification results, and download PDF/JSON reports.
