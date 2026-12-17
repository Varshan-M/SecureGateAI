# SecureGate AI Workflow

1. Developer manually runs `securegate scan ./demo-ecommerce` from the terminal (or clicks **Scan & Repair** in the dashboard).
2. `project_analyzer.py` validates the directory and detects languages/tests.
3. `detection_engine.py` runs SAST, dependency audit, secret scanning, and optional DAST, normalizing findings into `SG-XXX` records.
4. `repair_agent.py` builds source context, generates a structured `RepairPlan`, creates a timestamped backup in `backups/`, and applies targeted, syntax-validated patches.
5. `verification_engine.py` validates syntax, re-scans the modified files, and runs Pytest security + regression suites.
6. `decision_engine.py` issues `VERIFIED — READY FOR DEVELOPER REVIEW`, `PARTIALLY VERIFIED — REVIEW REQUIRED`, or `VERIFICATION FAILED — NOT READY FOR PUSH`.
7. Developer reviews diffs and reports, then **manually** commits and pushes to GitHub.
