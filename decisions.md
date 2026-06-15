# Decisions

This file records technical and product decisions so future changes have context.

## 2026-06-10: Use a Python-first MVP

Decision:
Use Python as the primary implementation language.

Reasoning:
Python has mature libraries for LLM calls, data validation, TTS orchestration, image rendering, subtitles, and FFmpeg/MoviePy video composition. It also keeps the take-home implementation compact and easy to run.

Consequences:
- The first runnable interface should be a CLI.
- A web frontend can be added after the core pipeline works.

## 2026-06-10: Store all intermediate artifacts

Decision:
Each run should write intermediate files into `outputs/<run_id>/`.

Reasoning:
This makes debugging and demo review much easier. Reviewers can inspect the course plan, slides, audio, subtitles, and final video separately.

Consequences:
- The pipeline should be stage-oriented.
- Re-running individual stages can be added later.

## 2026-06-10: Use structured JSON as the handoff format

Decision:
The LLM planning stage should produce JSON validated by application schemas.

Reasoning:
Slides, narration, highlight cues, and video timing need a stable contract between stages. JSON plus schema validation reduces brittle prompt-to-render coupling.

Consequences:
- Pydantic models should be created early.
- LLM responses should be repaired or retried when validation fails.

## 2026-06-10: Prefer slide images for MVP video composition

Decision:
Render slides to static images before video composition.

Reasoning:
Static image composition is simpler and more reliable for an MVP than driving PowerPoint directly. It also enables deterministic rendering and easier highlight overlays.

Consequences:
- PPTX is the editable source of truth for slides.
- A PPTX-to-image or another static rendering path should be chosen during MP4 implementation.

## 2026-06-10: Make TTS provider pluggable

Decision:
Create a TTS adapter boundary instead of coupling directly to one provider throughout the app.

Reasoning:
The challenge allows MiniMax, Gemini, OpenAI, or other TTS services. A provider boundary makes the implementation easier to test and lets the README explain alternatives.

Consequences:
- A mock TTS provider should exist for local workflow testing.
- Real providers should be configured through environment variables.

## 2026-06-10: Include visual guidance as highlight cue metadata

Decision:
Represent visual guidance as structured highlight cues attached to each slide.

Reasoning:
The challenge specifically asks for audience attention guidance while narration explains a knowledge point. Structured cues let the video stage render timed orange boxes or regions without baking everything into the slide image.

Consequences:
- Slide elements need stable identifiers.
- Video composition needs cue timing, likely as ratios of slide audio duration for MVP simplicity.

## 2026-06-10: Start with a zero-API mock pipeline

Decision:
Initialize the project with a deterministic mock planner and mock TTS provider before adding paid or network-backed services.

Reasoning:
The repository needs a runnable foundation that can be tested locally without API keys. This lets the architecture, artifact layout, CLI, and tests stabilize before real provider integration.

Consequences:
- The first CLI run produces structured JSON, PPTX, mock audio manifests, subtitles, and a run report.
- Real LLM, real TTS, PNG export, and MP4 composition remain backlog items.
- The provider boundaries should stay small so replacing mock implementations is straightforward.

## 2026-06-10: Use standard-library models for the initial skeleton

Decision:
Use typed dataclasses and explicit validation in the first runnable skeleton.

Reasoning:
This keeps setup dependency-free while the pipeline shape is still being established. Pydantic remains a good next step when real LLM JSON parsing is introduced.

Consequences:
- Model validation exists today, but should be strengthened before accepting real LLM output.
- The README setup can run without installing runtime dependencies.

## 2026-06-11: Use OpenAI for planning and MiniMax for TTS

Decision:
Add `openai` as the first real LLM planning provider and `minimax` as the first real TTS provider.

Reasoning:
The planner needs reliable structured JSON generation for slide plans and highlight cue metadata. MiniMax is focused on speech generation and is appropriate for Chinese narration output.

Consequences:
- `.env` now separates provider names from provider credentials.
- The pipeline can mix provider roles independently through `COURSE_VIDEO_LLM_PROVIDER` and `COURSE_VIDEO_TTS_PROVIDER`.
- The mock path remains available for tests and offline smoke runs.
- MiniMax duration is currently estimated from text until media probing is added during MP4 composition.

