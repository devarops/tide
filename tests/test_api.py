from fastapi.testclient import TestClient

from tide.api import app

client = TestClient(app)


def test_day_route_returns_200():
    response = client.get("/tide/2027/11/6/")
    assert response.status_code == 200


def test_day_response_has_resources():
    response = client.get("/tide/2027/11/6/")
    assert "resources" in response.json()
