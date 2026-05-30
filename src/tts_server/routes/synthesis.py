from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from tts_server.contracts import AudioFormat, SynthesisRequest

router = APIRouter(prefix="/api", tags=["synthesis"])

_MIME: dict[AudioFormat, str] = {
    AudioFormat.WAV: "audio/wav",
    AudioFormat.MP3: "audio/mpeg",
}


class SynthesizeBody(BaseModel):
    text: str = Field(..., min_length=1, description="Text to synthesize")
    voice_id: str | None = Field(None, description="Voice ID; omit to use the default voice")
    format: AudioFormat = Field(AudioFormat.WAV, description="Output audio format")


@router.get("/voices")
def list_voices(request: Request) -> dict[str, object]:
    """Return all voices available on the active provider."""
    provider = request.app.state.provider
    voices = provider.list_voices()
    return {
        "provider": provider.provider_name,
        "voices": [
            {
                "id": v.id,
                "name": v.name,
                "language": v.language,
                "gender": v.gender,
                "description": v.description,
            }
            for v in voices
        ],
    }


@router.post("/synthesize")
def synthesize(body: SynthesizeBody, request: Request) -> Response:
    """Synthesize text and return the audio file directly."""
    settings = request.app.state.settings
    provider = request.app.state.provider

    if len(body.text) > settings.max_text_length:
        raise HTTPException(
            status_code=422,
            detail=f"Text exceeds maximum allowed length of {settings.max_text_length} characters",
        )

    synthesis_request = SynthesisRequest(
        text=body.text,
        voice_id=body.voice_id,
        format=body.format,
    )

    try:
        result = provider.synthesize(synthesis_request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Synthesis failed: {exc}") from exc

    mime = _MIME.get(result.format, "audio/wav")
    filename = f"speech.{result.format.value}"

    return Response(
        content=result.audio_bytes,
        media_type=mime,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Voice-Id": result.voice_id,
            "X-Character-Count": str(result.character_count),
        },
    )


@router.post("/synthesize/stream")
def synthesize_stream(body: SynthesizeBody, request: Request) -> StreamingResponse:
    """Synthesize text and stream the audio back."""
    settings = request.app.state.settings
    provider = request.app.state.provider

    if len(body.text) > settings.max_text_length:
        raise HTTPException(
            status_code=422,
            detail=f"Text exceeds maximum allowed length of {settings.max_text_length} characters",
        )

    synthesis_request = SynthesisRequest(
        text=body.text,
        voice_id=body.voice_id,
        format=body.format,
    )

    try:
        result = provider.synthesize(synthesis_request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Synthesis failed: {exc}") from exc

    mime = _MIME.get(result.format, "audio/wav")

    def _audio_chunks(data: bytes, chunk_size: int = 4096):
        for i in range(0, len(data), chunk_size):
            yield data[i : i + chunk_size]

    return StreamingResponse(
        _audio_chunks(result.audio_bytes),
        media_type=mime,
        headers={
            "X-Voice-Id": result.voice_id,
            "X-Character-Count": str(result.character_count),
        },
    )
