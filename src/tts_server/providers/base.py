from __future__ import annotations

from typing import Protocol

from tts_server.contracts import SynthesisRequest, SynthesisResult, VoiceInfo


class TTSProvider(Protocol):
    provider_name: str

    def list_voices(self) -> list[VoiceInfo]:
        """Return all voices available on this provider."""

    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        """Synthesize text into audio bytes."""

    def health_check(self) -> bool:
        """Return True if the provider is ready to serve requests."""
