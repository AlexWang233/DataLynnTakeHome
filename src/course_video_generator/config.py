from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


DEFAULT_MINIMAX_CHINESE_VOICE = "Chinese (Mandarin)_Reliable_Executive"


def load_dotenv(path: Path = Path(".env"), override: bool = True) -> None:
    if not path.exists():
        return

    for line in path.read_text(encoding="utf-8-sig").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if override or key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True)
class Settings:
    llm_provider: str = "mock"
    tts_provider: str = "mock"
    output_language: str = "zh-CN"
    enable_plan_revision: bool = True
    default_voice: str = DEFAULT_MINIMAX_CHINESE_VOICE
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    openai_timeout_seconds: int = 120
    minimax_api_key: str = ""
    minimax_uid: str = ""
    minimax_group_id: str = ""
    minimax_model: str = "speech-2.8-hd"
    minimax_api_base: str = "https://api.minimax.io"
    minimax_audio_format: str = "mp3"
    minimax_sample_rate: int = 32000
    minimax_max_text_chars: int = 5000

    @classmethod
    def from_environment(cls) -> "Settings":
        load_dotenv()
        return cls(
            llm_provider=os.getenv("COURSE_VIDEO_LLM_PROVIDER", "mock"),
            tts_provider=os.getenv("COURSE_VIDEO_TTS_PROVIDER", "mock"),
            output_language=os.getenv("COURSE_VIDEO_OUTPUT_LANGUAGE", "zh-CN"),
            enable_plan_revision=_env_bool("COURSE_VIDEO_ENABLE_PLAN_REVISION", True),
            default_voice=os.getenv(
                "COURSE_VIDEO_DEFAULT_VOICE", DEFAULT_MINIMAX_CHINESE_VOICE
            ),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            openai_timeout_seconds=int(os.getenv("OPENAI_TIMEOUT_SECONDS", "120")),
            minimax_api_key=os.getenv("MINIMAX_API_KEY", ""),
            minimax_uid=os.getenv("MINIMAX_UID", ""),
            minimax_group_id=os.getenv("MINIMAX_GROUP_ID", ""),
            minimax_model=os.getenv("MINIMAX_MODEL", "speech-2.8-hd"),
            minimax_api_base=_minimax_api_base(
                os.getenv("MINIMAX_API_BASE", "https://api.minimax.io")
            ),
            minimax_audio_format=os.getenv("MINIMAX_AUDIO_FORMAT", "mp3"),
            minimax_sample_rate=int(os.getenv("MINIMAX_SAMPLE_RATE", "32000")),
            minimax_max_text_chars=int(os.getenv("MINIMAX_MAX_TEXT_CHARS", "5000")),
        )


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _minimax_api_base(value: str) -> str:
    base = value.strip().rstrip("/")
    if base == "https://api.minimax.chat":
        return "https://api.minimax.io"
    return base
