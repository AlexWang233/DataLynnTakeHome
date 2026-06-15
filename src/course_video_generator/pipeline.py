from __future__ import annotations

from dataclasses import dataclass
import json
import shutil
from pathlib import Path

from .config import Settings
from .ingest.reader import read_course_script
from .layout import TITLE_SLIDE_SECONDS
from .models import CoursePlan, RunReport
from .planning.mock import MockCoursePlanner
from .planning.openai import OpenAiCoursePlanner
from .planning.quality import evaluate_course_plan
from .slides.pptx_renderer import PptxSlideRenderer
from .tts.minimax import MiniMaxTtsProvider
from .tts.mock import MockTtsProvider
from .video.composer import compose_final_video, ensure_ffmpeg_available, refresh_audio_durations
from .video.slide_images import export_slide_images
from .video.subtitles import write_srt


@dataclass(frozen=True)
class GenerateOptions:
    input_path: Path
    output_dir: Path
    provider: str | None = None
    llm_provider: str | None = None
    tts_provider: str | None = None
    output_language: str | None = None
    max_slides: int = 6
    skip_tts: bool = False
    enable_plan_revision: bool | None = None
    stage: str = "all"


@dataclass(frozen=True)
class ResumeMediaOptions:
    run_dir: Path
    output_dir: Path | None = None
    tts_provider: str | None = None


