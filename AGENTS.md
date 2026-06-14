# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project Mission

Build a runnable MVP for an AI-powered automated course video generation system. The system takes a complete Chinese course teaching script and generates structured course content, PPT-style slides, speaker scripts, AI voiceover, visual attention highlights, optional subtitles, and a final MP4.

## Current Repository State

This repository starts from the challenge brief and project planning documents. Keep implementation work aligned with:
- `project-instructions.md`
- `product-spec.md`
- `architecture.md`
- `decisions.md`
- `backlog.md`

## Working Principles

- Preserve a runnable end-to-end path over polishing isolated modules.
- Keep intermediate artifacts inspectable in `outputs/<run_id>/`.
- Use typed schemas for all LLM-generated structured data.
- Avoid hard-coded API keys, local paths, or provider-specific assumptions.
- Prefer provider adapters for LLM and TTS integrations.
- Keep generated sample artifacts small enough for repository review unless explicitly requested otherwise.
- Update `backlog.md` when starting or finishing meaningful work.
- Record important technical choices in `decisions.md`.

## Expected MVP Shape

Recommended structure:

```text
src/course_video_generator/
  __init__.py
  cli.py
  config.py
  models.py
  ingest/
  planning/
  slides/
  tts/
  video/
examples/
outputs/
tests/
```

The exact structure may evolve, but keep module boundaries clear:
- Ingestion reads and normalizes `.md`, `.txt`, and text-based `.pdf` scripts.
- Planning creates validated course plans.
- Slides render visuals.
- TTS creates narration audio.
- Video composes final MP4.
- CLI orchestrates the workflow.

The current first slice is intentionally dependency-light:
- The mock planner creates structured course plans without an LLM API.
- The mock TTS provider writes per-slide audio manifests with estimated durations.
- The OpenAI planner uses LangChain structured output and MiniMax TTS is available when `.env` credentials are configured.
- `source.md` preserves the normalized source language; downstream course artifacts should use `COURSE_VIDEO_OUTPUT_LANGUAGE`, default `zh-CN`.
- OpenAI planning includes a course-plan critique/revision pass before PPTX rendering unless disabled.
- Use staged generation for paid-provider iteration: `--stage plan`, then `--stage slides`, then `--stage all`.
- Keep prompts and renderers general-purpose for arbitrary course scripts; do not overfit behavior to the sample PDF in `examples/`.
- Prefer explicit structured visual metadata from the course plan over topic-specific renderer heuristics. `visual.type` should drive PPTX shapes when present; `layout` is a broader compatibility hint.
- Preserve richer visual payloads when improving planning or rendering: table rows/columns, metric card fields, quadrant axes, and slide composition should be used before falling back to flat `items`.
- The slide renderer writes an editable PPTX deck; full video runs also create a title PNG and content slide PNGs for composition.
- The video module validates audio, writes duration sidecars and SRT subtitles, then composes `video/final.mp4` with MoviePy/FFmpeg using burned-in subtitles and timed orange highlight overlays from slide cues.

## Development Workflow

1. Read the relevant planning docs before changing architecture.
2. Implement the smallest vertical slice that produces useful artifacts.
3. Add or update tests for schema validation and deterministic helpers.
4. Run the relevant checks before handing work back.
5. Update backlog status and decision notes if scope changes.

## Quality Bar

- The project should be runnable from README instructions.
- Errors should explain missing dependencies, missing API keys, or invalid input clearly.
- Code should be easy for reviewers to scan.
- Generated slide content should be readable and visually professional enough for a take-home demo.
- The final video should show synchronized slide/audio timing and visible highlight guidance.

## Files and Artifacts

- Do not commit secrets or `.env` files.
- Treat `outputs/` as generated artifacts unless a specific sample output is intentionally included.
- Keep sample input scripts under `examples/`.
- If large media files are needed for submission, document where they are stored and how they were generated.

## Useful Commands

These are target commands and may need to be implemented:

```powershell
python -m course_video_generator generate --input examples/sample-course-script.md --output outputs/demo
python -m unittest discover -s tests
```

## Open Questions

- Which TTS provider will be used for the submitted demo?
- Should the PPTX-to-PNG export path require PowerPoint for final demos, or is the Pillow fallback acceptable?
- Should a future revision add word-level subtitle alignment after the MVP?
- Is a frontend required, or is CLI sufficient for the take-home MVP?
