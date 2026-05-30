from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class AudioFormat(str, Enum):
    WAV = "wav"
    MP3 = "mp3"


class VoiceGender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class VoiceInfo:
    id: str
    name: str
    language: str
    gender: VoiceGender
    description: str = ""


@dataclass(frozen=True)
class SynthesisRequest:
    text: str
    voice_id: str | None = None
    format: AudioFormat = AudioFormat.WAV


@dataclass(frozen=True)
class SynthesisResult:
    audio_bytes: bytes
    voice_id: str
    format: AudioFormat
    character_count: int


VIENEU_VOICES: list[VoiceInfo] = [
    VoiceInfo(
        id="xuan_vinh",
        name="Xuân Vĩnh (Nam - Miền Nam)",
        language="vi",
        gender=VoiceGender.MALE,
        description="Southern Male voice (default)",
    ),
    VoiceInfo(
        id="thuc_doan",
        name="Thục Đoan (Nữ - Miền Nam)",
        language="vi",
        gender=VoiceGender.FEMALE,
        description="Southern Female voice",
    ),
    VoiceInfo(
        id="pham_tuyen",
        name="Phạm Tuyên (Nam - Miền Bắc)",
        language="vi",
        gender=VoiceGender.MALE,
        description="Northern Male voice",
    ),
    VoiceInfo(
        id="bich_ngoc",
        name="Bích Ngọc (Nữ - Miền Bắc)",
        language="vi",
        gender=VoiceGender.FEMALE,
        description="Northern Female voice",
    ),
]

# Maps our clean slug IDs → the exact voice_id string Vieneu expects
VIENEU_VOICE_ID_MAP: dict[str, str] = {v.id: v.name for v in VIENEU_VOICES}

DEFAULT_VOICE_ID = "xuan_vinh"
