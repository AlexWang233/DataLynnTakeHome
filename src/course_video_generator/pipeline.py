from __future__ import annotations

from dataclasses import dataclass
import json
import shutil
from pathlib import Path

from .config import Settings
from .ingest.reader import read_course_script
from .models import RunReport
from .planning.mock import MockCoursePlanner
from .slides.renderer import HtmlSvgSlideRenderer
from .tts.mock import MockTtsProvider
from .video.subtitles import write_srt


@dataclass(frozen=True)
class GenerateOptions:
    input_path: Path
    output_dir: Path
    provider: str = "mock"
    max_slides: int = 6


def generate_course_video_assets(options: GenerateOptions) -> RunReport:
    if options.provider != "mock":
        raise ValueError("Only the mock provider is implemented in the current skeleton.")

    settings = Settings.from_environment()
    output_dir = options.output_dir
    slides_dir = output_dir / "slides"
    audio_dir = output_dir / "audio"
    subtitles_dir = output_dir / "subtitles"

    for directory in (output_dir, slides_dir, audio_dir, subtitles_dir):
        directory.mkdir(parents=True, exist_ok=True)

    script_text = read_course_script(options.input_path)
    input_copy = output_dir / f"input{options.input_path.suffix.lower()}"
    shutil.copyfile(options.input_path, input_copy)

    planner = MockCoursePlanner(max_slides=options.max_slides)
    course_plan = planner.create_plan(script_text)
    course_plan.validate()

    course_plan_path = output_dir / "course_plan.json"
    course_plan_path.write_text(
        json.dumps(course_plan.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    renderer = HtmlSvgSlideRenderer(slides_dir)
    slide_paths = renderer.render(course_plan)

    tts = MockTtsProvider(audio_dir, voice=settings.default_voice)
    audio_assets = [tts.generate(slide) for slide in course_plan.slides]
    audio_paths = [asset.path for asset in audio_assets]

    subtitle_path = subtitles_dir / "final.srt"
    write_srt(course_plan.slides, audio_assets, subtitle_path)

    report = RunReport(
        output_dir=output_dir,
        course_plan_path=course_plan_path,
        slide_paths=slide_paths,
        audio_paths=audio_paths,
        subtitle_path=subtitle_path,
        provider=options.provider,
    )
    (output_dir / "run_report.json").write_text(
        json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report
