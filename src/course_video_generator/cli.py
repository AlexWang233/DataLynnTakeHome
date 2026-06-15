from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import GenerateOptions, ResumeMediaOptions, generate_course_video_assets, generate_media_from_existing_assets


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="course-video-generator",
        description="Generate course video assets from a teaching script.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="Run the generation pipeline.")
    generate.add_argument("--input", required=True, type=Path, help="Path to a .md or .txt course script.")
    generate.add_argument("--output", required=True, type=Path, help="Output run directory.")
    generate.add_argument(
        "--provider",
        default=None,
        choices=["mock"],
        help="Compatibility shortcut. Use mock for both LLM and TTS providers.",
    )
    generate.add_argument(
        "--llm-provider",
        default=None,
        choices=["mock", "openai"],
        help="Planner provider. Defaults to COURSE_VIDEO_LLM_PROVIDER.",
    )
    generate.add_argument(
        "--tts-provider",
        default=None,
        choices=["mock", "minimax"],
        help="TTS provider. Defaults to COURSE_VIDEO_TTS_PROVIDER.",
    )
    generate.add_argument(
        "--max-slides",
        default=6,
        type=int,
        help="Maximum slides for the mock planner.",
    )
    generate.add_argument(
        "--output-language",
        default=None,
        help="Language for generated course_plan, PPTX, subtitles, and TTS after source.md. Defaults to COURSE_VIDEO_OUTPUT_LANGUAGE or zh-CN.",
    )
    generate.add_argument(
        "--skip-tts",
        action="store_true",
        help="Generate source, course_plan, and PPTX without audio/subtitles.",
    )
    generate.add_argument(
        "--stage",
        default="all",
        choices=["plan", "slides", "all"],
        help="Run only planning, planning plus slides, or the full pipeline. Defaults to all.",
    )
    generate.add_argument(
        "--no-plan-revision",
        action="store_true",
        help="Disable the LLM critique/revision pass after the initial course plan.",
    )

    resume_media = subparsers.add_parser(
        "resume-media",
        help="Run TTS, subtitles, slide image export, and MP4 composition from an existing run folder.",
    )
    resume_media.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Existing run directory containing course_plan.json and ppt/*.pptx.",
    )
    resume_media.add_argument(
        "--output",
        default=None,
        type=Path,
        help="Directory for generated media artifacts. Defaults to --input.",
    )
    resume_media.add_argument(
        "--tts-provider",
        default=None,
        choices=["mock", "minimax"],
        help="TTS provider. Defaults to COURSE_VIDEO_TTS_PROVIDER.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "generate":
        options = GenerateOptions(
            input_path=args.input,
            output_dir=args.output,
            provider=args.provider,
            llm_provider=args.llm_provider,
            tts_provider=args.tts_provider,
            output_language=args.output_language,
            max_slides=args.max_slides,
            skip_tts=args.skip_tts,
            enable_plan_revision=not args.no_plan_revision,
            stage=args.stage,
        )
        try:
            report = generate_course_video_assets(options)
        except Exception as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
        print(f"Generated course assets in: {report.output_dir}")
        print(f"Course plan: {report.course_plan_path}")
        print(f"PPTX: {report.presentation_path or 'skipped'}")
        print(f"Subtitles: {report.subtitle_path or 'skipped'}")
        print(f"Video: {report.video_path or 'skipped'}")
        return 0

    if args.command == "resume-media":
        options = ResumeMediaOptions(
            run_dir=args.input,
            output_dir=args.output,
            tts_provider=args.tts_provider,
        )
        try:
            report = generate_media_from_existing_assets(options)
        except Exception as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
        print(f"Generated media assets in: {report.output_dir}")
        print(f"Course plan: {report.course_plan_path}")
        print(f"PPTX: {report.presentation_path}")
        print(f"Subtitles: {report.subtitle_path}")
        print(f"Video: {report.video_path}")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
