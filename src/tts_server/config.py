from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _read_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    debug: bool
    environment: str
    provider: str
    max_text_length: int
    output_dir: Path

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
        )
