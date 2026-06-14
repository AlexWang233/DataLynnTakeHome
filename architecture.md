# Architecture

## System Goal

Build a runnable MVP that converts a complete Chinese course teaching script into a course explanation video. The system should automatically produce structured slide content, speaker scripts, slide visuals with attention guidance, AI voiceover, optional subtitles, and a final MP4.

## MVP Workflow

```text
course script
  -> script ingestion
  -> normalized source.md in source language
  -> LLM course planner
  -> localized slide/narration JSON
  -> PPTX slide renderer
  -> TTS generation
  -> title/content slide image export
  -> video composition
  -> final MP4 and artifacts
```

## Proposed Stack

- Language: Python 3.11+
- CLI/runtime: Typer or Click for a simple command-line MVP
- Data validation: typed Python models for the course plan, slides, narration, and render instructions, with Pydantic still available as a future hardening step
- LLM workflow: LangChain-managed planning chain, with `mock` and `openai` providers implemented
- Slide generation: editable PPTX deck as the primary deliverable
- Visual structure: each planned slide can declare a renderer-facing `visual.type` such as comparison table, process flow, hierarchy, ecosystem, architecture map, timeline, ranking, funnel, quadrant, metric cards, or illustration
- Composition guidance: each slide can declare whether the visual, text, split layout, or full-canvas diagram should dominate
- Visual guidance: per-slide highlight metadata rendered as orange boxes or focus regions during video composition
- TTS: provider adapter interface, with `mock` and `minimax` implemented
- Video: MoviePy for clip composition backed by FFmpeg encoding; title/content slide PNGs are exported from PPTX when possible, with a direct Pillow fallback
- Subtitles: generated SRT from speaker scripts and audio durations, burned into the final MP4 by default
- Configuration: `.env` plus typed application settings
- Output language: `COURSE_VIDEO_OUTPUT_LANGUAGE`, default `zh-CN`, applies after `source.md`
- Artifacts: generated into `outputs/<run_id>/`

## Core Modules

### `src/course_video_generator/ingest`

Reads input scripts from `.txt`, `.md`, or text-based `.pdf`, normalizes extracted text, preserves simple tables/lists, and stores run metadata.

Responsibilities:
- Load course script text.
- Extract layout-aware text from PDF pages when a PDF is provided.
- Preserve simple PDF tables as Markdown tables.
- Normalize line wrapping, list markers, headings, and common PDF text artifacts.
- Detect obvious empty or malformed input.
- Preserve original input in the run output folder.

### `src/course_video_generator/planning`

Turns the script into a structured course plan.

Responsibilities:
- Use LangChain prompt composition and structured output for course outline, slide titles, bullet points, speaker scripts, and highlight cues.
- Select structured visual intents for each slide so PPTX output is not biased toward title-and-bullet pages.
- Populate richer visual payloads such as table rows/columns, metric cards, axes, and diagram labels when source structure supports them.
- Run a deterministic plan quality check before rendering and save the report for debugging.
- Generate course plans in the configured output language, Chinese by default.
- Support OpenAI through LangChain `ChatOpenAI` for real course planning.
- Validate the response against Pydantic schemas.
- Retry or repair invalid model output when possible.
- Save `course_plan.json`.

### `src/course_video_generator/slides`

Renders slide visuals from the structured plan.

Responsibilities:
- Convert slide models into an editable PowerPoint deck.
- Render title, bullets, sub-bullets, tables, flows, node maps, cards, funnels, quadrants, diagrams, and visual hierarchy.
- Render highlight regions as metadata and/or overlay layers.
- Export title and content slide PNGs for video composition.

### `src/course_video_generator/tts`

Generates slide-level narration audio.

Responsibilities:
- Rewrite narration for natural Chinese speech where needed.
- Generate one audio file per slide.
- Support MiniMax TTS for Chinese narration audio.
- Validate audio artifacts before composition.
- Probe audio durations when possible and write per-slide duration metadata.
- Support a mock provider for repeatable local tests without paid APIs.

### `src/course_video_generator/video`

Composes slide images, narration audio, subtitles, and highlight overlays into a final MP4.

Responsibilities:
- Generate subtitles from slide speaker scripts and audio durations.
- Export slide images from the generated PPTX or a fallback renderer.
- Create one MoviePy title intro clip plus one clip per narrated slide using audio duration.
- Add timed highlight overlays based on cue metadata and slide visual type.
- Generate an SRT subtitle file and burn it into the final video by default.
- Concatenate clips into `final.mp4`.

### `src/course_video_generator/cli`

Provides the main runnable interface.

Example target command:

```powershell
python -m course_video_generator generate --input examples/sample-course-script.md --output outputs/demo
```

## Data Model

### Course Plan

```json
{
  "course_title": "string",
  "audience": "string",
  "learning_objectives": ["string"],
  "slides": []
}
```

### Slide

```json
{
  "slide_number": 1,
  "title": "string",
  "layout": "title_and_bullets",
  "bullet_points": ["string"],
  "detail_points": ["string"],
  "visual": {
    "type": "comparison_table",
    "title": "string",
    "items": ["string"],
    "relationships": ["string"],
    "columns": ["string"],
    "rows": [["string"]],
    "metrics": [
      {
        "value": "string",
        "label": "string",
        "context": "string"
      }
    ],
    "axes": ["string"],
    "note": "string"
  },
  "composition": {
    "emphasis": "visual_first",
    "density": "medium",
    "supporting_text_role": "caption"
  },
  "speaker_script": "string",
  "highlight_cues": [
    {
      "start_ratio": 0.1,
      "end_ratio": 0.35,
      "target": "bullet_1",
      "label": "string"
    }
  ]
}
```

## Output Structure

```text
outputs/
  demo-run/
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
      slide-001.mock-audio.json
      slide-001.mock-audio.json.duration.json
    subtitles/
      final.srt
    video/
      final.mp4
    run_report.json
```

## Reliability Strategy

- Keep intermediate artifacts on disk so each pipeline stage can be inspected and rerun.
- Support staged execution for `plan`, `slides`, and `all`.
- Validate LLM output before rendering.
- Use deterministic file names and run folders.
- Provide a mock TTS mode to test the workflow without external APIs.
- Provide a mock planner mode to test the workflow without LLM APIs.
- Log provider calls, durations, generated paths, and failures.
- Treat FFmpeg availability as a preflight before paid TTS calls.
- Keep timing inspectable with audio duration sidecars and SRT output.

## MVP Boundary

In scope:
- Script-to-structured-slide generation.
- Editable PPTX generation.
- Chinese-by-default generated course plan, PPTX, narration scripts, subtitles, and TTS input.
- Per-slide Chinese narration generation.
- MP4 composition with a title intro and slide-level timing.
- Highlight overlays keyed to slide content.
- README-ready setup and usage flow.

Out of scope for the first MVP:
- Full web app.
- Rich animation editing timeline.
- Multi-template marketplace.
- Manual slide editing UI.
- Commercial-grade queueing and storage.

## Extension Points

- Add a Streamlit or FastAPI frontend.
- Add PPTX export through `python-pptx` or PptxGenJS.
- Add multiple TTS voices and provider comparison.
- Add template selection.
- Add Whisper-based subtitle alignment.
- Add progress reporting and resumable runs.
