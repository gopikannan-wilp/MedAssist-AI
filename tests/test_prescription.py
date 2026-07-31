from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_prescription_explanation_success() -> None:
    response = client.post(
        "/api/v1/prescription-explanation",
        json={
            "medication_name": "Example Medicine",
            "instructions": "Take one tablet twice daily with food for seven days.",
            "additional_notes": "Contact the pharmacist if you have questions.",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["medication_name"] == "Example Medicine"
    assert body["important_points"]
    assert body["provider"] == "local-baseline"
    assert body["model_name"] == "mediassist-prescription-explainer-v1"
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["disclaimer"]


def test_prescription_explanation_without_optional_notes() -> None:
    response = client.post(
        "/api/v1/prescription-explanation",
        json={
            "medication_name": "Example Medicine",
            "instructions": "Take one tablet once daily.",
        },
    )
    assert response.status_code == 200
    assert response.json()["important_points"]


def test_prescription_explanation_validation_error() -> None:
    response = client.post(
        "/api/v1/prescription-explanation",
        json={"medication_name": "A", "instructions": "Take"},
    )
    assert response.status_code == 422
