from __future__ import annotations

import logging

from fastapi import FastAPI

from tts_server.config import Settings
from tts_server.providers.vieneu_provider import VieneuProvider
from tts_server.routes.synthesis import router as synthesis_router
from tts_server.routes.system import router as system_router

logger = logging.getLogger(__name__)


def _build_provider(settings: Settings) -> object:
    if settings.provider == "vieneu":
        return VieneuProvider(settings)
    raise ValueError(f"Unknown TTS provider: '{settings.provider}'")


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings or Settings.from_env()

    resolved.output_dir.mkdir(parents=True, exist_ok=True)

    provider = _build_provider(resolved)
    logger.info("TTS server starting (provider=%s, env=%s)", resolved.provider, resolved.environment)

    app = FastAPI(
        title="TTS Server",
        description="Text-to-Speech service for AutoRepr",
        version="1.0.0",
    )

    app.state.settings = resolved
    app.state.provider = provider

    app.include_router(system_router)
    app.include_router(synthesis_router)

    return app
