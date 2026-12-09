
import pytest
from app import app as flask_app


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True

    with flask_app.test_client() as client:
        yield client


def test_serviceable_pincode_cod_allowed(client):
    response = client.get(
        "/serviceability?pincode=560020&cod_amount=1200"
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["is_serviceable"] is True
    assert data["cod_allowed"] is True


def test_cod_disabled(client):
    response = client.get(
        "/serviceability?pincode=560014&cod_amount=1200"
    )

    data = response.get_json()

    assert data["is_serviceable"] is True
    assert data["cod_allowed"] is False


def test_cod_limit_exceeded(client):
    response = client.get(
        "/serviceability?pincode=560020&cod_amount=7000"
    )

    data = response.get_json()

    assert data["cod_allowed"] is False
    assert "maximum COD limit" in data["reason"]


def test_unserviceable_pincode(client):
    response = client.get(
        "/serviceability?pincode=560023&cod_amount=1000"
    )

    data = response.get_json()

    assert data["is_serviceable"] is False
    assert data["cod_allowed"] is False


def test_duplicate_pincode(client):
    response = client.get(
        "/serviceability?pincode=411001&cod_amount=1000"
    )

    data = response.get_json()

    assert data["is_serviceable"] is True
    assert data["cod_allowed"] is False
    assert data["max_cod"] == 0


def test_missing_cod_limit(client):
    response = client.get(
        "/serviceability?pincode=411045&cod_amount=1000"
    )

    data = response.get_json()

    assert data["is_serviceable"] is True
    assert data["cod_allowed"] is False
    assert data["max_cod"] is None


def test_unknown_pincode(client):
    response = client.get(
        "/serviceability?pincode=999999&cod_amount=1000"
    )

    data = response.get_json()

    assert data["is_serviceable"] is False
    assert data["cod_allowed"] is False


def test_invalid_pincode(client):
    response = client.get(
        "/serviceability?pincode=1234&cod_amount=1000"
    )

    assert response.status_code == 400


def test_negative_cod_amount(client):
    response = client.get(
        "/serviceability?pincode=560020&cod_amount=-100"
    )

    assert response.status_code == 400


def test_missing_cod_amount(client):
    response = client.get(
        "/serviceability?pincode=560020"
    )

    assert response.status_code == 400
