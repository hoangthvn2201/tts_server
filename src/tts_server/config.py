from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _read_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _read_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return float(value)


def _read_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    debug: bool
    environment: str
    provider: str
    max_text_length: int
    output_dir: Path

    # ── Engine placement (Vieneu backend) ────────────────────────────────────
    # mode:    "v3turbo" (48 kHz, highest quality) | "fast" | "turbo_gpu" | ...
    # device:  "auto" | "cuda" | "cpu"
    # dtype:   "auto" | "float32" | "bfloat16" | "float16"
    #          NOTE: "auto" on GPU picks bf16/fp16. For MAX quality use "float32".
    # backend: "auto" | "pytorch" | "onnx"  (GPU max quality = "pytorch")
    mode: str = "v3turbo"
    device: str = "auto"
    dtype: str = "auto"
    backend: str = "auto"

    # ── v3turbo inference quality knobs (engine defaults shown) ──────────────
    emotion: str = "natural"            # "natural" | "storytelling"
    temperature: float = 0.8
    top_k: int = 25
    top_p: float = 0.95
    repetition_penalty: float = 1.2
    max_new_frames: int = 300
    max_chars: int = 256
    silence_p: float = 0.15
    crossfade_p: float = 0.0
    apply_watermark: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        base_dir = Path(__file__).resolve().parents[3]
        environment = os.getenv("TTS_ENV", "development")
        debug = _read_bool("TTS_DEBUG", default=environment != "production")

        output_dir_raw = os.getenv("TTS_OUTPUT_DIR", str(base_dir / "tts_outputs"))
        output_dir = Path(output_dir_raw)
        if not output_dir.is_absolute():
            output_dir = base_dir / output_dir

        return cls(
            host=os.getenv("TTS_HOST", "127.0.0.1"),
            port=int(os.getenv("TTS_PORT", "8001")),
            debug=debug,
            environment=environment,
            provider=os.getenv("TTS_PROVIDER", "vieneu"),
            max_text_length=int(os.getenv("TTS_MAX_TEXT_LENGTH", "5000")),
            output_dir=output_dir,
            mode=os.getenv("TTS_MODE", "v3turbo"),
            device=os.getenv("TTS_DEVICE", "auto"),
            dtype=os.getenv("TTS_DTYPE", "auto"),
            backend=os.getenv("TTS_BACKEND", "auto"),
            emotion=os.getenv("TTS_EMOTION", "natural"),
            temperature=_read_float("TTS_TEMPERATURE", 0.8),
            top_k=_read_int("TTS_TOP_K", 25),
            top_p=_read_float("TTS_TOP_P", 0.95),
            repetition_penalty=_read_float("TTS_REPETITION_PENALTY", 1.2),
            max_new_frames=_read_int("TTS_MAX_NEW_FRAMES", 300),
            max_chars=_read_int("TTS_MAX_CHARS", 256),
            silence_p=_read_float("TTS_SILENCE_P", 0.15),
            crossfade_p=_read_float("TTS_CROSSFADE_P", 0.0),
            apply_watermark=_read_bool("TTS_APPLY_WATERMARK", default=True),
        )
