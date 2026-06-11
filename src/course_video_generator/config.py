from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    llm_provider: str = "mock"
    tts_provider: str = "mock"
    default_voice: str = "zh-CN-course"

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            llm_provider=os.getenv("COURSE_VIDEO_LLM_PROVIDER", "mock"),
            tts_provider=os.getenv("COURSE_VIDEO_TTS_PROVIDER", "mock"),
            default_voice=os.getenv("COURSE_VIDEO_DEFAULT_VOICE", "zh-CN-course"),
        )
