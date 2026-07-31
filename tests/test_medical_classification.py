from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_classify_appointment_text() -> None:
    response = client.post(
        "/api/v1/classify-medical-text",
        json={
            "text": "I need to reschedule my clinic appointment."
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["category"] == "appointment"
    assert body["matched_terms"]
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["provider"] == "local-baseline"
    assert body["model_name"] == "mediassist-keyword-classifier-v1"


def test_classify_test_result_text() -> None:
    response = client.post(
        "/api/v1/classify-medical-text",
        json={
            "text": "Please help me understand my blood test result."
        },
    )

    assert response.status_code == 200
    assert response.json()["category"] == "test_result"


def test_classify_general_text() -> None:
    response = client.post(
        "/api/v1/classify-medical-text",
        json={
            "text": "I have a general healthcare question."
        },
    )

    assert response.status_code == 200
    assert response.json()["category"] == "general"


def test_classification_validation_error() -> None:
    response = client.post(
        "/api/v1/classify-medical-text",
        json={"text": "Hi"},
    )

    assert response.status_code == 422
