# Product Spec

## Product Name

AI Course Video Generator

## Problem

Course creators often have complete teaching scripts but still need to manually split content into lessons, design slides, write narration, record voiceover, create subtitles, and assemble videos. The challenge is to automate this workflow enough to produce a complete, reviewable course explanation video from one input script.

## Target User

- Course production teams converting teaching scripts into explainer videos.
- Educators who need a fast first draft of course slides and narration.
- Internal training teams producing Chinese-language instructional content.

## MVP User Story

As a course producer, I can provide a complete Chinese course script and run one command so that the system generates a structured course plan, slide visuals, per-slide narration audio, subtitles, and a final MP4 video.

## Core Requirements

1. Accept a complete course teaching script as input from Markdown, text, or text-based PDF.
2. Break the script into a presentation-friendly course structure.
3. Generate slide titles, bullet points, and visual guidance cues.
4. Generate a speaker script for each slide in the configured output language, Chinese by default.
5. Rewrite narration for natural Chinese AI voiceover when Chinese output is selected.
6. Generate AI TTS audio for each slide.
7. Export slide visuals as images or PPT-style pages.
8. Synthesize slide visuals and audio into a complete MP4.
9. Highlight relevant slide content while the narration explains it.
10. Produce a clear output folder with all generated artifacts.

## Success Criteria

- A reviewer can run the project from the README without guessing major steps.
- A sample script produces a final MP4.
- The generated course plan is saved as structured JSON.
- Each slide has an associated speaker script and audio file.
- Slide visuals are readable and have a basic professional style.
- Highlight cues are visible in the final video.
- Failures are understandable from logs or run reports.

## Primary Flow

1. User places a course script in `examples/`.
2. User configures API keys in `.env`.
3. User runs the generator command.
4. System creates an output run folder.
5. System asks an LLM to create the course structure and slide plan.
6. System renders slide pages and exports images.
7. System generates narration audio per slide.
8. System calculates durations and creates subtitles.
9. System composes final video.
10. User reviews `outputs/<run_id>/video/final.mp4`.

## Artifacts

Required:
- `course_plan.json`
- Slide pages or images
- Per-slide audio files
- Final MP4 video
- README instructions

Optional:
- PPTX file
- SRT subtitle file
- Run report
- Provider comparison notes

## Non-Functional Requirements

- Runnable locally on a typical developer machine.
- Clear module boundaries for future replacement of LLM, TTS, slide, or video providers.
- Avoid hard-coding secrets.
- Save intermediate artifacts for debugging.
- Keep MVP implementation understandable and maintainable.

## UX Principles

- Make the happy path one command.
- Make generated artifacts easy to inspect.
- Prefer practical defaults over a large configuration surface.
- Show progress by pipeline stage.
- Return actionable errors when external tools or API keys are missing.

## Evaluation Alignment

The MVP should demonstrate:
- Understanding of the business workflow.
- Automated transformation from script to video.
- Clear slide content and basic visual quality.
- Natural course-style narration.
- Stable video synthesis.
- Maintainable code structure.
- Complete run instructions and transparent limitations.

## Future Enhancements

- Frontend upload/download interface.
- Multiple visual themes.
- Voice selection and speed controls.
- More precise word-level subtitle timing.
- Preview mode that renders only the first few slides.
- Manual editing checkpoint between planning and rendering.
- Batch generation for multiple scripts.
