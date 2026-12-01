import pytest
from fastapi.testclient import TestClient

from tide.api import app

DAY_PATH = "/tide/2027/11/6/"
client = TestClient(app)


def day_response():
    return client.get(DAY_PATH)


def day_package():
    return day_response().json()


def day_resource():
    return day_package()["resources"][0]


def day_schema():
    return day_resource()["schema"]


def day_fields():
    return day_schema()["fields"]


def test_day_route_returns_200():
    assert day_response().status_code == 200


def test_day_response_has_resources():
    assert "resources" in day_package()


def test_day_response_has_one_resource():
    assert len(day_package()["resources"]) == 1


def test_day_resource_has_schema():
    assert "schema" in day_resource()


def test_day_resource_has_data():
    assert "data" in day_resource()


def test_day_data_has_1440_rows():
    assert len(day_resource()["data"]) == 1440


def test_day_first_row_is_midnight():
    assert day_resource()["data"][0]["datetime"] == "2027-11-06T00:00:00-07:00"


def test_day_last_row_is_2359():
    assert day_resource()["data"][-1]["datetime"] == "2027-11-06T23:59:00-07:00"


def test_day_schema_has_fields():
    assert "fields" in day_schema()


def test_day_schema_has_two_fields():
    assert len(day_fields()) == 2


@pytest.mark.parametrize(
    ("index", "name"),
    [(0, "datetime"), (1, "sea_level")],
)
def test_day_field_name(index, name):
    assert day_fields()[index]["name"] == name


def test_day_sea_level_field_has_unit():
    assert day_fields()[1]["unit"] == "m"


def test_day_datetime_field_has_type():
    assert day_fields()[0]["type"] == "datetime"


def test_day_datetime_field_has_format():
    assert day_fields()[0]["format"] == "%Y-%m-%dT%H:%M:%S%z"


def test_day_sea_level_field_has_type():
    assert day_fields()[1]["type"] == "number"