## 2026-06-11: Move LLM planning onto LangChain

Decision:
Use LangChain for the real LLM planning workflow, starting with OpenAI `ChatOpenAI` structured output.

Reasoning:
The planning workflow is likely to grow from a single prompt into a multi-step chain with source cleanup, outline generation, slide drafting, validation, repair, and critique. Migrating early keeps that complexity in a workflow layer instead of scattering it through provider-specific HTTP calls.

Consequences:
- `openai` planning now depends on `langchain-core` and `langchain-openai`.
- The mock planner remains dependency-light for offline smoke tests.
- The old direct OpenAI HTTP planner was removed.
- Future planning improvements should compose LangChain runnables inside `src/course_video_generator/planning/`.

## 2026-06-11: Use layout-aware PDF ingestion

Decision:
Use `pdfplumber` as the primary PDF ingestion path, with `pypdf` as a fallback.

Reasoning:
Raw PDF text extraction damages lists, tables, headings, and paragraph flow. The LLM planner needs source material that preserves enough document structure to infer a good course outline.

Consequences:
- Text-based PDFs are converted into Markdown-like source text.
- Simple tables are preserved as Markdown tables.
- Scanned/image-only PDFs still require future OCR support.

## 2026-06-11: Make PPTX the primary slide artifact

Decision:
Generate an editable PowerPoint deck with `python-pptx` during the slide stage.

Reasoning:
The challenge explicitly requires a generated PPT file or PPT-style slide pages, and a real PPTX is the most relevant review artifact.

Consequences:
- Each run writes a deck under `outputs/<run_id>/ppt/`.
- The PPTX renderer should evolve alongside the visual design and highlight metadata model.

## 2026-06-11: Localize after source extraction

Decision:
Keep `source.md` in the normalized source language, then generate all downstream user-facing artifacts in `COURSE_VIDEO_OUTPUT_LANGUAGE`, defaulting to `zh-CN`.

Reasoning:
`source.md` is a debugging and traceability artifact, so it should preserve what was extracted. The course plan, PPTX, speaker scripts, subtitles, and TTS input are user-facing deliverables and should satisfy the Chinese voiceover requirement.

Consequences:
- The LangChain planner is responsible for translation and teaching-style localization.
- Mock mode can label scaffolding in Chinese but does not claim to translate source content.
- TTS receives localized speaker scripts from `course_plan.json`.

## 2026-06-12: Add slide-only real-provider test path

Decision:
Add `--skip-tts` so real OpenAI planning and PPTX generation can be tested before calling MiniMax.

Reasoning:
Slide planning quality should be inspected before spending TTS quota. If the deck or narration scripts are weak, generating audio only makes iteration slower and more expensive.

Consequences:
- Runs with `--skip-tts` do not write audio files or subtitles.
- `run_report.json` records `tts_provider` as `skipped`.
- The recommended real-provider workflow is source extraction, OpenAI plan, PPTX review, then TTS.

## 2026-06-12: Add course-plan revision before rendering

Decision:
Add an optional LangChain critique/revision pass after the first OpenAI course plan and before PPTX rendering.

Reasoning:
Most slide quality issues are visible in structured `course_plan.json` before a deck is rendered. Revising JSON is cheaper and more deterministic than asking a model to inspect a generated PowerPoint file.

Consequences:
- OpenAI planning uses an additional LLM call by default.
- `COURSE_VIDEO_ENABLE_PLAN_REVISION=false` or `--no-plan-revision` disables the extra pass.
- If validation still fails, the planner attempts one structured repair call with the validation error.
- If revision times out or fails, the planner records the error and uses the draft when it validates.

## 2026-06-12: Support explicit slide layout variety

Decision:
Extend the course-plan schema with explicit layout choices and optional one-to-one `detail_points`.

Reasoning:
Repeated title-and-bullet slides make the generated PPTX feel bland. Asking the LLM to choose slide layouts gives the renderer better semantic information than keyword heuristics alone.

Consequences:
- Supported layouts include bullet, key takeaway, process, comparison, ranking, and summary styles.
- PPTX rendering can create sub-bullets/detail text and more varied slide structures.
- Renderer heuristics remain as a fallback, but explicit plan metadata should drive layout.

## 2026-06-12: Add staged generation

