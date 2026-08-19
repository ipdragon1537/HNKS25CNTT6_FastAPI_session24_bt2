import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_scenario_1_forbidden_role():
    response = client.post(
        "/api/v1/orders/assign",
        headers={"X-Role-Identity": "DRIVER"},
        json={"order_id": "ORD123", "driver_id": "DRV007"}
    )
    assert response.status_code == 403
    assert response.json()["detail"]["status"] == "Rejected"
    assert response.json()["detail"]["reason"] == "Unauthorized action for this role"

def test_scenario_2_allowed_role():
    response = client.post(
        "/api/v1/orders/assign",
        headers={"X-Role-Identity": "DISPATCHER"},
        json={"order_id": "ORD123", "driver_id": "DRV007"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "Success"

def test_scenario_3_cors_rejection():
    response = client.options(
        "/api/v1/orders/track?order_id=ORD123",
        headers={
            "Origin": "https://evil-competitor.com",
            "Access-Control-Request-Method": "GET"
        }
    )
    assert "access-control-allow-origin" not in response.headers

def test_scenario_3_cors_allowed():
    response = client.options(
        "/api/v1/orders/track?order_id=ORD123",
        headers={
            "Origin": "https://hub.flashmove.io",
            "Access-Control-Request-Method": "GET"
        }
    )
    assert response.headers.get("access-control-allow-origin") == "https://hub.flashmove.io"