from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from moviepy import AudioArrayClip, AudioFileClip, ColorClip, CompositeVideoClip, ImageClip, TextClip, concatenate_videoclips
from PIL import Image, ImageDraw

from ..layout import (
    AUDIO_FPS,
    FFMPEG_CONCAT_LIST_NAME,
    FFMPEG_FAST_PRESET,
    FFMPEG_FINAL_PRESET,
    FFMPEG_INTERMEDIATE_NAME,
    FFMPEG_SEGMENT_DIR_NAME,
    FFMPEG_SUBTITLE_ASS_NAME,
    FPS,
    HIGHLIGHT_FILL_ALPHA,
    HIGHLIGHT_OUTLINE_ALPHA,
    HIGHLIGHT_OUTLINE_INSET_PX,
    HIGHLIGHT_OUTLINE_WIDTH_PX,
    HIGHLIGHT_RGB,
    MIN_MEDIA_DURATION_SECONDS,
    MIN_TIMED_CUE_SECONDS,
    SUBTITLE_BG_OPACITY,
    SUBTITLE_BG_RGB,
    SUBTITLE_ASS_FONT,
    SUBTITLE_ASS_MARGIN_V,
    SUBTITLE_BOX_BOTTOM_MARGIN_PX,
    SUBTITLE_BOX_HEIGHT_PX,
    SUBTITLE_BOX_WIDTH_PX,
    SUBTITLE_FONT_SIZE,
    SUBTITLE_TEXT_BOTTOM_MARGIN_PX,
    SUBTITLE_TEXT_HEIGHT_PX,
    SUBTITLE_TEXT_WIDTH_PX,
    TITLE_SLIDE_SECONDS,
    VIDEO_HEIGHT_PX,
    VIDEO_THREADS,
    VIDEO_WIDTH_PX,
    effective_highlight_cues,
    highlight_box_for_slide,
    should_draw_highlight_overlay,
)
from ..models import AudioAsset, CoursePlan, Slide


def ensure_ffmpeg_available() -> None:
    _require_tool("ffmpeg")


def refresh_audio_durations(audio_assets: list[AudioAsset]) -> list[AudioAsset]:
    refreshed = []
    for asset in audio_assets:
        _validate_audio_asset(asset)
        duration = probe_media_duration(asset.path)
        final_duration = duration or asset.duration_seconds
        _write_duration_probe_metadata(asset, duration, final_duration)
        refreshed.append(replace(asset, duration_seconds=final_duration))
    return refreshed


def compose_final_video(
    course_plan: CoursePlan,
    slide_images: list[Path],
    audio_assets: list[AudioAsset],
    output_dir: Path,
    subtitle_path: Path | None = None,
    burn_subtitles: bool = True,
) -> Path:
    slide_images = _ordered_slide_images(course_plan, slide_images)
    has_title_image = len(slide_images) == len(course_plan.slides) + 1
    if len(audio_assets) != len(course_plan.slides) or len(slide_images) not in {
        len(course_plan.slides),
        len(course_plan.slides) + 1,
    }:
        raise ValueError("audio assets must match slides; slide images must include content slides plus optional title slide")
    _require_tool("ffmpeg")
    output_dir.mkdir(parents=True, exist_ok=True)
    final_path = output_dir / "final.mp4"
    if subtitle_path and burn_subtitles and not subtitle_path.exists():
        raise RuntimeError(f"Subtitle file does not exist: {subtitle_path}")

    return _compose_with_ffmpeg(
        course_plan=course_plan,
        slide_images=slide_images,
        audio_assets=audio_assets,
        output_dir=output_dir,
        final_path=final_path,
        subtitle_path=subtitle_path if burn_subtitles else None,
    )


def _ordered_slide_images(course_plan: CoursePlan, slide_images: list[Path]) -> list[Path]:
    expected_content_names = {f"slide-{slide.slide_number:03d}.png" for slide in course_plan.slides}
    images_by_name = {path.name.lower(): path for path in slide_images}
    content_images = [images_by_name.get(name) for name in sorted(expected_content_names)]
    if all(content_images):
        title_image = images_by_name.get("title-slide.png")
        ordered = [*([title_image] if title_image else []), *content_images]
        if len(ordered) == len(slide_images):
            return ordered
    return slide_images


