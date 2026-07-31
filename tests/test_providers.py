from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.providers.provider_factory import get_text_provider

client = TestClient(app)


def test_provider_status_endpoint() -> None:
    response = client.get("/api/v1/providers/status")

    assert response.status_code == 200
    body = response.json()
    assert body["fallback_enabled"] is True
    assert "openai" in body["providers"]
    assert "huggingface" in body["providers"]
    assert "local" in body["providers"]


@patch.dict(
    "os.environ",
    {"AI_PROVIDER": "openai", "OPENAI_API_KEY": ""},
    clear=False,
)
def test_openai_without_key_uses_no_hosted_provider() -> None:
    assert get_text_provider() is None


@patch.dict(
    "os.environ",
    {"AI_PROVIDER": "huggingface", "HF_TOKEN": ""},
    clear=False,
)
def test_huggingface_without_token_uses_no_hosted_provider() -> None:
    assert get_text_provider() is None


@patch.dict(
    "os.environ",
    {"AI_PROVIDER": "local"},
    clear=False,
)
def test_medical_question_local_fallback() -> None:
    response = client.post(
        "/api/v1/medical-question",
        json={"question": "What are common causes of fever?"},
    )

    assert response.status_code == 200
    assert response.json()["provider"] == "local-baseline"
