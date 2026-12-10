import sys
from pathlib import Path
from io import BytesIO

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Check Your Constitution" in response.data


def test_missing_file(client):
    response = client.post(
        "/",
        data={"asuc_sponsored": "no"}
    )

    assert response.status_code == 400
    assert b"Please upload a constitution." in response.data


def test_missing_sponsorship(client):
    response = client.post(
        "/",
        data={
            "constitution": (
                BytesIO(b"Sample constitution."),
                "sample.txt"
            )
        }
    )

    assert response.status_code == 400
    assert b"Please select a sponsorship status." in response.data


def test_unsupported_file(client):
    response = client.post(
        "/",
        data={
            "constitution": (
                BytesIO(b"Unsupported file."),
                "sample.csv"
            ),
            "asuc_sponsored": "no"
        }
    )

    assert response.status_code == 400
    assert b"Unsupported file type" in response.data


def test_empty_file(client):
    response = client.post(
        "/",
        data={
            "constitution": (
                BytesIO(b""),
                "empty.txt"
            ),
            "asuc_sponsored": "no"
        }
    )

    assert response.status_code == 400
    assert b"The uploaded file is empty." in response.data


def test_invalid_pdf(client):
    response = client.post(
        "/",
        data={
            "constitution": (
                BytesIO(b"This is not a real PDF."),
                "invalid.pdf"
            ),
            "asuc_sponsored": "no"
        }
    )

    assert response.status_code == 400
    assert b"Unable to read the document" in response.data


def test_valid_constitution(client):
    path = (
        PROJECT_ROOT / "samples"
        / "sample_rso_constitution.pdf"
    )

    with path.open("rb") as file:
        response = client.post(
            "/",
            data={
                "constitution": (
                    file,
                    "sample_rso_constitution.pdf"
                ),
                "asuc_sponsored": "no"
            }
        )

    assert response.status_code == 200
    assert b"Constitution Compliance Report" in response.data
    assert b"Corrections or manual review" in response.data


def test_upload_size_limit(client):
    large_file = BytesIO(
        b"x" * (11 * 1024 * 1024)
    )

    response = client.post(
        "/",
        data={
            "constitution": (
                large_file,
                "large.txt"
            ),
            "asuc_sponsored": "no"
        }
    )

    assert response.status_code == 413
    assert b"Upload is too large" in response.data


def test_text_length_limit(client):
    response = client.post(
        "/",
        data={
            "constitution": (
                BytesIO(b"x" * 100_001),
                "long.txt"
            ),
            "asuc_sponsored": "no"
        }
    )

    assert response.status_code == 400
    assert b"The document is too long" in response.data


def test_security_headers(client):
    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert response.headers["Cache-Control"] == "no-store"
    assert "Content-Security-Policy" in response.headers


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "healthy"
    }


def test_health_content_type(client):
    response = client.get("/health")

    assert response.content_type == "application/json"