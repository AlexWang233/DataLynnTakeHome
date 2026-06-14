from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import shutil
import subprocess

from ..models import AudioAsset, CoursePlan, Slide


VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720


def ensure_ffmpeg_available() -> None:
    _require_tool("ffmpeg")


def refresh_audio_durations(audio_assets: list[AudioAsset]) -> list[AudioAsset]:
    refreshed = []
    for asset in audio_assets:
        duration = probe_media_duration(asset.path)
        refreshed.append(replace(asset, duration_seconds=duration or asset.duration_seconds))
    return refreshed


def compose_final_video(
    course_plan: CoursePlan,
    slide_images: list[Path],
    audio_assets: list[AudioAsset],
    output_dir: Path,
) -> Path:
    if len(course_plan.slides) != len(slide_images) or len(course_plan.slides) != len(audio_assets):
        raise ValueError("slides, slide images, and audio assets must have the same length")
    ffmpeg = _require_tool("ffmpeg")
    output_dir.mkdir(parents=True, exist_ok=True)
    segments_dir = output_dir / "segments"
    segments_dir.mkdir(parents=True, exist_ok=True)

    segment_paths = []
    for slide, image_path, audio_asset in zip(course_plan.slides, slide_images, audio_assets):
        segment_path = segments_dir / f"segment-{slide.slide_number:03d}.mp4"
        _write_segment(ffmpeg, slide, image_path, audio_asset, segment_path)
        segment_paths.append(segment_path)

    list_path = output_dir / "segments.txt"
    list_path.write_text(
        "\n".join(f"file '{path.resolve().as_posix()}'" for path in segment_paths),
        encoding="utf-8",
    )
    final_path = output_dir / "final.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_path),
            "-c",
            "copy",
            str(final_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return final_path


def probe_media_duration(path: Path) -> float | None:
    if path.suffix.lower() == ".json":
        return None
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    try:
        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return round(float(result.stdout.strip()), 3)
    except (subprocess.SubprocessError, ValueError):
        return None


def _write_segment(
    ffmpeg: str,
    slide: Slide,
    image_path: Path,
    audio_asset: AudioAsset,
    output_path: Path,
) -> None:
    duration = max(0.5, audio_asset.duration_seconds)
    filters = _video_filters(slide, duration)
    if audio_asset.path.suffix.lower() == ".json":
        command = [
            ffmpeg,
            "-y",
            "-loop",
            "1",
            "-t",
            f"{duration:.3f}",
            "-i",
            str(image_path),
            "-f",
            "lavfi",
            "-t",
            f"{duration:.3f}",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf",
            filters,
            "-c:v",
            "libx264",
            "-r",
            "30",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-shortest",
            str(output_path),
        ]
    else:
        command = [
            ffmpeg,
            "-y",
            "-loop",
            "1",
            "-i",
            str(image_path),
            "-i",
            str(audio_asset.path),
            "-t",
            f"{duration:.3f}",
            "-vf",
            filters,
            "-c:v",
            "libx264",
            "-r",
            "30",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-shortest",
            str(output_path),
        ]
    subprocess.run(command, check=True, capture_output=True, text=True)


def _video_filters(slide: Slide, duration: float) -> str:
    filters = [
        f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=decrease",
        f"pad={VIDEO_WIDTH}:{VIDEO_HEIGHT}:(ow-iw)/2:(oh-ih)/2",
        "format=yuv420p",
    ]
    for cue in slide.highlight_cues:
        index = _target_index(cue.target)
        if index is None:
            continue
        start = max(0.0, min(duration, cue.start_ratio * duration))
        end = max(start + 0.1, min(duration, cue.end_ratio * duration))
        y = 158 + (index - 1) * 92
        filters.append(
            "drawbox="
            f"x=68:y={y}:w=1040:h=68:"
            "color=0xF97316@0.32:t=4:"
            f"enable='between(t,{start:.3f},{end:.3f})'"
        )
    return ",".join(filters)


def _target_index(target: str) -> int | None:
    if not target.startswith("bullet_"):
        return None
    try:
        return int(target.split("_", 1)[1])
    except ValueError:
        return None


def _require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(
            f"{name} is required for final MP4 composition. Install {name} and ensure it is available on PATH."
        )
    return path
