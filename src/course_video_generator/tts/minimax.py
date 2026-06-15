from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..http_client import post_json
from ..models import AudioAsset, Slide
from .mock import estimate_duration_seconds


class MiniMaxTtsProvider:
    def __init__(
        self,
        output_dir: Path,
        api_key: str,
        group_id: str,
        voice: str,
        model: str,
        api_base: str,
        audio_format: str = "mp3",
        sample_rate: int = 32000,
        max_text_chars: int = 5000,
    ) -> None:
        if not api_key:
            raise ValueError("MINIMAX_API_KEY is required when COURSE_VIDEO_TTS_PROVIDER=minimax")
        if not group_id:
            raise ValueError("MINIMAX_GROUP_ID is required when COURSE_VIDEO_TTS_PROVIDER=minimax")
        self.output_dir = output_dir
        self.api_key = api_key
        self.group_id = group_id
        self.voice = voice
        self.model = model
        self.api_base = api_base.rstrip("/")
        self.audio_format = audio_format
        self.sample_rate = sample_rate
        self.max_text_chars = max_text_chars

    def generate(self, slide: Slide) -> AudioAsset:
        text = slide.speaker_script.strip()
        if len(text) > self.max_text_chars:
            raise ValueError(
                f"Slide {slide.slide_number} speaker_script is {len(text)} characters, "
                f"exceeding the MiniMax per-slide limit of {self.max_text_chars}. "
                "Shorten this slide narration or split the slide before calling TTS."
            )
        payload = {
            "model": self.model,
            "text": text,
            "stream": False,
            "voice_setting": {
                "voice_id": self.voice,
                "speed": 1.0,
                "vol": 1.0,
                "pitch": 0,
            },
            "audio_setting": {
                "sample_rate": self.sample_rate,
                "bitrate": 128000,
                "format": self.audio_format,
                "channel": 1,
            },
        }
        response = post_json(
            f"{self.api_base}/v1/t2a_v2?GroupId={self.group_id}",
            payload,
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
        audio_bytes = _extract_audio_bytes(response)
        path = self.output_dir / f"slide-{slide.slide_number:03d}.{self.audio_format}"
        path.write_bytes(audio_bytes)

        metadata_path = self.output_dir / f"slide-{slide.slide_number:03d}.minimax.json"
        metadata_path.write_text(
            json.dumps(
                {
                    "slide_number": slide.slide_number,
                    "provider": "minimax",
                    "voice": self.voice,
                    "model": self.model,
                    "text_characters": len(text),
                    "max_text_characters": self.max_text_chars,
                    "duration_seconds_estimate": estimate_duration_seconds(text),
                    "trace_id": response.get("trace_id"),
                    "base_resp": response.get("base_resp"),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        return AudioAsset(
            slide_number=slide.slide_number,
            path=path,
            duration_seconds=estimate_duration_seconds(text),
            provider="minimax",
            voice=self.voice,
        )


def _extract_audio_bytes(response: dict[str, Any]) -> bytes:
    audio = response.get("data", {}).get("audio")
    if not audio:
        raise RuntimeError(f"MiniMax response did not include data.audio: {response}")
    try:
        return bytes.fromhex(audio)
    except ValueError:
        import base64

        return base64.b64decode(audio)