def _compose_with_ffmpeg(
    course_plan: CoursePlan,
    slide_images: list[Path],
    audio_assets: list[AudioAsset],
    output_dir: Path,
    final_path: Path,
    subtitle_path: Path | None,
) -> Path:
    ffmpeg = _require_tool("ffmpeg")
    segment_dir = output_dir / FFMPEG_SEGMENT_DIR_NAME
    if segment_dir.exists():
        shutil.rmtree(segment_dir)
    segment_dir.mkdir(parents=True, exist_ok=True)

    has_title_image = len(slide_images) == len(course_plan.slides) + 1
    content_images = slide_images[1:] if has_title_image else slide_images
    segment_paths = []
    if has_title_image:
        title_segment = segment_dir / "segment-000.mp4"
        _run_ffmpeg(
            _segment_command(
                ffmpeg=ffmpeg,
                image_path=slide_images[0],
                output_path=title_segment,
                duration=TITLE_SLIDE_SECONDS,
                audio_asset=None,
                draw_filters=[],
            )
        )
        segment_paths.append(title_segment)

    for index, (slide, image_path, audio_asset) in enumerate(zip(course_plan.slides, content_images, audio_assets), start=1):
        duration = max(MIN_MEDIA_DURATION_SECONDS, audio_asset.duration_seconds)
        segment_path = segment_dir / f"segment-{index:03d}.mp4"
        _run_ffmpeg(
            _segment_command(
                ffmpeg=ffmpeg,
                image_path=image_path,
                output_path=segment_path,
                duration=duration,
                audio_asset=audio_asset,
                draw_filters=_highlight_draw_filters(slide, duration),
            )
        )
        segment_paths.append(segment_path)

    concat_list = segment_dir / FFMPEG_CONCAT_LIST_NAME
    concat_list.write_text(
        "".join(f"file '{_concat_path(path)}'\n" for path in segment_paths),
        encoding="utf-8",
    )
    combined_path = segment_dir / FFMPEG_INTERMEDIATE_NAME
    _run_ffmpeg(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(combined_path),
        ]
    )

    if subtitle_path:
        ass_path = segment_dir / FFMPEG_SUBTITLE_ASS_NAME
        _write_ass_subtitles(_read_srt_entries(subtitle_path), ass_path)
        subtitle_filter = ",".join([_subtitle_band_filter(), f"ass='{_filter_path(ass_path)}'"])
        _run_ffmpeg(
            [
                ffmpeg,
                "-y",
                "-i",
                str(combined_path),
                "-vf",
                subtitle_filter,
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-c:v",
                "libx264",
                "-preset",
                FFMPEG_FINAL_PRESET,
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                str(final_path),
            ]
        )
    else:
        shutil.copyfile(combined_path, final_path)
    return final_path


def _segment_command(
    ffmpeg: str,
    image_path: Path,
    output_path: Path,
    duration: float,
    audio_asset: AudioAsset | None,
    draw_filters: list[str],
) -> list[str]:
    video_filter = ",".join(["scale=1280:720", *draw_filters, "format=yuv420p"])
    command = [
        ffmpeg,
        "-y",
        "-loop",
        "1",
        "-t",
        _ffmpeg_time(duration),
        "-i",
        str(image_path),
    ]
    if audio_asset is None or audio_asset.path.suffix.lower() == ".json":
        command.extend(["-f", "lavfi", "-t", _ffmpeg_time(duration), "-i", f"anullsrc=r={AUDIO_FPS}:cl=stereo"])
    else:
        command.extend(["-i", str(audio_asset.path)])
    command.extend(
        [
            "-vf",
            video_filter,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-preset",
            FFMPEG_FAST_PRESET,
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ar",
            str(AUDIO_FPS),
            "-ac",
            "2",
            "-t",
            _ffmpeg_time(duration),
            "-shortest",
            str(output_path),
        ]
    )
    return command


