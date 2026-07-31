from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_summarization_success() -> None:
    text = (
        "The patient reported fever and cough for three days. "
        "The examination showed mild dehydration. "
        "The clinician advised oral fluids and rest. "
        "The patient was asked to seek urgent care for breathing difficulty."
    )

    response = client.post(
        "/api/v1/summarize",
        json={
            "text": text,
            "max_sentences": 2,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["summary"]
    assert body["original_word_count"] > 0
    assert body["summary_word_count"] > 0
    assert body["summary_word_count"] <= body["original_word_count"]
    assert 0.0 <= body["compression_ratio"] <= 1.0
    assert body["provider"] == "local-baseline"
    assert body["model_name"] == "mediassist-extractive-summarizer-v1"
    assert body["disclaimer"]


def test_summarization_validation_error_for_short_text() -> None:
    response = client.post(
        "/api/v1/summarize",
        json={
            "text": "Too short",
            "max_sentences": 2,
        },
    )

    assert response.status_code == 422


def test_summarization_validation_error_for_sentence_limit() -> None:
    response = client.post(
        "/api/v1/summarize",
        json={
            "text": (
                "The patient reported fever for two days. "
                "The clinician advised hydration and rest."
            ),
            "max_sentences": 20,
        },
    )

    assert response.status_code == 422
