from __future__ import annotations

import json
from pathlib import Path

from ..models import AudioAsset, Slide


MOCK_CHINESE_CHARS_PER_SECOND = 4.2
MOCK_WORDS_PER_SECOND = 2.5
MOCK_MIN_DURATION_SECONDS = 4.0
MOCK_MAX_DURATION_SECONDS = 45.0


class MockTtsProvider:
    def __init__(self, output_dir: Path, voice: str = "zh-CN-course") -> None:
        self.output_dir = output_dir
        self.voice = voice

    def generate(self, slide: Slide) -> AudioAsset:
        duration = estimate_duration_seconds(slide.speaker_script)
        path = self.output_dir / f"slide-{slide.slide_number:03d}.mock-audio.json"
        path.write_text(
            json.dumps(
                {
                    "slide_number": slide.slide_number,
                    "provider": "mock",
                    "voice": self.voice,
                    "duration_seconds": duration,
                    "speaker_script": slide.speaker_script,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return AudioAsset(
            slide_number=slide.slide_number,
            path=path,
            duration_seconds=duration,
            provider="mock",
            voice=self.voice,
        )


def estimate_duration_seconds(text: str) -> float:
    chinese_chars = sum(1 for char in text if "\u4e00" <= char <= "\u9fff")
    other_words = len([part for part in text.split() if part])
    estimated = chinese_chars / MOCK_CHINESE_CHARS_PER_SECOND + other_words / MOCK_WORDS_PER_SECOND
    return round(min(MOCK_MAX_DURATION_SECONDS, max(MOCK_MIN_DURATION_SECONDS, estimated)), 2)
