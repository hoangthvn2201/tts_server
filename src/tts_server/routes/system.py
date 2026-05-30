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
    return {
        "service": "tts-server",
        "environment": settings.environment,
        "provider": settings.provider,
        "max_text_length": settings.max_text_length,
    }
