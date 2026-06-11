# AI Course Video Generator

Runnable MVP foundation for an AI-powered course video generation system. The project takes a Chinese teaching script and creates structured course content, PPT-style slide pages, speaker scripts, mock voiceover metadata, subtitles, and a run report. Real LLM, TTS, PNG export, and MP4 composition are planned behind the same module boundaries.

## Current Capabilities

- Reads `.md` or `.txt` course scripts.
- Generates a deterministic mock course plan for local development.
- Saves validated structured JSON as `course_plan.json`.
- Renders inspectable HTML and SVG slide pages.
- Creates per-slide mock audio manifests with estimated durations.
- Generates an SRT subtitle file.
- Writes a run report with artifact paths and provider settings.

## Requirements

- Python 3.11+
- No paid API keys are required for the current mock pipeline.

FFmpeg and real TTS/LLM API keys will be required once the final MP4 composition stage is implemented.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Optional configuration:

```powershell
Copy-Item .env.example .env
```

## Usage

Run the sample pipeline:

```powershell
python -m course_video_generator generate --input examples/sample-course-script.md --output outputs/demo --provider mock
```

Expected output:

```text
outputs/demo/
  input.md
  course_plan.json
  slides/
    slide-001.html
    slide-001.svg
  audio/
    slide-001.mock-audio.json
  subtitles/
    final.srt
  run_report.json
```

## Development

Run tests:

```powershell
python -m unittest discover -s tests
```

The project is intentionally stage-oriented:

- `ingest`: script loading and normalization
- `planning`: course plan generation
- `slides`: slide rendering
- `tts`: narration audio generation
- `video`: subtitles and final video composition
- `cli`: orchestration

## Provider Plan

The default `mock` provider keeps local development deterministic. Future real providers should use the existing adapter boundaries:

- LLM planner: OpenAI-compatible chat completions or another structured-output LLM.
- TTS: OpenAI TTS, MiniMax, Gemini TTS, or another Chinese voice provider.
- Video: FFmpeg-based composition with timed highlight overlays and optional subtitles.

## Known Limitations

- The current pipeline does not call a real LLM.
- The current pipeline does not synthesize real audio.
- Slides are exported as HTML and SVG, not PNG yet.
- Final MP4 composition is stubbed for the next milestone.

See `backlog.md` for the current implementation roadmap.