Decision:
Add `--stage plan`, `--stage slides`, and `--stage all`.

Reasoning:
Real provider iteration should be cheap and inspectable. Planning can be tested before rendering; PPTX can be inspected before TTS; full generation should be reserved for accepted content.

Consequences:
- Stage `plan` writes source and course-plan artifacts only.
- Stage `slides` writes source, course-plan artifacts, and PPTX.
- Stage `all` preserves the full pipeline behavior.

## 2026-06-12: Keep planning domain-neutral

Decision:
Keep the LangChain planning prompt general-purpose for arbitrary course scripts and instructional materials.

Reasoning:
The provided PDF is only an example input. The product requirement is a general script-to-course-video system, so prompts should not assume a business, company, technology, or strategy topic unless the source requires it.

Consequences:
- Prompt rules focus on teaching structure, localization, narration, slide readability, and source-shape handling.
- Tables, lists, formulas, procedures, examples, and comparisons are handled generically.
- Future renderer layout logic should remain content-pattern based rather than example-topic based.

## 2026-06-12: Add structured visual intent to slide plans

Decision:
Extend each slide with a `visual` object whose `type` can request comparison tables, process flows, hierarchies, ecosystems, architecture maps, timelines, rankings, funnels, quadrants, metric cards, illustration-style takeaways, or no visual.

Reasoning:
The previous schema centered on `bullet_points` and `detail_points`, which biased both the LLM and renderer toward title-and-bullet slides. A structured visual contract gives the planner a place to express relationships, sequences, categories, and tradeoffs before PPTX rendering.

Consequences:
- `layout` remains as a broad compatibility hint, but `visual.type` is the primary renderer signal for richer PPTX layouts.
- OpenAI planning now requires a visual object for every slide.
- PPTX rendering can draw cards, node maps, funnels, quadrants, flows, rankings, and comparison tables from `visual.items`.
- Old plans without `visual` still load with `visual.type = "none"`.

## 2026-06-12: Add richer visual payloads and composition metadata

Decision:
Extend visual specs with table columns/rows, metric card fields, quadrant axes, and slide composition metadata. Save a deterministic plan quality report before rendering.

Reasoning:
`visual.type` alone improves variety, but the renderer needs more precise data to produce authored-looking tables, cards, matrices, and slide rhythm. A deterministic report catches obvious quality risks before inspecting the PPTX.

Consequences:
- OpenAI structured output now includes `composition` for every slide.
- Comparison tables can render from real rows/columns instead of colon-split text.
- Metric cards can render value, label, and context as distinct hierarchy.
- Quadrants can use explicit axis labels.
- The pipeline writes `planning/plan_quality_report.json` with warnings for repeated rhythm, weak title patterns, bullet-heavy plans, and missing visual payloads.

## 2026-06-12: Remove stale HTML/SVG slide renderer

Decision:
Remove the HTML/SVG inspection renderer from the active pipeline and keep PPTX as the sole slide-stage artifact until PNG/video export is implemented.

Reasoning:
The HTML/SVG renderer only supported simple bullets and no longer reflected the richer PPTX visual schema. Keeping it created redundant artifacts and a misleading quality signal.

Consequences:
- `--stage slides` now writes source, planning artifacts, and PPTX only.
- Video composition should add a real PPTX-to-PNG or equivalent rasterization path instead of reviving the old HTML/SVG renderer.

## 2026-06-14: Compose final MP4 with MoviePy and FFmpeg

Decision:
Implement final video composition with MoviePy backed by FFmpeg. The pipeline exports a title-slide PNG plus one PNG per narrated slide, generates per-slide TTS audio, writes SRT subtitles, creates a short title intro clip plus one clip per narrated slide, applies timed orange highlight overlays from highlight cues, burns subtitles into the composed video, and writes `video/final.mp4`.

Reasoning:
MoviePy keeps the slide/audio/subtitle/overlay composition readable in Python while still relying on FFmpeg for robust MP4 encoding. Keeping composition in a dedicated video module preserves the provider boundaries and makes failures explicit.

