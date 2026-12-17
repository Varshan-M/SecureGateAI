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


def test_health(client: TestClient):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_and_login(client: TestClient):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "newbuyer@example.com",
            "full_name": "New Buyer",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code in (201, 400)
    token = _login(client, "customer@example.com", "CustomerPass123!")
    assert len(token) > 20


def test_product_listing_and_search(client: TestClient):
    resp = client.get("/api/products")
    assert resp.status_code == 200
    products = resp.json()
    assert len(products) >= 5

    cat_resp = client.get("/api/products", params={"category": "Electronics"})
    assert cat_resp.status_code == 200
    assert len(cat_resp.json()) >= 1

    search_resp = client.get("/api/products/search", params={"q": "Headphones"})
    assert search_resp.status_code == 200
    assert any("Headphones" in p["name"] for p in search_resp.json())


def test_cart_checkout_and_order_history(client: TestClient):
    token = _login(client, "customer@example.com", "CustomerPass123!")
    headers = {"Authorization": f"Bearer {token}"}

    add_resp = client.post("/api/cart/items", json={"product_id": 1, "quantity": 2}, headers=headers)
    assert add_resp.status_code == 200

    cart_resp = client.get("/api/cart", headers=headers)
    assert cart_resp.status_code == 200
    assert len(cart_resp.json()) >= 1

    checkout_resp = client.post(
        "/api/orders/checkout",
        json={"shipping_address": "123 Cyber Lane, Austin, TX", "payment_method": "simulated_card"},
        headers=headers,
    )
    assert checkout_resp.status_code == 200
    order = checkout_resp.json()
    assert order["status"] == "confirmed"
    assert order["payment"]["status"] == "simulated_paid"

    hist_resp = client.get("/api/orders", headers=headers)
    assert hist_resp.status_code == 200
    assert any(o["id"] == order["id"] for o in hist_resp.json())


def test_user_profile(client: TestClient):
    token = _login(client, "customer@example.com", "CustomerPass123!")
    headers = {"Authorization": f"Bearer {token}"}

    prof = client.get("/api/auth/profile", headers=headers)
    assert prof.status_code == 200
    assert prof.json()["email"] == "customer@example.com"
