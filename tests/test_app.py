from fastapi.testclient import TestClient

from app.extractor import ExtractionResult
from app.main import app


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_upload_template_accepts_browser_ocr_fallback(monkeypatch):
    import app.main as main

    extracted = []
    monkeypatch.setattr(main, "extract_text", lambda *_: ExtractionResult("", "image_ocr"))
    monkeypatch.setattr(main, "embed_text", lambda text: [0.1, 0.2])
    monkeypatch.setattr(main.storage, "add_template", lambda **kwargs: extracted.append(kwargs) or 1)
    monkeypatch.setattr(
        main.storage,
        "get_template",
        lambda _: {
            "id": 1,
            "name": "Demo",
            "category": None,
            "filename": "demo.jpg",
            "extracted_text": extracted[0]["extracted_text"],
            "created_at": "2026-11-23T00:00:00",
        },
    )

    client = TestClient(app)
    response = client.post(
        "/api/templates",
        files={"file": ("demo.jpg", b"image bytes", "image/jpeg")},
        data={"name": "Demo", "ocr_text": "Invoice number 123"},
    )

    assert response.status_code == 200
    assert response.json()["text_preview"] == "Invoice number 123"
    assert extracted[0]["extracted_text"] == "Invoice number 123"