Consequences:
- `--stage all` now preflights FFmpeg before paid TTS calls.
- PowerPoint export is attempted first for slide PNGs on Windows; if unavailable, a Pillow fallback renderer creates static video frames from `CoursePlan`.
- The run report now includes `slide_image_paths` and `video_path`.
- Subtitles are generated as an SRT sidecar file and burned into the final MP4 by default.
- MoviePy is a runtime dependency for video composition.
- The title slide is included as a short silent intro, and subtitle timestamps start after that intro so the SRT sidecar aligns with the final MP4.

## 2026-06-14: Harden video output before real TTS testing

Decision:
Add audio validation, duration probe metadata, subtitle burn-in, and visual-type-aware highlight placement before running paid MiniMax output through final MP4 composition.

Reasoning:
Real TTS calls are slow and paid, so failures should happen before composition whenever possible. The final demo also needs visible subtitles and attention guidance that lines up with varied slide layouts, not just bullet rows.

Consequences:
- Composition validates audio paths and mock manifests before building clips.
- Each audio asset gets a `.duration.json` sidecar with estimated, probed, and final timing.
- `final.srt` remains inspectable, while `video/final.mp4` burns subtitles by default.
- Highlight overlays now choose regions based on visual type for tables, process flows, metric cards, rankings, node maps, and bullet fallback layouts.

## 2026-06-14: Share geometry between slide visuals and video highlights

Decision:
Centralize content-lane geometry for process steps, metric cards, funnels, and quadrants in `layout.py`, and use those helpers from PPTX rendering, fallback image rendering, and highlight placement.

Reasoning:
Side-note slides reduce the usable slide width. When each renderer computed visual bounds independently, notes could cover cards or highlight boxes could drift away from the visual they were meant to emphasize.

Consequences:
- Metric cards, process flows, funnels, and quadrants now reserve the right notes rail consistently.
- Highlight boxes for process steps and metric cards use the same geometry as rendered visuals.
- Funnel slides keep subtitle timing but suppress highlight overlays for now, since funnel highlight regions need a more deliberate design pass.

## 2026-06-14: Require one-to-one visual rows/cards for bullet highlights

Decision:
For `comparison_table` and `metric_cards` visuals, require the number of rendered rows/cards to match the number of slide bullet points.

Reasoning:
Highlight cues target `bullet_N`, but table/card highlights are drawn over visual rows/cards. If a slide has more bullets than rendered rows/cards, the video stage can draw a highlight over an empty visual slot.

Consequences:
- Course-plan validation rejects comparison tables whose `visual.rows` count differs from `bullet_points`.
- Course-plan validation rejects metric-card visuals whose `visual.metrics` or card items count differs from `bullet_points`.
- OpenAI planning and repair prompts now state the one-to-one rule explicitly.
- Legacy mismatched plans stop highlight timing at the number of drawable rows/cards, avoiding phantom highlight overlays.

## 2026-06-14: Make ranking highlights side-note aware

Decision:
Compute ranking highlight width from the active content lane rather than a fixed pixel width.

Reasoning:
Ranking slides can use a right-side notes rail. A fixed full-width highlight box covered the notes rail even though the ranking text itself was already rendered inside the reduced content lane.

Consequences:
- Ranking overlays now end before the notes rail on side-note slides.
- Ranking highlight Y placement remains tied to ranking row geometry.
- Regression coverage checks that side-note ranking highlights stay left of the notes rail.

## 2026-06-14: Use current MiniMax T2A bearer-token endpoint

Decision:
MiniMax TTS calls use `POST https://api.minimax.io/v1/t2a_v2` with `Authorization: Bearer <MINIMAX_API_KEY>` and no required `group_id` query parameter.

Reasoning:
The current MiniMax T2A HTTP documentation shows bearer authentication against `/v1/t2a_v2` and does not require `group_id` in the request URL. New accounts may expose `MINIMAX_UID` but not a group id.

Consequences:
- `MINIMAX_API_KEY` is the only required MiniMax TTS credential.
- `MINIMAX_UID` is optional metadata for local records.
- `MINIMAX_GROUP_ID` is still tolerated as a legacy environment value but is not sent to the T2A endpoint.
- `.env.example` and README no longer instruct users to provide a MiniMax group id.

## 2026-06-14: Add resumable media generation

Decision:
Add a `resume-media` CLI command that loads an existing run folder's `course_plan.json` and `ppt/*.pptx`, then runs only TTS, subtitle generation, slide image export, and MP4 composition.

