# End-to-End Demonstration Guide

1. **Start Demo E-Commerce Backend & Frontend**:
   ```powershell
   cd demo-ecommerce\backend
   ..\..\.venv\Scripts\uvicorn.exe main:app --port 8001
   ```
   In a second terminal:
   ```powershell
   cd demo-ecommerce\frontend
   npm run dev
   ```
2. **Start SecureGate AI Backend & Dashboard**:
   ```powershell
   .\.venv\Scripts\uvicorn.exe backend.app.main:app --port 8000
   ```
   In a second terminal:
   ```powershell
   cd frontend
   npm run dev
   ```
3. **Run Audit Only**:
   ```powershell
   .\.venv\Scripts\securegate.exe audit ./demo-ecommerce
   ```
4. **Run Autonomous Scan, Repair & Verification**:
   ```powershell
   .\.venv\Scripts\securegate.exe scan ./demo-ecommerce
   ```
5. **Inspect Dashboard & Reports**:
   Open `http://localhost:5173` to view severity charts, vulnerability statuses, AI repair diffs, verification results, and download PDF/JSON reports.
