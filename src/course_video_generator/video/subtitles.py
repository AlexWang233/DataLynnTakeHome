from __future__ import annotations

from pathlib import Path
import re

from ..layout import effective_highlight_cues
from ..models import AudioAsset, Slide


SUBTITLE_MAX_CHARS = 28


def write_srt(
    slides: list[Slide],
    audio_assets: list[AudioAsset],
    path: Path,
    start_offset_seconds: float = 0.0,
    intro_text: str = "",
    intro_duration_seconds: float = 0.0,
) -> None:
    if len(slides) != len(audio_assets):
        raise ValueError("slides and audio_assets must have the same length")

    current = max(0.0, start_offset_seconds)
    blocks = []
    block_index = 1
    if intro_text.strip() and intro_duration_seconds > 0:
        blocks.append(
            f"{block_index}\n"
            f"{_format_srt_time(0.0)} --> {_format_srt_time(intro_duration_seconds)}\n"
            f"{intro_text.strip()}\n"
        )
        block_index += 1
        current = max(current, intro_duration_seconds)

    for slide, audio in zip(slides, audio_assets):
        chunks = _split_subtitle_text(slide.speaker_script)
        slide_start = current
        for window_start, window_end, window_chunks in _subtitle_windows(slide, audio.duration_seconds, chunks):
            chunk_duration = (window_end - window_start) / max(1, len(window_chunks))
            current = slide_start + window_start
            for chunk in window_chunks:
                start = current
                end = min(slide_start + window_end, current + chunk_duration)
                blocks.append(
                    f"{block_index}\n{_format_srt_time(start)} --> {_format_srt_time(end)}\n{chunk}\n"
                )
                block_index += 1
                current = end
        current = slide_start + audio.duration_seconds

    path.write_text("\n".join(blocks), encoding="utf-8")


def _subtitle_windows(slide: Slide, duration_seconds: float, chunks: list[str]) -> list[tuple[float, float, list[str]]]:
    if not chunks:
        return []
    cue_windows = _highlight_cue_windows(slide, duration_seconds)
    groups = _partition_chunks(chunks, len(cue_windows))
    return [
        (start, end, group)
        for (start, end), group in zip(cue_windows, groups)
        if group and end > start
    ]


def _highlight_cue_windows(slide: Slide, duration_seconds: float) -> list[tuple[float, float]]:
    windows = []
    for _index, start_ratio, end_ratio in effective_highlight_cues(slide):
        start = max(0.0, min(duration_seconds, start_ratio * duration_seconds))
        end = max(start + 0.1, min(duration_seconds, end_ratio * duration_seconds))
        windows.append((start, end))
    return windows or [(0.0, duration_seconds)]


def _partition_chunks(chunks: list[str], group_count: int) -> list[list[str]]:
    group_count = max(1, group_count)
    groups: list[list[str]] = []
    start = 0
    for group_index in range(group_count):
        remaining_chunks = len(chunks) - start
        remaining_groups = group_count - group_index
        size = max(1, (remaining_chunks + remaining_groups - 1) // remaining_groups)
        groups.append(chunks[start : start + size])
        start += size
    if start < len(chunks):
        groups[-1].extend(chunks[start:])
    return groups


def _split_subtitle_text(text: str, max_chars: int = SUBTITLE_MAX_CHARS) -> list[str]:
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    sentences = [item.strip() for item in re.split(r"(?<=[。！？!?；;])", cleaned) if item.strip()]
    chunks: list[str] = []
    for sentence in sentences or [cleaned]:
        chunks.extend(_split_sentence_into_phrases(sentence, max_chars))
    return chunks or [cleaned]


def _split_sentence_into_phrases(sentence: str, max_chars: int) -> list[str]:
    phrases: list[str] = []
    current = ""
    for part in _phrase_parts(sentence):
        candidate = f"{current}{part}"
        if current and len(candidate) > max_chars:
            phrases.extend(_force_split_phrase(current, max_chars))
            current = part
        else:
            current = candidate
    if current:
        phrases.extend(_force_split_phrase(current, max_chars))
    return [phrase for phrase in phrases if phrase]


def _phrase_parts(text: str) -> list[str]:
    parts = [part.strip() for part in re.findall(r"[^，,、：:；;。！？!?]+[，,、：:；;。！？!?]?", text) if part.strip()]
    return parts or [text]


def _force_split_phrase(text: str, max_chars: int) -> list[str]:
    chunks = []
    phrase = text.strip()
    while len(phrase) > max_chars:
        split_at = _subtitle_split_index(phrase, max_chars)
        chunks.append(phrase[:split_at].strip())
        phrase = phrase[split_at:].strip()
    if phrase:
        chunks.append(phrase)
    return chunks


def _subtitle_split_index(text: str, max_chars: int) -> int:
    window = text[: max_chars + 1]
    for separator in ("，", "、", ",", " "):
        index = window.rfind(separator)
        if max_chars // 2 <= index <= max_chars:
            return index + 1
    return max_chars


def _format_srt_time(seconds: float) -> str:
    milliseconds = int(round(seconds * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