Reasoning:
MiniMax TTS testing should not require re-running OpenAI planning or regenerating the PPTX. Provider iteration is faster and cheaper when the expensive upstream artifacts can be reused.

Consequences:
- Existing plan/slide runs can be used as input to media-only testing.
- The command requires one validated `course_plan.json` and exactly one PPTX under `ppt/`.
- The run report uses `llm_provider="existing"` to make clear that planning was not executed.

## 2026-06-14: Use a real Mandarin MiniMax system voice by default

Decision:
Set the default production TTS voice to `Chinese (Mandarin)_News_Anchor`.

Reasoning:
The project spec requires Chinese voiceover, and `zh-CN-course` was only a local mock label, not a MiniMax system voice id. MiniMax's system voice list includes Mandarin voices such as `Chinese (Mandarin)_Reliable_Executive`, `Chinese (Mandarin)_News_Anchor`, and `Chinese (Mandarin)_Male_Announcer`.

Consequences:
- `.env.example`, README, and default settings now use a real Mandarin MiniMax voice id.
- The manual MiniMax API smoke test uses Chinese sample text and the same Mandarin voice.
- Users can still override `COURSE_VIDEO_DEFAULT_VOICE` with another MiniMax voice id.

## 2026-06-14: Let `.env` refresh stale process settings

Decision:
The local `.env` loader now overwrites existing process environment values by default.

Reasoning:
During provider debugging, stale shell/process values can hide edits made to `.env`, causing the application to keep using old API hosts, voices, or credentials. For this CLI workflow, the checked local `.env` should be the clearest source of current run configuration.

Consequences:
- `Settings.from_environment()` reflects the latest `.env` values on each invocation.
- `load_dotenv(..., override=False)` is still available for callers that explicitly want process values to win.
- Tests cover both override and no-override modes.

## 2026-06-14: Normalize FFmpeg segment audio before concat

Decision:
Force every per-slide FFmpeg segment to stereo AAC and explicitly map the audio stream during final subtitle burn-in.

Reasoning:
The title intro uses generated silence while MiniMax MP3s can be mono. Concatenating mixed audio channel layouts with `-c copy` can produce MP4s that contain an audio stream but play silently or inconsistently in some players.

Consequences:
- Segment encoding now passes `-ac 2`, so title and content segments share stereo AAC parameters.
- The final subtitle pass maps `0:v:0` and `0:a:0` explicitly.
- The existing `outputs/openai-minimax/video/final.mp4` was recomposed from already-generated MP3s without making new MiniMax API calls.

## 2026-06-14: Make subtitles cover full slide audio

Decision:
Subtitle timing may use highlight cue boundaries for pacing, but the derived subtitle windows must cover the full probed slide audio duration.

Reasoning:
LLM highlight cues can end before `1.0`, for example `0.9` or `0.6`, because they are meant for visual emphasis rather than transcript coverage. Using those cue windows directly caused subtitles to finish before the MiniMax voiceover.

Consequences:
- Subtitle windows now fill gaps and extend the final cue window to the end of the slide audio.
- Highlight overlay timing remains unchanged.
- `outputs/openai-minimax/subtitles/final.srt` and `video/final.mp4` were regenerated from existing MP3s without calling OpenAI or MiniMax.

## 2026-06-14: Show subtitle phrase lookahead

Decision:
Each subtitle cue displays the current phrase plus the next phrase when doing so fits within the subtitle box.

Reasoning:
Without word-level alignment, phrase-level subtitle timing will never be exact. Showing a small lookahead buffer makes the captions feel less late or early while preserving readability.

Consequences:
- Subtitle display text can include two lines: current phrase and next phrase.
- If the combined text would wrap beyond three lines, the cue falls back to the current phrase only.
- The video compositor preserves SRT line breaks so burned subtitles render current and next phrases on separate lines.
- SRT and MP4 output for `outputs/openai-minimax` were regenerated from existing MP3s.

## 2026-06-14: Sort exported slide images numerically

Decision:
PowerPoint-exported PNGs must be sorted by their numeric slide number before copying to `slide-001.png`, and the video composer should defensively order `title-slide.png` before numbered content images.