def _highlight_draw_filters(slide: Slide, duration: float) -> list[str]:
    if not should_draw_highlight_overlay(slide):
        return []
    filters = []
    fill_alpha = round(HIGHLIGHT_FILL_ALPHA / 255, 3)
    outline_alpha = round(HIGHLIGHT_OUTLINE_ALPHA / 255, 3)
    for index, start_ratio, end_ratio in effective_highlight_cues(slide):
        x, y, width, height = highlight_box_for_slide(slide, index)
        start = max(0.0, min(duration, start_ratio * duration))
        end = max(start + MIN_TIMED_CUE_SECONDS, min(duration, end_ratio * duration))
        window = f"between(t\\,{_ffmpeg_time(start)}\\,{_ffmpeg_time(end)})"
        filters.append(
            f"drawbox=x={x}:y={y}:w={width}:h={height}:color=0xF97316@{fill_alpha}:t=fill:enable='{window}'"
        )
        inset = HIGHLIGHT_OUTLINE_INSET_PX
        filters.append(
            "drawbox="
            f"x={x + inset}:y={y + inset}:w={max(1, width - inset * 2)}:h={max(1, height - inset * 2)}:"
            f"color=0xF97316@{outline_alpha}:t={HIGHLIGHT_OUTLINE_WIDTH_PX}:enable='{window}'"
        )
    return filters


def _write_ass_subtitles(entries: list[tuple[float, float, str]], path: Path) -> None:
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {VIDEO_WIDTH_PX}",
        f"PlayResY: {VIDEO_HEIGHT_PX}",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,"
        f"{SUBTITLE_ASS_FONT},{SUBTITLE_FONT_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,"
        f"0,0,0,0,100,100,0,0,1,0,0,2,80,80,{SUBTITLE_ASS_MARGIN_V},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for start, end, text in entries:
        lines.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Default,,0,0,0,,{_ass_text(text)}")
    path.write_text("\n".join(lines), encoding="utf-8")


def _run_ffmpeg(command: list[str]) -> None:
    subprocess.run(command, check=True, capture_output=True, text=True)


def _subtitle_band_filter() -> str:
    x = (VIDEO_WIDTH_PX - SUBTITLE_BOX_WIDTH_PX) // 2
    y = VIDEO_HEIGHT_PX - SUBTITLE_BOX_HEIGHT_PX - SUBTITLE_BOX_BOTTOM_MARGIN_PX
    alpha = round(SUBTITLE_BG_OPACITY, 3)
    color = f"0x{SUBTITLE_BG_RGB[0]:02X}{SUBTITLE_BG_RGB[1]:02X}{SUBTITLE_BG_RGB[2]:02X}@{alpha}"
    return f"drawbox=x={x}:y={y}:w={SUBTITLE_BOX_WIDTH_PX}:h={SUBTITLE_BOX_HEIGHT_PX}:color={color}:t=fill"


def _ffmpeg_time(seconds: float) -> str:
    return f"{seconds:.3f}"


def _ass_time(seconds: float) -> str:
    centiseconds = int(round(seconds * 100))
    hours, remainder = divmod(centiseconds, 360000)
    minutes, remainder = divmod(remainder, 6000)
    secs, centis = divmod(remainder, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def _ass_text(text: str) -> str:
    return text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}").replace("\n", r"\N")


def _concat_path(path: Path) -> str:
    return str(path.resolve()).replace("\\", "/").replace("'", "'\\''")


