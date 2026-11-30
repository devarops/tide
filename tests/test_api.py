from tide.api import app


def test_app_exists():
    assert app is not None