Reasoning:
PowerPoint exports files such as `Slide1.PNG`, `Slide2.PNG`, and `Slide10.PNG`. Plain lexicographic sorting places `Slide10.PNG` before `Slide2.PNG`, which caused copied slide images to be mislabeled. Once mislabeled, highlight overlays appeared wrong across nearly every slide because cues were applied to the wrong slide image.

Consequences:
- The PowerPoint export path now uses a numeric slide sort key.
- `compose_final_video()` normalizes image order by filename before pairing slides and audio.
- `outputs/openai-minimax/slide_images` and `video/final.mp4` were regenerated from the existing PPTX and MP3 assets without calling OpenAI or MiniMax.

## 2026-06-14: Preserve process detail text without bloating ranking slides

Decision:
Process-flow layouts should render bullet/detail pairs because the detail text clarifies each step. Ranking layouts should stay compact and render only the ranking labels/bullets.

Reasoning:
Visual metadata is useful for layout structure, but different layouts have different density needs. Process slides benefit from a short explanation under each step. Ranking slides become redundant when every row repeats both a ranking label and its detail text.

Consequences:
- PPTX ranking layouts render compact ranking rows only.
- Fallback process images render detail text under each step.
- Fallback ranking images render compact ranking rows only.
- Table highlight boxes use a small vertical inset so row overlays sit closer to the content center.
- The existing `outputs/openai-minimax` PPTX, slide images, and MP4 were regenerated from the existing plan and audio.

## 2026-06-14: Prevent node-map label cutoffs

Decision:
Node-map labels should have two-line rendering room and future LLM-generated node labels should be compact.

Reasoning:
Node-map visuals can receive labels such as platform names or paired technologies. A one-line text box can clip these labels even when the node itself has enough visual space.

Consequences:
- PPTX node labels use a slightly smaller font and taller text box.
- Fallback node labels can wrap to two lines.
- OpenAI planning prompts now require compact node labels for hierarchy, ecosystem, and architecture visuals.
- The existing `outputs/openai-minimax` PPTX, slide images, and MP4 were regenerated from the existing plan and audio.

## 2026-06-14: Tune highlight boxes by layout type

Decision:
Table, process-flow, and ranking highlight boxes should each use layout-specific padding rather than a single full-region box.

Reasoning:
Table rows can include wrapped text, so the highlight must reach the row bottom while keeping the left border outside the first-cell text. Process-flow highlights read better when they frame the main step label and avoid the detail text. Ranking rows need a wider right edge to cover long first-line text while still respecting the side-notes rail.

Consequences:
- Table highlights now have a small top inset, extend to the row bottom, and move the left/right borders outside the table text.
- Process highlights are shorter and shifted left within each process cell.
- Ranking highlights extend farther right inside the content lane.
- `outputs/openai-minimax/video/final.mp4` was recomposed from existing slide images and audio.

## 2026-06-14: Weight subtitle timing by phrase length

Decision:
Phrase-level subtitle cues should divide each slide timing window by phrase length rather than giving every phrase the same duration.

Reasoning:
MiniMax returns slide-level audio, not word-level alignment. Equal subtitle chunk durations make long phrases roll forward too early while the voiceover is still speaking them. Length-weighted timing is still approximate, but it better matches natural Mandarin narration without requiring another external alignment service.

Consequences:
- Subtitles still show the current phrase plus the next phrase when the combined text fits.
- Longer phrases now remain on screen longer, reducing premature subtitle rollover.
- Future quality improvements should prefer provider timestamps or forced alignment if exact word/phrase synchronization becomes required.
- `outputs/openai-minimax/subtitles/final.srt` and `video/final.mp4` were regenerated from existing MP3s without calling OpenAI or MiniMax.

## 2026-06-14: Keep table highlight borders outside row text

Decision:
Comparison-table highlight boxes should extend slightly above and below the active data row instead of drawing the orange border inside the row.

Reasoning:
Wrapped table text can sit close to the bottom of a row. Drawing the highlight border inside the row can cut through the second line of text, especially in dense comparison tables.

Consequences:
- Table highlights add layout-specific top and bottom padding.
- The highlight fill still covers the active row, but the border sits outside the readable text area.
- The existing `outputs/openai-minimax/video/final.mp4` was recomposed from existing slide images and audio.