def _filter_path(path: Path) -> str:
    return str(path.resolve()).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def _compose_with_moviepy(
    course_plan: CoursePlan,
    slide_images: list[Path],
    audio_assets: list[AudioAsset],
    output_dir: Path,
    final_path: Path,
    subtitle_path: Path | None,
    burn_subtitles: bool,
) -> Path:
    has_title_image = len(slide_images) == len(course_plan.slides) + 1
    subtitle_entries = _read_srt_entries(subtitle_path) if subtitle_path and burn_subtitles else []
    clips = []
    offset = 0.0
    try:
        if has_title_image:
            clips.append(_build_title_clip(slide_images[0], subtitle_entries, course_plan.course_title))
            content_images = slide_images[1:]
            offset = TITLE_SLIDE_SECONDS
        else:
            content_images = slide_images
        for slide, image_path, audio_asset in zip(course_plan.slides, content_images, audio_assets):
            clip = _build_slide_clip(slide, image_path, audio_asset, subtitle_entries, offset)
            clips.append(clip)
            offset += clip.duration or max(MIN_MEDIA_DURATION_SECONDS, audio_asset.duration_seconds)

        final_clip = concatenate_videoclips(clips, method="compose")
        final_clip.write_videofile(
            str(final_path),
            fps=FPS,
            codec="libx264",
            audio_codec="aac",
            audio_fps=AUDIO_FPS,
            preset="medium",
            threads=VIDEO_THREADS,
            logger=None,
            pixel_format="yuv420p",
        )
        final_clip.close()
    finally:
        for clip in clips:
            clip.close()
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


def _build_slide_clip(
    slide: Slide,
    image_path: Path,
    audio_asset: AudioAsset,
    subtitle_entries: list[tuple[float, float, str]],
    slide_offset: float,
):
    _validate_slide_image(image_path)
    duration = max(MIN_MEDIA_DURATION_SECONDS, audio_asset.duration_seconds)
    base = ImageClip(str(image_path)).resized((VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX)).with_duration(duration)
    layers = [base]
    if should_draw_highlight_overlay(slide):
        for index, start_ratio, end_ratio in effective_highlight_cues(slide):
            start = max(0.0, min(duration, start_ratio * duration))
            end = max(start + MIN_TIMED_CUE_SECONDS, min(duration, end_ratio * duration))
            layers.append(_highlight_clip(highlight_box_for_slide(slide, index), start, end))

    for start, end, text in _subtitle_overlaps(subtitle_entries, slide_offset, duration):
        layers.append(_subtitle_clip(text, start, end))

    clip = CompositeVideoClip(layers, size=(VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX)).with_duration(duration)
    return clip.with_audio(_audio_clip(audio_asset, duration))


def _build_title_clip(
    image_path: Path,
    subtitle_entries: list[tuple[float, float, str]] | None = None,
    fallback_text: str = "",
):
    _validate_slide_image(image_path)
    base = ImageClip(str(image_path)).resized((VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX)).with_duration(TITLE_SLIDE_SECONDS)
    layers = [base]
    title_subtitles = _subtitle_overlaps(subtitle_entries or [], 0.0, TITLE_SLIDE_SECONDS)
    if not title_subtitles and fallback_text.strip():
        title_subtitles = [(0.0, TITLE_SLIDE_SECONDS, fallback_text.strip())]
    for start, end, text in title_subtitles:
        layers.append(_subtitle_clip(text, start, end))
    clip = CompositeVideoClip(layers, size=(VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX)).with_duration(TITLE_SLIDE_SECONDS)
    return clip.with_audio(_silent_audio_clip(TITLE_SLIDE_SECONDS))


def _validate_slide_image(path: Path) -> None:
    if not path.exists():
        raise RuntimeError(f"Slide image does not exist: {path}")
    if path.stat().st_size <= 0:
        raise RuntimeError(f"Slide image is empty: {path}")


def _validate_audio_asset(asset: AudioAsset) -> None:
    if asset.path.suffix.lower() == ".json":
        if not asset.path.exists():
            raise RuntimeError(f"Mock audio manifest does not exist: {asset.path}")
        return
    if not asset.path.exists():
        raise RuntimeError(f"Audio file does not exist: {asset.path}")
    if asset.path.stat().st_size <= 0:
        raise RuntimeError(f"Audio file is empty: {asset.path}")


