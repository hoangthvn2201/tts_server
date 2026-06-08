from __future__ import annotations

from fastapi import APIRouter, Request

router = APIRouter(tags=["system"])


@router.get("/health")
def healthcheck(request: Request) -> dict[str, object]:
    provider = request.app.state.provider
    return {
        "status": "ok",
        "provider": provider.provider_name,
        "provider_ready": provider.health_check(),
    }


@router.get("/info")
def server_info(request: Request) -> dict[str, object]:
    settings = request.app.state.settings
    provider = request.app.state.provider

    engine: dict[str, object] = {}
    engine_info = getattr(provider, "engine_info", None)
    if callable(engine_info):
        engine = engine_info()

    return {
        "service": "tts-server",
        "environment": settings.environment,
        "provider": settings.provider,
        "max_text_length": settings.max_text_length,
        "engine": engine,
        "inference": {
            "emotion": settings.emotion,
            "temperature": settings.temperature,
            "top_k": settings.top_k,
            "top_p": settings.top_p,
            "repetition_penalty": settings.repetition_penalty,
            "max_new_frames": settings.max_new_frames,
            "max_chars": settings.max_chars,
            "silence_p": settings.silence_p,
            "crossfade_p": settings.crossfade_p,
            "apply_watermark": settings.apply_watermark,
        },
    }
