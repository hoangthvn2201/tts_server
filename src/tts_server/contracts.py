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


# The 10 preset voices the Vieneu engine actually ships. Each VoiceInfo.name is
# the EXACT preset string the engine's get_preset_voice() expects — do not add
# decorative suffixes here, or lookups will fail.
VIENEU_VOICES: list[VoiceInfo] = [
    VoiceInfo(
        id="ngoc_lan",
        name="Ngọc Lan",
        language="vi",
        gender=VoiceGender.FEMALE,
        description="Nữ - giọng dịu dàng",
    ),
    VoiceInfo(
        id="gia_bao",
        name="Gia Bảo",
        language="vi",
        gender=VoiceGender.MALE,
        description="Nam - giọng mượt mà",
    ),
    VoiceInfo(
        id="thai_son",
        name="Thái Sơn",
        language="vi",
        gender=VoiceGender.MALE,
        description="Nam - giọng chắc khỏe",
    ),
    VoiceInfo(
        id="duc_tri",
        name="Đức Trí",
        language="vi",
        gender=VoiceGender.MALE,
        description="Nam - giọng rõ ràng",
    ),
    VoiceInfo(
        id="my_duyen",
        name="Mỹ Duyên",
        language="vi",
        gender=VoiceGender.FEMALE,
        description="Nữ - giọng mượt mà",
    ),
    VoiceInfo(
        id="truc_ly",
        name="Trúc Ly",
        language="vi",
        gender=VoiceGender.FEMALE,
        description="Nữ - giọng trẻ trung",
    ),
    VoiceInfo(
        id="xuan_vinh",
        name="Xuân Vĩnh",
        language="vi",
        gender=VoiceGender.MALE,
        description="Nam - giọng vui tươi",
    ),
    VoiceInfo(
        id="trong_huu",
        name="Trọng Hữu",
        language="vi",
        gender=VoiceGender.MALE,
        description="Nam - giọng uyên bác",
    ),
    VoiceInfo(
        id="binh_an",
        name="Bình An",
        language="vi",
        gender=VoiceGender.MALE,
        description="Nam - giọng điềm đạm (mặc định)",
    ),
    VoiceInfo(
        id="ngoc_linh",
        name="Ngọc Linh",
        language="vi",
        gender=VoiceGender.FEMALE,
        description="Nữ - giọng tươi sáng",
    ),
]

# Maps our clean slug IDs → the exact preset name the Vieneu engine expects.
VIENEU_VOICE_ID_MAP: dict[str, str] = {v.id: v.name for v in VIENEU_VOICES}

# Backwards-compatible aliases: legacy slugs → an existing canonical slug,
# matched by gender. These resolve to a real preset but are not listed in
# /api/voices. xuan_vinh is already a canonical slug, so it needs no alias.
VIENEU_VOICE_ALIASES: dict[str, str] = {
    "thuc_doan": "my_duyen",
    "pham_tuyen": "trong_huu",
    "bich_ngoc": "ngoc_linh",
}
for _alias, _target in VIENEU_VOICE_ALIASES.items():
    VIENEU_VOICE_ID_MAP[_alias] = VIENEU_VOICE_ID_MAP[_target]

# The engine's own default voice is "Bình An"; keep the default slug consistent.
DEFAULT_VOICE_ID = "binh_an"