def _write_duration_probe_metadata(asset: AudioAsset, probed_duration: float | None, final_duration: float) -> None:
    metadata_path = asset.path.with_suffix(f"{asset.path.suffix}.duration.json")
    metadata_path.write_text(
        json.dumps(
            {
                "slide_number": asset.slide_number,
                "audio_path": str(asset.path),
                "provider": asset.provider,
                "estimated_duration_seconds": asset.duration_seconds,
                "probed_duration_seconds": probed_duration,
                "final_duration_seconds": final_duration,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _audio_clip(asset: AudioAsset, duration: float):
    if asset.path.suffix.lower() == ".json":
        return _silent_audio_clip(duration)
    return AudioFileClip(str(asset.path)).with_duration(duration)


def _silent_audio_clip(duration: float):
    samples = np.zeros((max(1, int(duration * AUDIO_FPS)), 2), dtype=np.float32)
    return AudioArrayClip(samples, fps=AUDIO_FPS).with_duration(duration)


def _highlight_clip(box: tuple[int, int, int, int], start: float, end: float) -> ImageClip:
    x, y, width, height = box
    image = Image.new("RGBA", (width, height), (*HIGHLIGHT_RGB, HIGHLIGHT_FILL_ALPHA))
    draw = ImageDraw.Draw(image)
    inset = HIGHLIGHT_OUTLINE_INSET_PX
    draw.rectangle(
        (inset, inset, width - inset * 2, height - inset * 2),
        outline=(*HIGHLIGHT_RGB, HIGHLIGHT_OUTLINE_ALPHA),
        width=HIGHLIGHT_OUTLINE_WIDTH_PX,
    )
    return ImageClip(np.array(image)).with_start(start).with_duration(end - start).with_position((x, y))


def _subtitle_clip(text: str, start: float, end: float):
    background = (
        ColorClip(size=(SUBTITLE_BOX_WIDTH_PX, SUBTITLE_BOX_HEIGHT_PX), color=SUBTITLE_BG_RGB)
        .with_opacity(SUBTITLE_BG_OPACITY)
        .with_duration(end - start)
        .with_position(("center", VIDEO_HEIGHT_PX - SUBTITLE_BOX_HEIGHT_PX - SUBTITLE_BOX_BOTTOM_MARGIN_PX))
    )
    caption = (
        TextClip(
            text=text,
            font=_subtitle_font_path(),
            font_size=SUBTITLE_FONT_SIZE,
            size=(SUBTITLE_TEXT_WIDTH_PX, SUBTITLE_TEXT_HEIGHT_PX),
            method="caption",
            color="white",
            text_align="center",
            horizontal_align="center",
            vertical_align="center",
            duration=end - start,
        )
        .with_position(("center", VIDEO_HEIGHT_PX - SUBTITLE_TEXT_HEIGHT_PX - SUBTITLE_TEXT_BOTTOM_MARGIN_PX))
    )
    return CompositeVideoClip([background, caption], size=(VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX)).with_start(start).with_duration(end - start)


def _read_srt_entries(path: Path | None) -> list[tuple[float, float, str]]:
    if path is None:
        return []
    blocks = path.read_text(encoding="utf-8").replace("\r\n", "\n").strip().split("\n\n")
    entries = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        start_text, end_text = [part.strip() for part in lines[1].split("-->", 1)]
        entries.append((_parse_srt_timestamp(start_text), _parse_srt_timestamp(end_text), "\n".join(lines[2:])))
    return entries


def _subtitle_overlaps(
    entries: list[tuple[float, float, str]], slide_offset: float, slide_duration: float
) -> list[tuple[float, float, str]]:
    overlaps = []
    slide_end = slide_offset + slide_duration
    for start, end, text in entries:
        if end <= slide_offset or start >= slide_end:
            continue
        overlaps.append((max(0.0, start - slide_offset), min(slide_duration, end - slide_offset), text))
    return overlaps


def _parse_srt_timestamp(value: str) -> float:
    hours_text, minutes_text, rest = value.split(":", 2)
    seconds_text, millis_text = rest.split(",", 1)
    return (
        int(hours_text) * 3600
        + int(minutes_text) * 60
        + int(seconds_text)
        + int(millis_text[:3].ljust(3, "0")) / 1000
    )


def _subtitle_font_path() -> str:
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/msyh.ttf"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return "Arial"


def _require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(
            f"{name} is required for final MP4 composition. Install {name} and ensure it is available on PATH."
        )
    return path
