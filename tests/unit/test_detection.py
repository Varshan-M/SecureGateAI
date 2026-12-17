from pathlib import Path
from drsql_engine.analyzer.project_analyzer import analyze_project
from drsql_engine.scanners.builtin_sast import run_builtin_sast


def test_project_analyzer_detects_website(tmp_path: Path):
    website_path = Path(__file__).resolve().parents[3] / "website"
    if website_path.exists():
        profile = analyze_project(website_path)
        assert profile.name == "website"
        assert "Python" in profile.languages
        assert profile.has_tests is True
    else:
        (tmp_path / "app.py").write_text("print('ok')\n", encoding="utf-8")
        profile = analyze_project(tmp_path)
        assert "Python" in profile.languages


def test_builtin_sast_detects_sqli(tmp_path: Path):
    vuln_file = tmp_path / "routes.py"
    vuln_file.write_text(
        'def search(q: str):\n    query = "SELECT * FROM products WHERE name LIKE \'%" + q + "%\'"\n    return query\n',
        encoding="utf-8",
    )
    findings = run_builtin_sast(tmp_path)
    types = {f.type for f in findings}
    assert "SQL Injection" in types
