"""Tests for Layer 2 FastAPI endpoints and audio caching."""

from pathlib import Path

from fastapi.testclient import TestClient

from prakob.api import create_app


def test_health_and_examples_endpoints(tmp_path: Path):
    app = create_app(cache_dir=tmp_path)
    client = TestClient(app)

    health = client.get("/api/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert "backends" in body
    assert "km-KH-SreymomNeural" in body["voices"]

    examples = client.get("/api/examples")
    assert examples.status_code == 200
    assert len(examples.json()["examples"]) >= 10


def test_frontend_index_served(tmp_path: Path):
    app = create_app(cache_dir=tmp_path)
    client = TestClient(app)

    resp = client.get("/")
    assert resp.status_code == 200
    assert "Prakob" in resp.text


def test_spell_endpoint_text_only(tmp_path: Path):
    app = create_app(cache_dir=tmp_path)
    client = TestClient(app)

    resp = client.post(
        "/api/spell",
        json={
            "text": "ស្រី",
            "tts_backend": "none",
            "include_audio": False,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["normalized"] == "ស្រី"
    assert data["full_tts_text"] == "ស ជើង រ, ស្រ; ដាក់ស្រៈ អី, ស្រី"
    assert data["tts_backend_used"] == "none"
    assert data["audio_url"] is None
    assert data["syllables"][0]["subscript"] == "រ"


def test_spell_endpoint_rejects_non_khmer_input(tmp_path: Path):
    app = create_app(cache_dir=tmp_path)
    client = TestClient(app)

    resp = client.post(
        "/api/spell",
        json={"text": "hello", "tts_backend": "none", "include_audio": False},
    )
    assert resp.status_code == 422


def test_audio_cache_path_traversal_rejected(tmp_path: Path):
    app = create_app(cache_dir=tmp_path)
    client = TestClient(app)

    resp = client.get("/audio/cache/not-a-valid-hash.mp3")
    assert resp.status_code == 400
