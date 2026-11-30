from fastapi.testclient import TestClient

from tide.api import app

DAY_PATH = "/tide/2027/11/6/"
client = TestClient(app)


def test_day_route_returns_200():
    response = client.get(DAY_PATH)
    assert response.status_code == 200


def test_day_response_has_resources():
    response = client.get(DAY_PATH)
    assert "resources" in response.json()


def test_day_response_has_one_resource():
    response = client.get(DAY_PATH)
    assert len(response.json()["resources"]) == 1
