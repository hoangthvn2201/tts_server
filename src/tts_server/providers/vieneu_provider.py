from __future__ import annotations

import io
import logging
import tempfile
from pathlib import Path

from tts_server.contracts import (
    DEFAULT_VOICE_ID,
    VIENEU_VOICE_ID_MAP,
    VIENEU_VOICES,
    AudioFormat,
    SynthesisRequest,
    SynthesisResult,
    VoiceInfo,
)

logger = logging.getLogger(__name__)


class VieneuProvider:
    """TTS provider backed by the Vieneu Vietnamese TTS library.

    One Vieneu engine instance is shared across all requests.
    Voice data objects are loaded lazily and cached by slug ID.
    """

    provider_name = "vieneu"

    def __init__(self) -> None:
        from vieneu import Vieneu  # type: ignore[import]

        self._engine = Vieneu()
        self._voice_cache: dict[str, object] = {}
        logger.info("Vieneu engine loaded")

    def _get_voice_data(self, voice_id: str) -> object | None:
        """Return cached voice data for a slug ID, loading it on first access.

        Returns None for the default voice (engine default is used instead).
        """
        if voice_id == DEFAULT_VOICE_ID:
            return None

        if voice_id in self._voice_cache:
            return self._voice_cache[voice_id]

        vieneu_name = VIENEU_VOICE_ID_MAP.get(voice_id)
        if vieneu_name is None:
            raise ValueError(f"Unknown voice_id '{voice_id}'")

        voice_data = self._engine.get_preset_voice(vieneu_name)
        self._voice_cache[voice_id] = voice_data
        logger.info("Loaded voice data for '%s' (%s)", voice_id, vieneu_name)
        return voice_data

    def list_voices(self) -> list[VoiceInfo]:
        return list(VIENEU_VOICES)

    def synthesize(self, request: SynthesisRequest) -> SynthesisResult:
        voice_id = request.voice_id or DEFAULT_VOICE_ID

        if voice_id not in VIENEU_VOICE_ID_MAP:
            raise ValueError(f"Unknown voice_id '{voice_id}'")

        voice_data = self._get_voice_data(voice_id)

        if voice_data is not None:
            audio = self._engine.infer(text=request.text, voice=voice_data)
        else:
            audio = self._engine.infer(text=request.text)

        audio_bytes = self._audio_to_bytes(audio, request.format)

        return SynthesisResult(
            audio_bytes=audio_bytes,
            voice_id=voice_id,
            format=request.format,
            character_count=len(request.text),
        )

    def health_check(self) -> bool:
        return self._engine is not None

    def _audio_to_bytes(self, audio: object, fmt: AudioFormat) -> bytes:
        """Serialize Vieneu audio to bytes using a temp file (save requires a path)."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = Path(tmp.name)

        try:
            self._engine.save(audio, str(tmp_path))
            wav_bytes = tmp_path.read_bytes()
        finally:
            tmp_path.unlink(missing_ok=True)

        if fmt == AudioFormat.WAV:
            return wav_bytes

        if fmt == AudioFormat.MP3:
            return _wav_to_mp3(wav_bytes)

        return wav_bytes


def _wav_to_mp3(wav_bytes: bytes) -> bytes:
    try:
        import pydub  # type: ignore[import]

        segment = pydub.AudioSegment.from_wav(io.BytesIO(wav_bytes))
        buf = io.BytesIO()
        segment.export(buf, format="mp3")
        buf.seek(0)
        return buf.read()
    except Exception as exc:
        logger.warning("MP3 encoding failed, returning WAV instead: %s", exc)
        return wav_bytes
