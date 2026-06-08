# TTS Server

Standalone FastAPI service that converts text to speech for the AutoRepr pipeline (Module 5).

Default provider: **Vieneu** — a Vietnamese TTS library with multiple regional voices.
The provider layer is a typed Protocol so any future provider (e.g. ElevenLabs, Coqui, or a cloud API) can be swapped in without touching routes or orchestration.

---

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Provider readiness check |
| `GET` | `/info` | Server metadata (env, provider, limits) |
| `GET` | `/api/voices` | List all available voices |
| `POST` | `/api/synthesize` | Synthesize text → audio file (buffered) |
| `POST` | `/api/synthesize/stream` | Synthesize text → audio (chunked stream) |

### POST `/api/synthesize`

Request body:

```json
{
  "text": "Xin chào thế giới",
  "voice_id": "xuan_vinh",
  "format": "wav"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `text` | string | yes | Text to synthesize (max `TTS_MAX_TEXT_LENGTH` chars) |
| `voice_id` | string | no | Voice ID from `/api/voices`; omit to use the default |
| `format` | `"wav"` \| `"mp3"` | no | Output format (default `wav`) |

Response: raw audio bytes with `Content-Type: audio/wav` or `audio/mpeg`.

Response headers:

| Header | Value |
|--------|-------|
| `X-Voice-Id` | Voice used for synthesis |
| `X-Character-Count` | Number of characters synthesized |

---

## Available Voices (Vieneu)

| ID | Vieneu Name | Language | Gender |
|----|-------------|----------|--------|
| `xuan_vinh` | Xuân Vĩnh (Nam - Miền Nam) | vi | Male (default) |
| `thuc_doan` | Thục Đoan (Nữ - Miền Nam) | vi | Female |
| `pham_tuyen` | Phạm Tuyên (Nam - Miền Bắc) | vi | Male |
| `bich_ngoc` | Bích Ngọc (Nữ - Miền Bắc) | vi | Female |

---

## Setup

The package source lives under `src/`, so the package must be installed (editable mode) before it can be imported.

```bash
cd tts_server

python -m venv .venv
source .venv/bin/activate

# Install the package in editable mode (registers tts_server on sys.path)
pip install -e ".[dev]"
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TTS_HOST` | `127.0.0.1` | Bind address |
| `TTS_PORT` | `8001` | Bind port |
| `TTS_ENV` | `development` | Runtime environment |
| `TTS_DEBUG` | `true` (non-production) | Enable hot reload |
| `TTS_PROVIDER` | `vieneu` | Active TTS provider |
| `TTS_MAX_TEXT_LENGTH` | `5000` | Maximum accepted text length (characters) |
| `TTS_OUTPUT_DIR` | `tts_outputs/` | Directory for cached audio output (future use) |

---

## Run

All commands must be run from the `tts_server/` directory with the venv activated and the package installed (see Setup above).

```bash
cd tts_server
source .venv/bin/activate

# Option 1 — installed entry-point script
tts-server

# Option 2 — module invocation
python -m tts_server.main

# Option 3 — uvicorn directly (useful for custom reload/workers flags)
uvicorn src.tts_server.app:create_app --factory --host 127.0.0.1 --port 8001 --reload
```

> **Without installing:** if you want to skip `pip install -e .`, prefix any command with `PYTHONPATH=src`:
> ```bash
> PYTHONPATH=src python -m tts_server.main
> PYTHONPATH=src uvicorn tts_server.app:create_app --factory --port 8001 --reload
> ```

Server starts at `http://127.0.0.1:8001`.

---

## Testing

```bash
pytest
```

Integration tests cover:
- Health and info endpoints
- Voice listing
- Synthesis with default and explicit voice
- Response headers (`X-Voice-Id`, `X-Character-Count`)
- WAV magic-bytes check (`RIFF` header)
- Rejection of unknown voice, empty text, and oversized text
- Streaming endpoint

---

## Project Structure

```
tts_server/
├── src/tts_server/
│   ├── __init__.py
│   ├── main.py              # Uvicorn entry point
│   ├── config.py            # Settings from environment
│   ├── app.py               # FastAPI app factory
│   ├── contracts.py         # SynthesisRequest, SynthesisResult, VoiceInfo
│   ├── providers/
│   │   ├── base.py          # TTSProvider Protocol
│   │   └── vieneu_provider.py  # Vieneu implementation
│   └── routes/
│       ├── system.py        # /health, /info
│       └── synthesis.py     # /api/voices, /api/synthesize, /api/synthesize/stream
├── tests/
│   ├── conftest.py          # TestClient fixture
│   └── test_integration.py  # Integration tests
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## Adding a New Provider

1. Create `src/tts_server/providers/my_provider.py` implementing the `TTSProvider` Protocol (`list_voices`, `synthesize`, `health_check`).
2. Register it in `app.py`'s `_build_provider` switch.
3. Set `TTS_PROVIDER=my_provider` in the environment.

No route or contract changes required.
