from pathlib import Path
from securegate_engine.analyzer.project_analyzer import analyze_project
from securegate_engine.scanners.builtin_sast import run_builtin_sast


def test_project_analyzer_detects_demo_ecommerce():
    demo_path = Path(__file__).resolve().parents[2] / "demo-ecommerce"
    profile = analyze_project(demo_path)
    assert profile.name == "demo-ecommerce"
    assert "Python" in profile.languages
    assert profile.has_tests is True


def test_builtin_sast_detects_controlled_vulnerabilities():
    demo_path = Path(__file__).resolve().parents[2] / "demo-ecommerce"
    findings = run_builtin_sast(demo_path)
    types = {f.type for f in findings}
    assert "SQL Injection" in types
