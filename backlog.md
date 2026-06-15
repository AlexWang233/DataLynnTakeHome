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
| Done | Add README | Includes current features, setup, usage, provider plan, and limitations. |
| Done | Add `.gitignore` | Excludes env files, caches, virtualenvs, and generated outputs. |
| Done | Add `.env.example` | Documents current mock provider configuration. |

## Milestone 1: Runnable Pipeline Skeleton

| Status | Task | Notes |
| --- | --- | --- |
| Done | Create Python package structure | Added `src/course_video_generator/`. |
| Done | Add project metadata | Added `pyproject.toml` with package metadata and test config. |
| Done | Add CLI entrypoint | Added `generate --input ... --output ...`. |
| Done | Add typed config | Added environment-backed settings for provider defaults. |
| Done | Add output run folder creation | Pipeline writes deterministic artifact paths. |

## Milestone 2: Course Planning

| Status | Task | Notes |
| --- | --- | --- |
| Done | Define initial typed schemas | Added dataclass models and validation for course plan, slides, speaker scripts, highlight cues. |
| Done | Add script ingestion | Reads `.md`, `.txt`, and text-based `.pdf` with clear errors. |
| Done | Improve PDF structure extraction | Uses layout-aware PDF extraction, Markdown tables, list cleanup, and pypdf fallback. |
| Done | Save normalized source text | Pipeline writes `source.md` so extracted PDF text can be inspected before planning. |
| Done | Add LLM planning adapter | OpenAI provider is configurable through `.env` and managed by LangChain. |
| Done | Add mock planner | Useful for tests and offline demo. |
| Done | Save `course_plan.json` | Validates before writing. |
| Done | Add output language setting | Downstream artifacts after `source.md` default to `zh-CN`. |
| Done | Improve planning prompt | Prompt now requires Chinese-by-default teaching output, concept grouping, table handling, concise bullets, and natural narration. |
| Done | Harden course plan validation | Validates bullet fit, duplicate titles, speaker script presence, and highlight targets. |
| Done | Add validation repair pass | OpenAI planner does one structured repair call if validation fails. |
| Done | Add slide critique pass | OpenAI planner can critique and revise the first course plan before rendering. |
| Done | Save planning artifacts | Planning stage writes draft/revised/repaired/final plan artifacts when available. |
| Done | Add revision timeout fallback | Slow/failed revision records an error and falls back to a valid draft plan. |
| Done | Add structured visual intent schema | Slides now include `visual.type`, items, relationships, and notes for renderer-facing non-bullet layouts. |
| Done | Add plan quality report | Pipeline writes deterministic warnings for repeated rhythm, weak titles, bullet-heavy plans, and incomplete visual payloads. |
| Done | Normalize minor LLM schema overflow | Course plan parsing now trims overlong bullets/details/visual lists and filters invalid highlight targets before validation. |

## Milestone 3: Slide Rendering

| Status | Task | Notes |
| --- | --- | --- |
| Done | Choose renderer | PPTX is now the primary slide deliverable. |
| Done | Implement base slide theme | Readable Chinese typography and professional spacing. |
| Done | Render slide images | Exports PPTX slides when PowerPoint is available, with a Pillow fallback renderer. |
| Done | Generate PPTX deck | Pipeline writes an editable PowerPoint file under `outputs/<run>/ppt/`. |
| Done | Improve PPTX baseline design | Added title summary panel and alternating takeaway layout. |
| Done | Add adaptive PPTX layouts | Renderer can choose bullet, takeaway, comparison, and ranking layouts from slide content. |
| Done | Add richer slide schema | Plans can request bullet, key-takeaway, process, comparison, ranking, and summary layouts with aligned detail points. |
| Done | Render structured visual types | PPTX renderer supports visual-driven comparison tables, flows/timelines, rankings, metric cards, node maps, funnels, and quadrants. |
| Done | Render richer visual payloads | Tables use rows/columns, metric cards use value/label/context, quadrants use axes, and composition can add side notes/title scaling. |
| Done | Fix PPTX layout collisions | Side-note slides reserve a right rail and hierarchy connectors now render behind nodes. |
| Done | Improve PPTX text/table readability | Side-note rail text is larger/wider and small tables expand vertically when space allows. |
| Done | Represent highlight targets | Stable `bullet_N` identifiers are included in slides and cues. |
| Done | Optional PPTX export | Implemented as the primary deck output. |

## Milestone 4: Voiceover and Subtitles

| Status | Task | Notes |
| --- | --- | --- |
| Done | Add TTS provider interface | Mock and MiniMax provider boundaries exist. |
| Done | Add mock TTS | Generates placeholder audio manifests for local pipeline tests. |
| Done | Add real TTS provider | MiniMax TTS provider writes per-slide audio files. |
| Done | Track audio duration | Mock duration estimation is recorded per slide. |
| Done | Validate audio artifacts | Video composition checks audio files/manifests before building segments. |
| Done | Probe audio durations | Writes `.duration.json` sidecars with estimated, probed, and final timing. |
| Done | Generate SRT subtitles | Uses slide-level timing approximation for MVP. |
| Done | Add slide-only test path | `--skip-tts` generates source, course plan, and PPTX without audio/subtitles. |
| Done | Add stage flags | `--stage plan`, `--stage slides`, and `--stage all` support cheaper iteration. |

## Milestone 5: Video Composition

