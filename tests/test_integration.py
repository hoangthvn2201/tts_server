from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


class TestHealth:
    def test_health_returns_ok(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert body["provider"] == "vieneu"
        assert body["provider_ready"] is True

    def test_info_returns_service_metadata(self, client: TestClient) -> None:
        response = client.get("/info")
        assert response.status_code == 200
        body = response.json()
        assert body["service"] == "tts-server"
        assert body["provider"] == "vieneu"
        assert isinstance(body["max_text_length"], int)


class TestVoices:
    def test_list_voices_returns_all_vieneu_voices(self, client: TestClient) -> None:
        response = client.get("/api/voices")
        assert response.status_code == 200
        body = response.json()
        assert body["provider"] == "vieneu"
        voices = body["voices"]
        assert len(voices) >= 1
        for voice in voices:
            assert "id" in voice
            assert "name" in voice
            assert "language" in voice
            assert "gender" in voice

    def test_voices_include_default_voice(self, client: TestClient) -> None:
        response = client.get("/api/voices")
        voice_ids = [v["id"] for v in response.json()["voices"]]
        assert "xuan_vinh" in voice_ids


class TestSynthesize:
    def test_synthesize_returns_wav_bytes(self, client: TestClient) -> None:
        response = client.post(
            "/api/synthesize",
            json={"text": "Xin chào thế giới", "format": "wav"},
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "audio/wav"
        assert len(response.content) > 0
        assert response.content[:4] == b"RIFF"

    def test_synthesize_with_explicit_default_voice(self, client: TestClient) -> None:
        response = client.post(
            "/api/synthesize",
            json={"text": "Xin chào", "voice_id": "xuan_vinh", "format": "wav"},
        )
        assert response.status_code == 200
        assert response.headers.get("x-voice-id") == "xuan_vinh"

    def test_synthesize_with_northern_voice(self, client: TestClient) -> None:
        response = client.post(
            "/api/synthesize",
            json={"text": "Xin chào", "voice_id": "pham_tuyen", "format": "wav"},
        )
        assert response.status_code == 200
        assert response.headers.get("x-voice-id") == "pham_tuyen"

    def test_synthesize_returns_character_count_header(self, client: TestClient) -> None:
        text = "Hệ thống hoạt động tốt"
        response = client.post("/api/synthesize", json={"text": text, "format": "wav"})
        assert response.status_code == 200
        assert response.headers.get("x-character-count") == str(len(text))

    def test_synthesize_rejects_unknown_voice(self, client: TestClient) -> None:
        response = client.post(
            "/api/synthesize",
            json={"text": "test", "voice_id": "nonexistent_voice"},
        )
        assert response.status_code == 422

    def test_synthesize_rejects_empty_text(self, client: TestClient) -> None:
        response = client.post("/api/synthesize", json={"text": ""})
        assert response.status_code == 422

    def test_synthesize_rejects_text_exceeding_max_length(self, client: TestClient) -> None:
        oversized = "a" * 6000
        response = client.post("/api/synthesize", json={"text": oversized})
        assert response.status_code == 422
        assert "maximum allowed length" in response.json()["detail"]


class TestSynthesizeStream:
    def test_stream_returns_chunked_audio(self, client: TestClient) -> None:
        response = client.post(
            "/api/synthesize/stream",
            json={"text": "Dòng âm thanh thử nghiệm", "format": "wav"},
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "audio/wav"
        assert len(response.content) > 0

    def test_stream_rejects_oversized_text(self, client: TestClient) -> None:
        response = client.post(
            "/api/synthesize/stream",
            json={"text": "x" * 6000},
        )
        assert response.status_code == 422
