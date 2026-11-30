from fastapi.testclient import TestClient

from tide.api import app

client = TestClient(app)


def test_day_returns_1440_points():
    response = client.get("/tide/2027/11/6/")

    assert response.status_code == 200

    package = response.json()
    assert len(package["resources"]) == 1

    resource = package["resources"][0]
    fields = [field["name"] for field in resource["schema"]["fields"]]
    assert fields == ["datetime", "sea_level"]

    sea_level = next(field for field in resource["schema"]["fields"] if field["name"] == "sea_level")
    assert sea_level["unit"] == "m"

    rows = resource["data"]
    assert len(rows) == 1440
    assert rows[0]["datetime"] == "2027-11-06T00:00:00-07:00"
    assert rows[-1]["datetime"] == "2027-11-06T23:59:00-07:00"