| Status | Task | Notes |
| --- | --- | --- |
| Done | Include title slide in video | `slide_images/title-slide.png` is inserted as a short silent intro. |
| Done | Check FFmpeg availability | Full stage preflights FFmpeg before calling paid TTS. |
| Done | Create per-slide video clips | MoviePy composes still slides, audio, subtitles, and overlays. |
| Done | Add highlight overlays | Uses timed orange boxes from highlight cue ratios and visual-type-aware regions. |
| Done | Add subtitles | Writes SRT file and burns subtitles into the final MP4 by default. |
| Done | Encode final MP4 | MoviePy writes `outputs/<run_id>/video/final.mp4` through FFmpeg. |
| Done | Centralize video/render layout constants | Shared slide/video geometry and styling values now live in `layout.py`; renderers no longer rely on raw PowerPoint shape IDs. |
| Done | Keep mock video smoke tests bounded | Mock TTS duration estimates are capped so local MP4 tests complete without multi-minute encodes from long scripts. |
| Done | Optimize MP4 composition | FFmpeg now assembles slide/audio segments, draws timed highlights, concatenates clips, and burns ASS subtitles without MoviePy clip overhead. |
| Done | Tighten visual highlight geometry | Bullet, table, and node-map highlights now better align to exported slide content and avoid side-note overlap. |
| Done | Fix node-map slide bounds | Ecosystem/hierarchy slides now reserve title and side-note space so nodes do not collide with headings or notes. |
| Done | Align fallback video slide layouts | Pillow fallback images now use the same side-note lanes, table column sizing, and takeaway layout expected by highlight geometry. |
| Done | Align ranking and side-note video layouts | Ranking slides now render with ranking geometry in fallback images; side notes use compact cue labels instead of clipped prose. |
| Done | Tighten side-note planning contract | OpenAI prompts now require compact NOTES rail cue labels; renderers avoid visible ellipsis artifacts for legacy plans. |
| Done | Strengthen source-grounded narration prompt | OpenAI planning now asks for richer speaker scripts grounded in source-specific examples/details, not only slide bullets. |
| Done | Guard MiniMax per-slide TTS length | MiniMax generation is explicitly per slide and rejects overlong slide narration before making a provider call. |
| Done | Add OpenAI narration expansion pass | OpenAI planning now performs a targeted speaker-script expansion pass when Chinese narration is too terse. |
| Done | Update MiniMax T2A configuration | MiniMax TTS now uses the current bearer-token `/v1/t2a_v2` endpoint without requiring `group_id`; `MINIMAX_UID` is optional metadata. |
| Done | Add media resume command | `resume-media` runs TTS, subtitles, slide image export, and MP4 composition from an existing run folder without calling OpenAI or regenerating PPTX. |
| Done | Set Chinese MiniMax default voice | Real TTS defaults now use `Chinese (Mandarin)_Reliable_Executive` instead of the mock-only `zh-CN-course` label. |
| Done | Make `.env` overrides explicit | Local `.env` values now refresh stale process environment values by default; tests cover override behavior. |
| Done | Normalize MP4 segment audio | FFmpeg segment composition now forces stereo AAC and maps audio explicitly during subtitle burn-in so final MP4 audio plays consistently. |
| Done | Stretch subtitle timing to full slide audio | Subtitle windows now cover the complete probed audio duration even when highlight cue ratios stop early. |
| Done | Add subtitle phrase lookahead | Burned subtitles now show the current phrase plus the next phrase when it fits, while enforcing a three-line cap. |
| Done | Weight subtitle phrase timing | Phrase-level subtitle windows now allocate time by phrase length instead of equal chunk duration, reducing early rollover on longer voiceover phrases. |
| Done | Fix PowerPoint slide image ordering | PowerPoint exports are now sorted by numeric slide number, and video composition defensively orders title/content PNGs before applying highlights. |
| Done | Preserve process details in visual layouts | Process visuals render short detail text under each step; ranking visuals stay compact and do not repeat detail text. |
| Done | Prevent node label cutoffs | Node-map labels now have two-line rendering room, smaller PPTX text, and stricter OpenAI prompt guidance for compact node names. |
| Done | Tune table/process/ranking highlights | Table overlays now cover wrapped row text, process overlays are shorter and left-shifted, and ranking overlays extend farther right within the content lane. |
| Done | Move table highlight borders outside rows | Comparison-table highlight boxes now add top/bottom padding so orange borders do not cut through wrapped table text. |
| Done | Share visual lane geometry for highlights | Process, metric-card, funnel, and quadrant visuals now use shared content-lane geometry so side-note slides do not overlap notes and highlight boxes align with rendered content. |
| Done | Enforce visual/bullet highlight alignment | Comparison-table rows and metric cards must now match bullet count; legacy mismatches skip phantom highlight targets instead of drawing over empty slide areas. |
| Done | Fix ranking highlight width | Ranking overlays now use the side-note-aware content lane instead of a fixed full-slide width. |

## Milestone 6: Demo Readiness

| Status | Task | Notes |
| --- | --- | --- |
| Done | Add sample course script | Added a small readable Chinese sample until the provided attachment is available. |
| Done | Generate sample artifacts | Mock MoviePy run generated PPTX, audio manifests, subtitles, and MP4. |
| Doing | Complete README | Current README covers skeleton; update again when real MP4 path exists. |
| Done | Run smoke test | Verified a clean mock run from sample input to MP4. |
| Done | Run mock smoke test | Verified sample input creates plan, PPTX, mock audio manifests, subtitles, and run report. |
| Done | Run PDF mock smoke test | Verified provided PDF input creates plan, PPTX, mock audio manifests, subtitles, and run report. |
| Todo | Package submission | Include repo/package, sample input, generated slides, final video. |

## Current Next Step

Run a full OpenAI + MiniMax `--stage all` pass to generate and review the final MP4 after the latest OpenAI + mock TTS layout check.
