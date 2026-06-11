# Backlog

This backlog tracks progress toward the take-home MVP.

## Status Legend

- `Todo`: Not started
- `Doing`: In progress
- `Done`: Complete
- `Blocked`: Waiting on a decision, dependency, or external service

## Milestone 0: Project Setup

| Status | Task | Notes |
| --- | --- | --- |
| Done | Capture product requirements | See `product-spec.md`. |
| Done | Capture architecture | See `architecture.md`. |
| Done | Record initial decisions | See `decisions.md`. |
| Done | Add agent guidance | See `AGENTS.md`. |
| Done | Add backlog | This file. |
| Todo | Add README | Include features, setup, usage, APIs, limitations, and submission notes. |
| Todo | Add `.gitignore` | Exclude env files, caches, virtualenvs, and generated outputs. |

## Milestone 1: Runnable Pipeline Skeleton

| Status | Task | Notes |
| --- | --- | --- |
| Todo | Create Python package structure | Use `src/course_video_generator/`. |
| Todo | Add project metadata | Choose `pyproject.toml` dependencies and scripts. |
| Todo | Add CLI entrypoint | Target `generate --input ... --output ...`. |
| Todo | Add typed config | Load `.env` and validate required settings. |
| Todo | Add output run folder creation | Use deterministic artifact paths. |

## Milestone 2: Course Planning

| Status | Task | Notes |
| --- | --- | --- |
| Todo | Define Pydantic schemas | Course plan, slides, speaker scripts, highlight cues. |
| Todo | Add script ingestion | Read `.md` and `.txt` with clear errors. |
| Todo | Add LLM planning adapter | Provider configurable. |
| Todo | Add mock planner | Useful for tests and offline demo. |
| Todo | Save `course_plan.json` | Validate before writing. |

## Milestone 3: Slide Rendering

| Status | Task | Notes |
| --- | --- | --- |
| Todo | Choose renderer | HTML/CSS image export is the initial recommendation. |
| Todo | Implement base slide theme | Readable Chinese typography and professional spacing. |
| Todo | Render slide images | Save per-slide PNG files. |
| Todo | Represent highlight targets | Stable element identifiers for video overlays. |
| Todo | Optional PPTX export | Add only after image path works. |

## Milestone 4: Voiceover and Subtitles

| Status | Task | Notes |
| --- | --- | --- |
| Todo | Add TTS provider interface | Keep external provider details isolated. |
| Todo | Add mock TTS | Generate placeholder audio for local pipeline tests. |
| Todo | Add real TTS provider | Pick one provider for submission. |
| Todo | Track audio duration | Needed for video segment timing. |
| Todo | Generate SRT subtitles | Can use speaker script timing approximation for MVP. |

## Milestone 5: Video Composition

| Status | Task | Notes |
| --- | --- | --- |
| Todo | Check FFmpeg availability | Fail early with clear instructions. |
| Todo | Create per-slide video segments | Duration based on slide audio. |
| Todo | Add highlight overlays | Use orange boxes or regions from cue metadata. |
| Todo | Add optional subtitles | Burn in or package SRT with final output. |
| Todo | Concatenate final MP4 | Save under `outputs/<run_id>/video/final.mp4`. |

## Milestone 6: Demo Readiness

| Status | Task | Notes |
| --- | --- | --- |
| Todo | Add sample course script | Use the provided attachment when available. |
| Todo | Generate sample artifacts | PPT-style slides, audio, subtitles if included, and MP4. |
| Todo | Complete README | Include setup, usage, API config, and known limitations. |
| Todo | Run smoke test | Verify a clean run from sample input to MP4. |
| Todo | Package submission | Include repo/package, sample input, generated slides, final video. |

## Current Next Step

Create the runnable Python pipeline skeleton and README.
