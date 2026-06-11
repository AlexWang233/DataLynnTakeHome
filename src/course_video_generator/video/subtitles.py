from __future__ import annotations

from pathlib import Path

from ..models import AudioAsset, Slide


def write_srt(slides: list[Slide], audio_assets: list[AudioAsset], path: Path) -> None:
    if len(slides) != len(audio_assets):
        raise ValueError("slides and audio_assets must have the same length")

    current = 0.0
    blocks = []
    for index, (slide, audio) in enumerate(zip(slides, audio_assets), start=1):
        start = current
        end = current + audio.duration_seconds
        blocks.append(
            f"{index}\n{_format_srt_time(start)} --> {_format_srt_time(end)}\n{slide.speaker_script}\n"
        )
        current = end

    path.write_text("\n".join(blocks), encoding="utf-8")


def _format_srt_time(seconds: float) -> str:
    milliseconds = int(round(seconds * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
