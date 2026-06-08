from __future__ import annotations

import io
import logging
import tempfile
from pathlib import Path

from tts_server.config import Settings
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

# Inference kwargs that only the v3turbo backend understands. Older
# backends (fast/turbo/standard) accept a smaller set, handled below.
_V3TURBO_ONLY = {"emotion", "top_p", "repetition_penalty", "max_new_frames"}


class VieneuProvider:
    """TTS provider backed by the Vieneu Vietnamese TTS library.

    One Vieneu engine instance is shared across all requests. The engine is
    placed and tuned from :class:`Settings` (device/dtype/backend + inference
    quality knobs). Voice data objects are loaded lazily and cached by slug ID.
    """

    provider_name = "vieneu"

    def __init__(self, settings: Settings | None = None) -> None:
        from vieneu import Vieneu  # type: ignore[import]

        self._settings = settings or Settings.from_env()
        self._mode = self._settings.mode
        self._voice_cache: dict[str, object] = {}

        # v3turbo accepts device/dtype/backend; pass them only for that mode so
        # we don't hand unexpected kwargs to a different backend's constructor.
        engine_kwargs: dict[str, object] = {}
        if self._mode == "v3turbo":
            engine_kwargs = {
                "device": self._settings.device,
                "dtype": self._settings.dtype,
                "backend": self._settings.backend,
            }

        logger.info(
            "Loading Vieneu engine (mode=%s, device=%s, dtype=%s, backend=%s)",
            self._mode,
            self._settings.device,
            self._settings.dtype,
            self._settings.backend,
        )
        self._engine = Vieneu(mode=self._mode, **engine_kwargs)
        logger.info("Vieneu engine loaded: %s", self.engine_info())

    def engine_info(self) -> dict[str, object]:
        """Best-effort report of where/how the engine is actually running.

        Used by the /info endpoint so callers can confirm GPU + dtype without
        guessing. Falls back gracefully across backends that expose less.
        """
        backend = getattr(self._engine, "backend", None)
        info: dict[str, object] = {
            "mode": self._mode,
            "backend": backend,
            "sample_rate": getattr(self._engine, "sample_rate", None),
        }

        if backend == "onnx":
            # The torch-free CPU path has no torch device/dtype to report.
            info["device"] = "cpu"
            info["dtype"] = "onnx"
            return info

        # PyTorch path: read the real torch.device / torch.dtype off the inner
        # engine. Stringified torch objects look like "cuda:0" / "torch.float32".
        inner = getattr(self._engine, "engine", None)
        device = getattr(inner, "device", None)
        dtype = getattr(inner, "dtype", None)
        info["device"] = str(device) if device is not None else self._settings.device
        info["dtype"] = str(dtype) if dtype is not None else self._settings.dtype
        return info

    def _infer_kwargs(self) -> dict[str, object]:
        """Build the per-request inference quality kwargs from settings."""
        s = self._settings
        kwargs: dict[str, object] = {
            "emotion": s.emotion,
            "temperature": s.temperature,
            "top_k": s.top_k,
            "top_p": s.top_p,
            "repetition_penalty": s.repetition_penalty,
            "max_new_frames": s.max_new_frames,
            "max_chars": s.max_chars,
            "silence_p": s.silence_p,
            "crossfade_p": s.crossfade_p,
            "apply_watermark": s.apply_watermark,
        }
        if self._mode != "v3turbo":
            for key in _V3TURBO_ONLY:
                kwargs.pop(key, None)
        return kwargs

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
        infer_kwargs = self._infer_kwargs()

        if voice_data is not None:
            audio = self._engine.infer(text=request.text, voice=voice_data, **infer_kwargs)
        else:
            audio = self._engine.infer(text=request.text, **infer_kwargs)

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
