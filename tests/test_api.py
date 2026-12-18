
from io import BytesIO

import pytest

from django.core.files.uploadedfile import SimpleUploadedFile


ENDPOINT = "/optimize-portfolio/"
LEGACY_ENDPOINT = "/api/optimize-portfolio/"


def create_csv():
    content = (
        "date,ASSET_A,ASSET_B,ASSET_C,ASSET_D\n"
        "2024-01-01,0.010,0.020,0.015,0.005\n"
        "2024-01-02,0.020,0.010,0.012,0.008\n"
        "2024-01-03,0.015,0.018,0.010,0.006\n"
        "2024-01-04,0.012,0.014,0.020,0.009\n"
        "2024-01-05,0.018,0.012,0.014,0.007\n"
    )

    return SimpleUploadedFile(
        "returns.csv",
        content.encode("utf-8"),
        content_type="text/csv"
    )


@pytest.mark.django_db
def test_api_returns_optimal_portfolio(api_client):
    response = api_client.post(
        ENDPOINT,
        {
            "file": create_csv(),
            "risk_level": "1.0",
            "max_weight": "0.30",
        },
        format="multipart"
    )

    assert response.status_code == 200

    data = response.json()

    assert "optimal_portfolio" in data

    portfolio = data["optimal_portfolio"]
    weights = list(portfolio.values())

    assert len(portfolio) == 4
    assert sum(weights) == pytest.approx(1.0, abs=1e-6)
    assert all(-1e-7 <= weight <= 0.30 + 1e-7
               for weight in weights)


@pytest.mark.django_db
def test_api_rejects_missing_file(api_client):
    response = api_client.post(
        ENDPOINT,
        {
            "risk_level": "1.0",
            "max_weight": "0.30",
        },
        format="multipart"
    )

    assert response.status_code == 400
    assert "file" in response.json()


@pytest.mark.django_db
def test_api_rejects_invalid_file_extension(api_client):
    invalid_file = SimpleUploadedFile(
        "returns.txt",
        b"some content",
        content_type="text/plain"
    )

    response = api_client.post(
        ENDPOINT,
        {
            "file": invalid_file,
            "risk_level": "1.0",
            "max_weight": "0.30",
        },
        format="multipart"
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_api_rejects_invalid_risk_level(api_client):
    response = api_client.post(
        ENDPOINT,
        {
            "file": create_csv(),
            "risk_level": "0",
            "max_weight": "0.30",
        },
        format="multipart"
    )

    assert response.status_code == 400
    assert "risk_level" in response.json()


@pytest.mark.django_db
def test_api_rejects_impossible_max_weight(api_client):
    response = api_client.post(
        ENDPOINT,
        {
            "file": create_csv(),
            "risk_level": "1.0",
            "max_weight": "0.20",
        },
        format="multipart"
    )

    assert response.status_code == 400
    assert "error" in response.json()


@pytest.mark.django_db
def test_api_health_check(api_client):
    response = api_client.get("/api/health/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


@pytest.mark.django_db
def test_api_supports_legacy_endpoint(api_client):
    response = api_client.post(
        LEGACY_ENDPOINT,
        {
            "file": create_csv(),
            "risk_level": "1.0",
            "max_weight": "0.30",
        },
        format="multipart"
    )

    assert response.status_code == 200
    assert "optimal_portfolio" in response.json()