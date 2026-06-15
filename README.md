# AI Course Video Generator

Runnable MVP foundation for an AI-powered course video generation system. The project takes a course script and creates structured course content, an editable PPTX deck, speaker scripts, voiceover audio, subtitles, slide images, a final MP4, and a run report.

## Current Capabilities

- Reads `.md`, `.txt`, or text-based `.pdf` course scripts with layout-aware table/list cleanup.
- Generates a deterministic mock course plan for local development.
- Supports LangChain-managed OpenAI course planning.
- Saves validated structured JSON as `course_plan.json`.
- Generates an editable PowerPoint `.pptx` deck.
- Supports structured visual intents for PPTX rendering, including comparison tables, flows, hierarchies, ecosystems, architecture maps, timelines, rankings, funnels, quadrants, metric cards, and illustration-style takeaway slides.
- Supports richer visual payloads: table columns/rows, metric card value/label/context, quadrant axes, and slide composition guidance.
- Supports richer slide layouts: bullets, key takeaways, process steps, comparisons, rankings, summaries, cards, node maps, funnels, and quadrants.
- Writes an internal `planning/plan_quality_report.json` that flags bullet-heavy plans, repeated visual rhythm, weak titles, and incomplete visual payloads.
- Creates per-slide mock audio manifests with estimated durations.
- Supports MiniMax TTS audio generation.
- Generates an SRT subtitle file.
- Exports a title slide image plus content slide images for video composition, using PowerPoint export when available and a Pillow fallback otherwise.
- Validates audio artifacts and writes per-slide duration probe sidecars before composition.
- Composes a final MP4 with MoviePy/FFmpeg, timed orange highlight overlays, and burned-in subtitles by default.
- Writes a run report with artifact paths and provider settings.

## Requirements

- Python 3.11+
- FFmpeg and FFprobe available on PATH for `--stage all` video composition and audio duration probing.

No paid API keys are required for planning/PPTX smoke tests with `--provider mock`, but a real TTS provider is needed for natural voiceover.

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

For real provider usage, set:

```env
COURSE_VIDEO_LLM_PROVIDER=openai
COURSE_VIDEO_TTS_PROVIDER=minimax
COURSE_VIDEO_OUTPUT_LANGUAGE=zh-CN
COURSE_VIDEO_ENABLE_PLAN_REVISION=true
COURSE_VIDEO_DEFAULT_VOICE=Chinese (Mandarin)_Reliable_Executive

OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4.1-mini
OPENAI_TIMEOUT_SECONDS=120

MINIMAX_API_KEY=your_minimax_key
MINIMAX_UID=your_minimax_uid_optional
MINIMAX_MODEL=speech-2.8-hd
MINIMAX_API_BASE=https://api.minimax.io
MINIMAX_AUDIO_FORMAT=mp3
MINIMAX_SAMPLE_RATE=32000
MINIMAX_MAX_TEXT_CHARS=5000
```

## Usage

Run the sample pipeline:

```powershell
python -m course_video_generator generate --input examples/sample-course-script.md --output outputs/demo --provider mock
```

Run with providers from `.env`:

```powershell
python -m course_video_generator generate --input examples/input.pdf --output outputs/openai-minimax
```

Resume only the media stage from an existing run folder, without calling OpenAI or regenerating PPTX:

```powershell
python -m course_video_generator resume-media --input outputs/openai-minimax --tts-provider minimax
```

The existing folder must contain `course_plan.json` and exactly one `ppt/*.pptx`. This command writes fresh `audio/`, `subtitles/`, `slide_images/`, `video/final.mp4`, and `run_report.json`.

Everything after `source.md` is generated in `COURSE_VIDEO_OUTPUT_LANGUAGE`, Chinese by default. `source.md` remains the normalized source extraction for debugging and traceability.

To test real OpenAI planning and PPTX generation before spending TTS quota:

```powershell
python -m course_video_generator generate --input "examples/Core Departments in Tech Companies.pdf" --output outputs/openai-pptx-check --llm-provider openai --stage slides
```

Inspect `course_plan.json` and the generated PPTX first. Run `--stage all` only after the slides and speaker scripts look good. The full stage preflights FFmpeg before calling TTS, then writes `slide_images/`, `audio/`, `subtitles/final.srt`, and `video/final.mp4`. When audio probing is available, duration sidecars are written beside each audio file so timing can be audited.
For slide quality review, check each slide's `visual.type`, `visual` payload fields, and `composition` in `course_plan.json`; these fields drive non-bullet PPTX layouts. `planning/plan_quality_report.json` summarizes common plan-level quality risks.

By default, OpenAI planning uses an extra critique/revision pass before validation. To save one LLM call during rough experiments, add:

```powershell
--no-plan-revision
```

The revision pass is timeout-bounded. If revision times out or fails, the planner records the error in `planning/planning_report.json` and falls back to the draft plan when the draft validates.

Stage options:

- `--stage plan`: extract source and generate `course_plan.json` only.
- `--stage slides`: generate source, plan, and PPTX without TTS.
- `--stage all`: run the full pipeline. This is the default.

For repeated TTS/video testing after a successful plan/slide run, prefer `resume-media` so OpenAI planning is not called again.

Run with the provided PDF example:

```powershell
python -m course_video_generator generate --input "examples/Core Departments in Tech Companies.pdf" --output outputs/pdf-demo --provider mock
```

The file in `examples/` is only a smoke-test source. The planner is intended to handle general course scripts and instructional source material, not just that topic.

Expected output:

```text
outputs/demo/
  input.md
  source.md
  course_plan.json
  planning/
    draft_course_plan.json
    revised_course_plan.json
    repair_course_plan.json
    final_course_plan.json
    planning_report.json
    plan_quality_report.json
  ppt/
    ai-course-video-generator.pptx
  slide_images/
    title-slide.png
    slide-001.png
  audio/
    slide-001.mock-audio.json or slide-001.mp3
    slide-001.mp3.duration.json
  subtitles/
    final.srt
  video/
    final.mp4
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

The default `mock` provider keeps local development deterministic. Real providers use the same adapter boundaries:

- LLM planner: LangChain `ChatOpenAI` with structured output.
- TTS: MiniMax T2A.
- Video: MoviePy clip composition with FFmpeg encoding, timed highlight overlays, and generated SRT subtitles.

## Known Limitations

- PDF ingestion supports text-based PDFs and preserves simple tables as Markdown. Scanned image PDFs will need an OCR stage.
- MiniMax audio duration is probed with `ffprobe` when available, otherwise the text estimate is used and recorded in the duration metadata.
- PowerPoint slide export is attempted first on Windows. If PowerPoint automation is unavailable, the MP4 path uses a Pillow-rendered static slide fallback.
- Highlight overlay placement is driven by slide visual type when possible, then falls back to bullet regions.

See `backlog.md` for the current implementation roadmap.