def generate_course_video_assets(options: GenerateOptions) -> RunReport:
    if options.stage not in {"plan", "slides", "all"}:
        raise ValueError("stage must be one of: plan, slides, all")

    settings = Settings.from_environment()
    llm_provider = options.llm_provider or settings.llm_provider
    tts_provider = options.tts_provider or settings.tts_provider
    output_language = options.output_language or settings.output_language
    enable_plan_revision = settings.enable_plan_revision if options.enable_plan_revision is None else options.enable_plan_revision
    if options.provider == "mock":
        llm_provider = "mock"
        tts_provider = "mock"

    output_dir = options.output_dir
    planning_dir = output_dir / "planning"
    ppt_dir = output_dir / "ppt"
    slide_images_dir = output_dir / "slide_images"
    audio_dir = output_dir / "audio"
    subtitles_dir = output_dir / "subtitles"
    video_dir = output_dir / "video"

    for directory in (output_dir, planning_dir):
        directory.mkdir(parents=True, exist_ok=True)

    script_text = read_course_script(options.input_path)
    input_copy = output_dir / f"input{options.input_path.suffix.lower()}"
    shutil.copyfile(options.input_path, input_copy)
    (output_dir / "source.md").write_text(script_text, encoding="utf-8")

    planner = _build_planner(
        llm_provider,
        settings,
        options.max_slides,
        output_language,
        enable_plan_revision,
        planning_dir,
    )
    course_plan = planner.create_plan(script_text)
    course_plan.validate()
    quality_report = evaluate_course_plan(course_plan)
    (planning_dir / "plan_quality_report.json").write_text(
        json.dumps(quality_report.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    course_plan_path = output_dir / "course_plan.json"
    course_plan_path.write_text(
        json.dumps(course_plan.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (planning_dir / "final_course_plan.json").write_text(
        json.dumps(course_plan.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    presentation_path = None
    slide_image_paths: list[Path] = []
    video_path = None
    if options.stage in {"slides", "all"}:
        ppt_dir.mkdir(parents=True, exist_ok=True)
        ppt_renderer = PptxSlideRenderer(ppt_dir)
        presentation_path = ppt_renderer.render(course_plan)

    if options.stage != "all" or options.skip_tts:
        audio_paths = []
        subtitle_path = None
    else:
        ensure_ffmpeg_available()
        audio_dir.mkdir(parents=True, exist_ok=True)
        subtitles_dir.mkdir(parents=True, exist_ok=True)
        tts = _build_tts_provider(tts_provider, settings, audio_dir)
        audio_assets = refresh_audio_durations([tts.generate(slide) for slide in course_plan.slides])
        audio_paths = [asset.path for asset in audio_assets]

        subtitle_path = subtitles_dir / "final.srt"
        write_srt(
            course_plan.slides,
            audio_assets,
            subtitle_path,
            start_offset_seconds=TITLE_SLIDE_SECONDS,
            intro_text=course_plan.course_title,
            intro_duration_seconds=TITLE_SLIDE_SECONDS,
        )
        if presentation_path is None:
            raise RuntimeError("PPTX rendering is required before final MP4 composition")
        slide_image_paths = export_slide_images(presentation_path, course_plan, slide_images_dir)
        video_path = compose_final_video(course_plan, slide_image_paths, audio_assets, video_dir, subtitle_path=subtitle_path)

    report = RunReport(
        output_dir=output_dir,
        course_plan_path=course_plan_path,
        presentation_path=presentation_path,
        slide_image_paths=slide_image_paths,
        audio_paths=audio_paths,
        subtitle_path=subtitle_path,
        video_path=video_path if options.stage == "all" and not options.skip_tts else None,
        provider=f"{llm_provider}+{'skipped' if options.stage != 'all' or options.skip_tts else tts_provider}",
        llm_provider=llm_provider,
        tts_provider="skipped" if options.stage != "all" or options.skip_tts else tts_provider,
    )
    (output_dir / "run_report.json").write_text(
        json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def generate_media_from_existing_assets(options: ResumeMediaOptions) -> RunReport:
    settings = Settings.from_environment()
    run_dir = options.run_dir
    output_dir = options.output_dir or run_dir
    tts_provider = options.tts_provider or settings.tts_provider
    if tts_provider == "skipped":
        raise ValueError("tts_provider must be mock or minimax when resuming media generation")

    course_plan_path = run_dir / "course_plan.json"
    if not course_plan_path.exists():
        raise RuntimeError(f"Existing run folder must contain course_plan.json: {course_plan_path}")
    course_plan = CoursePlan.from_dict(json.loads(course_plan_path.read_text(encoding="utf-8")))
    presentation_path = _find_existing_pptx(run_dir)

    audio_dir = output_dir / "audio"
    subtitles_dir = output_dir / "subtitles"
    slide_images_dir = output_dir / "slide_images"
    video_dir = output_dir / "video"
    for directory in (output_dir, audio_dir, subtitles_dir):
        directory.mkdir(parents=True, exist_ok=True)

    ensure_ffmpeg_available()
    tts = _build_tts_provider(tts_provider, settings, audio_dir)
    audio_assets = refresh_audio_durations([tts.generate(slide) for slide in course_plan.slides])
    audio_paths = [asset.path for asset in audio_assets]

    subtitle_path = subtitles_dir / "final.srt"
    write_srt(
        course_plan.slides,
        audio_assets,
        subtitle_path,
        start_offset_seconds=TITLE_SLIDE_SECONDS,
        intro_text=course_plan.course_title,
        intro_duration_seconds=TITLE_SLIDE_SECONDS,
    )
    slide_image_paths = export_slide_images(presentation_path, course_plan, slide_images_dir)
    video_path = compose_final_video(course_plan, slide_image_paths, audio_assets, video_dir, subtitle_path=subtitle_path)

    report = RunReport(
        output_dir=output_dir,
        course_plan_path=course_plan_path,
        presentation_path=presentation_path,
        slide_image_paths=slide_image_paths,
        audio_paths=audio_paths,
        subtitle_path=subtitle_path,
        video_path=video_path,
        provider=f"existing+{tts_provider}",
        llm_provider="existing",
        tts_provider=tts_provider,
    )
    (output_dir / "run_report.json").write_text(
        json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def _find_existing_pptx(run_dir: Path) -> Path:
    ppt_dir = run_dir / "ppt"
    candidates = sorted(ppt_dir.glob("*.pptx"))
    if not candidates:
        raise RuntimeError(f"Existing run folder must contain a PPTX under {ppt_dir}")
    if len(candidates) > 1:
        names = ", ".join(path.name for path in candidates)
        raise RuntimeError(f"Expected one PPTX under {ppt_dir}, found: {names}")
    return candidates[0]


def _build_planner(
    provider: str,
    settings: Settings,
    max_slides: int,
    output_language: str | None = None,
    enable_plan_revision: bool | None = None,
    planning_dir: Path | None = None,
):
    if provider == "mock":
        return MockCoursePlanner(max_slides=max_slides, output_language=output_language or settings.output_language)
    if provider == "openai":
        return OpenAiCoursePlanner(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            max_slides=max_slides,
            output_language=output_language or settings.output_language,
            enable_revision=settings.enable_plan_revision if enable_plan_revision is None else enable_plan_revision,
            artifact_dir=planning_dir,
            request_timeout=settings.openai_timeout_seconds,
        )
    raise ValueError(f"Unsupported LLM provider: {provider}")


def _build_tts_provider(provider: str, settings: Settings, audio_dir: Path):
    if provider == "mock":
        return MockTtsProvider(audio_dir, voice=settings.default_voice)
    if provider == "minimax":
        return MiniMaxTtsProvider(
            output_dir=audio_dir,
            api_key=settings.minimax_api_key,
            voice=settings.default_voice,
            model=settings.minimax_model,
            api_base=settings.minimax_api_base,
            uid=settings.minimax_uid,
            group_id=settings.minimax_group_id,
            audio_format=settings.minimax_audio_format,
            sample_rate=settings.minimax_sample_rate,
            max_text_chars=settings.minimax_max_text_chars,
        )
    raise ValueError(f"Unsupported TTS provider: {provider}")
