from fastapi.testclient import TestClient
from backend.app.main import app


def test_backend_health_and_summary():
    with TestClient(app) as client:
        h = client.get("/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"

        s = client.get("/api/dashboard/summary")
        assert s.status_code == 200
        assert "total_projects_scanned" in s.json()
