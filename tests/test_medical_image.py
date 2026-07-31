from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def _create_png_bytes(
    width: int = 32,
    height: int = 24,
    brightness: int = 128,
) -> bytes:
    image = Image.new(
        "RGB",
        (width, height),
        color=(brightness, brightness, brightness),
    )
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_medical_image_analysis_success() -> None:
    response = client.post(
        "/api/v1/analyze-medical-image",
        files={
            "image": (
                "sample.png",
                _create_png_bytes(),
                "image/png",
            )
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["filename"] == "sample.png"
    assert body["content_type"] == "image/png"
    assert body["image_width"] == 32
    assert body["image_height"] == 24
    assert body["provider"] == "local-baseline"
    assert body["model_name"] == "mediassist-image-baseline-v1"
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["disclaimer"]


def test_medical_image_rejects_unsupported_type() -> None:
    response = client.post(
        "/api/v1/analyze-medical-image",
        files={
            "image": (
                "sample.txt",
                b"not an image",
                "text/plain",
            )
        },
    )

    assert response.status_code == 415


def test_medical_image_rejects_invalid_image() -> None:
    response = client.post(
        "/api/v1/analyze-medical-image",
        files={
            "image": (
                "invalid.png",
                b"invalid image content",
                "image/png",
            )
        },
    )

    assert response.status_code == 400
