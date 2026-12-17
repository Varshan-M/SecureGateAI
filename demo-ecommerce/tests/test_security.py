import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ECOMM_BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(ECOMM_BACKEND) not in sys.path:
    sys.path.insert(0, str(ECOMM_BACKEND))

from main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def test_sqli_category_blocked(client: TestClient):
    """Verify SQL injection payload in category filter is treated as literal data, not SQL."""
    resp = client.get("/api/products", params={"category": "' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.json() == []


def test_sqli_search_blocked(client: TestClient):
    """Verify SQL injection payload in search query does not leak all records."""
    resp = client.get("/api/products/search", params={"q": "nonexistent' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.json() == []


def test_xss_banner_escaped(client: TestClient):
    """Verify untrusted HTML/script tags in banner are escaped."""
    payload = "<script>alert(1)</script>"
    resp = client.get("/api/products/banner", params={"term": payload})
    assert resp.status_code == 200
    assert "<script>" not in resp.text
    assert "&lt;script&gt;" in resp.text


def test_admin_access_control_enforced(client: TestClient):
    """Verify regular customer cannot access admin endpoints."""
    token = _login(client, "customer@example.com", "CustomerPass123!")
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.get("/api/admin/users", headers=headers)
    assert resp.status_code in (401, 403)


def test_idor_order_ownership_enforced(client: TestClient):
    """Verify user cannot view another user's order by ID."""
    # Create an order as customer@example.com
    cust_token = _login(client, "customer@example.com", "CustomerPass123!")
    cust_headers = {"Authorization": f"Bearer {cust_token}"}
    client.post("/api/cart/items", json={"product_id": 1, "quantity": 1}, headers=cust_headers)
    order_resp = client.post(
        "/api/orders/checkout",
        json={"shipping_address": "742 Evergreen Terrace", "payment_method": "simulated_card"},
        headers=cust_headers,
    )
    order_id = order_resp.json()["id"]

    # Attempt to read that order as bob@example.com
    bob_token = _login(client, "bob@example.com", "BobPass123!")
    bob_headers = {"Authorization": f"Bearer {bob_token}"}
    idor_resp = client.get(f"/api/orders/{order_id}", headers=bob_headers)
    assert idor_resp.status_code in (403, 404)
