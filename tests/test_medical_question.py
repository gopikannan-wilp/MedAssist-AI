from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_medical_question_success() -> None:
    response = client.post(
        "/api/v1/medical-question",
        json={
            "question": "What are common causes of fever?",
            "patient_context": "Adult with symptoms for two days.",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["answer"]
    assert body["provider"] == "local-baseline"
    assert body["model_name"] == "mediassist-baseline-v1"
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["disclaimer"]


def test_medical_question_validation_error() -> None:
    response = client.post(
        "/api/v1/medical-question",
        json={"question": "Hi"},
    )
    assert response.status_code == 422
