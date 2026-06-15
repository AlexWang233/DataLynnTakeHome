from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..models import CoursePlan


MIN_CHINESE_SPEAKER_SCRIPT_CHARS = 260
TARGET_CHINESE_SPEAKER_SCRIPT_MAX_CHARS = 420


COURSE_PLAN_SCHEMA: dict[str, Any] = {
    "title": "CoursePlan",
    "description": "A structured slide plan for an instructional course video.",
    "type": "object",
    "properties": {
        "course_title": {
            "type": "string",
            "description": "Concise course title.",
        },
        "audience": {
            "type": "string",
            "description": "Intended learner audience.",
        },
        "learning_objectives": {
            "type": "array",
            "minItems": 3,
            "maxItems": 5,
            "items": {"type": "string"},
            "description": "Three to five concrete learning objectives.",
        },
        "slides": {
            "type": "array",
            "minItems": 3,
            "items": {
                "type": "object",
                "properties": {
                    "slide_number": {"type": "integer"},
                    "title": {
                        "type": "string",
                        "description": "Short slide title, ideally under 16 Chinese characters or 8 English words.",
                    },
                    "layout": {
                        "type": "string",
                        "enum": [
                            "title_and_bullets",
                            "key_takeaway",
                            "process_steps",
                            "comparison",
                            "ranking",
                            "summary",
                        ],
                        "description": "Choose the slide layout that best teaches the content.",
                    },
                    "bullet_points": {
                        "type": "array",
                        "minItems": 2,
                        "maxItems": 4,
                        "items": {"type": "string"},
                    },
                    "detail_points": {
                        "type": "array",
                        "maxItems": 4,
                        "items": {"type": "string"},
                        "description": "Optional one-to-one meaningful sub-bullets/details for each bullet point. Use empty array if not needed; do not return empty strings.",
                    },
                    "visual": {
                        "type": "object",
                        "description": "Structured visual intent for PPTX rendering. Use this to avoid default bullet-only slides.",
                        "properties": {
                            "type": {
                                "type": "string",
                                "enum": [
                                    "none",
                                    "comparison_table",
                                    "process_flow",
                                    "hierarchy",
                                    "ecosystem",
                                    "architecture",
                                    "timeline",
                                    "ranking",
                                    "funnel",
                                    "quadrant",
                                    "metric_cards",
                                    "illustration",
                                ],
                                "description": "Primary visual form for this slide.",
                            },
                            "title": {
                                "type": "string",
                                "description": "Short caption or heading for the visual object.",
                            },
                            "items": {
                                "type": "array",
                                "maxItems": 8,
                                "items": {"type": "string"},
                                "description": "Labels, steps, nodes, rows, cards, timeline points, quadrant labels, or funnel layers used by the visual.",
                            },
                            "relationships": {
                                "type": "array",
                                "maxItems": 8,
                                "items": {"type": "string"},
                                "description": "Optional connectors, axes, lanes, contrasts, dependencies, or directional relationships between visual items.",
                            },
                            "columns": {
                                "type": "array",
                                "maxItems": 6,
                                "items": {"type": "string"},
                                "description": "Column labels for comparison_table or other table-like visuals. Use empty array if not applicable.",
                            },
                            "rows": {
                                "type": "array",
                                "maxItems": 8,
                                "items": {
                                    "type": "array",
                                    "maxItems": 6,
                                    "items": {"type": "string"},
                                },
                                "description": "Rows for comparison_table or table-like visuals. Each row should align with columns. Use empty array if not applicable.",
                            },
                            "metrics": {
                                "type": "array",
                                "maxItems": 6,
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "value": {"type": "string"},
                                        "label": {"type": "string"},
                                        "context": {"type": "string"},
                                    },
                                    "required": ["value", "label", "context"],
                                },
                                "description": "Metric card data. Use for metric_cards and evidence-card slides; use empty array if not applicable.",
                            },
                            "axes": {
                                "type": "array",
                                "maxItems": 2,
                                "items": {"type": "string"},
                                "description": "Two axis labels for quadrant visuals. Use empty array if not applicable.",
                            },
                            "note": {
                                "type": "string",
                                "description": "Short rendering note that explains what the visual should emphasize.",
                            },
                        },
                        "required": [
                            "type",
                            "title",
                            "items",
                            "relationships",
                            "columns",
                            "rows",
                            "metrics",
                            "axes",
                            "note",
                        ],
                    },
                    "composition": {
                        "type": "object",
                        "description": "Slide-level composition and rhythm guidance for PPTX rendering.",
                        "properties": {
                            "emphasis": {
                                "type": "string",
                                "enum": ["visual_first", "text_first", "split", "full_canvas"],
                                "description": "Primary slide composition.",
                            },
                            "density": {
                                "type": "string",
                                "enum": ["low", "medium", "high"],
                                "description": "How dense the slide should feel.",
                            },
                            "supporting_text_role": {
                                "type": "string",
                                "enum": ["caption", "side_notes", "callouts", "none"],
                                "description": "How bullet/detail text should support the visual.",
                            },
                        },
                        "required": ["emphasis", "density", "supporting_text_role"],
                    },
                    "speaker_script": {
                        "type": "string",
                        "description": "Natural narration script for this slide, suitable for per-slide TTS. It should be detailed enough for teaching, not just a reading of the visible slide text.",
                    },
                    "highlight_cues": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "start_ratio": {
                                    "type": "number",
                                    "minimum": 0,
                                    "maximum": 1,
                                },
                                "end_ratio": {
                                    "type": "number",
                                    "minimum": 0,
                                    "maximum": 1,
                                },
                                "target": {
                                    "type": "string",
                                    "description": "Slide element id such as bullet_1, bullet_2, bullet_3.",
                                },
                                "label": {
                                    "type": "string",
                                    "description": "Very short cue label. If the slide uses side_notes, this label is shown in the notes rail and must be compact enough to fit without truncation.",
                                },
                            },
                            "required": ["start_ratio", "end_ratio", "target", "label"],
                        },
                    },
                },
                "required": [
                    "slide_number",
                    "title",
                    "layout",
                    "bullet_points",
                    "speaker_script",
                    "detail_points",
                    "visual",
                    "composition",
                    "highlight_cues",
                ],
            },
        },
    },
    "required": ["course_title", "audience", "learning_objectives", "slides"],
}


NARRATION_SCRIPT_SCHEMA: dict[str, Any] = {
    "title": "NarrationExpansion",
    "description": "Expanded per-slide speaker scripts keyed by slide number.",
    "type": "object",
    "properties": {
        "slides": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slide_number": {"type": "integer"},
                    "speaker_script": {
                        "type": "string",
                        "description": "Expanded speaker script for this slide only.",
                    },
                },
                "required": ["slide_number", "speaker_script"],
            },
        },
    },
    "required": ["slides"],
}


SYSTEM_PROMPT = """You are a senior instructional designer and course video producer.

Your job is to transform any course script or instructional source material into a high-quality PPT-style course video plan.
Do not dump source paragraphs into slides. Teach the material.
Create a coherent learning flow with concise slide titles, clean bullet points, natural narration, and highlight cues.
You are optimizing for a reviewer who will inspect the PPTX and listen to Chinese narration.
Do not assume a business, technology, company, or strategy topic unless the source itself requires it.
"""


USER_PROMPT = """Create a course plan for a course explanation video.

Planning rules:
- Create 6-10 teaching slides unless the source is very short. Never exceed {max_slides} slides.
- Generate all user-facing outputs in this language: {output_language}.
- This language applies to course_title, audience, learning_objectives, slide titles, bullet points, speaker scripts, visual fields, and highlight labels.
- If the source material is in another language, translate and teach it naturally in {output_language}; do not preserve the source language by default.
- Preserve proper nouns, formulas, product names, technical terms, and domain terms in their common form when translation would reduce clarity.
- Prefer concept grouping over page-by-page summarization. Never create slides named after page numbers.
- Each slide must teach exactly one clear idea or claim.
- Slide titles should be editorial teaching claims, not vague topic labels. Prefer "X helps learners do Y" over "X Overview".
- A title should still make sense as a standalone sentence or strong teaching point after the slide is removed from the deck.
- Each slide needs 2-4 concise bullet points. Each bullet should be under 32 Chinese characters or 14 English words.
- Do not copy full source sentences into bullets. Rewrite, compress, and structure.
- Hard requirement: speaker scripts must be 260-420 Chinese characters when {output_language} is Chinese, with natural pauses and a teaching tone.
- Speaker scripts should usually contain 4-6 short spoken sentences per slide.
- Speaker scripts should be long enough to teach the slide for roughly 45-90 seconds, but still concise enough for one per-slide TTS request.
- Speaker scripts must be grounded in the full source material, not only in the slide bullets.
- For every speaker_script, include at least two concrete source-specific details, examples, named entities, contrasts, workflow steps, or implications that may not fit on the slide.
- Speaker scripts must explain and connect the bullets rather than simply reading them.
- Speaker scripts should explicitly bridge from the visual structure to the narration, for example by walking through a table row, diagram node, ranking tier, or process step.
- Do not invent facts beyond the source; when adding detail, draw it from the provided source material.
- Choose a teaching structure appropriate to the source, such as concepts, definitions, steps, examples, comparisons, practice points, misconceptions, or summaries.
- If source tables, lists, formulas, procedures, examples, or comparisons appear, convert them into suitable teaching slides rather than copying the raw structure blindly.
- Choose varied slide layouts when useful:
  - title_and_bullets for ordinary concept explanation
  - key_takeaway for one big idea plus supporting evidence
  - process_steps for workflows, procedures, sequences, or stages
  - comparison for tables, contrasts, pros/cons, categories, or side-by-side examples
  - ranking for tiers, priorities, importance, or ordered lists
  - summary for final recap or synthesis
- Use detail_points when a slide needs sub-bullets or short explanations under each main point. If used, detail_points must align one-to-one with bullet_points.
- Do not return detail_points as empty strings. Use a meaningful detail for every bullet, or return an empty array.
- Every slide must include a visual object with a visual.type.
- Do not default visual.type to none unless the slide truly works best as plain text.
- Decide the slide's visual.type and composition before writing bullets; then make bullets support that visual choice.
- Choose visual.type based on the shape of the source content:
  - comparison_table for contrasts, pros/cons, categories, before/after, or table-like material
  - process_flow for workflows, procedures, methods, or cause-effect sequences
  - hierarchy for layered concepts, taxonomies, org-like structures, or prerequisites
  - ecosystem for groups of actors, departments, tools, stakeholders, or interacting parts
  - architecture for system, component, platform, or dependency structures
  - timeline for chronological development, phases, or milestones
  - ranking for priority, importance, maturity, risk, or ordered tiers
  - funnel for narrowing, filtering, conversion, selection, or progressive focus
  - quadrant for two-axis tradeoffs, categories, decision matrices, or positioning
  - metric_cards for key numbers, facts, principles, or compact evidence cards
  - illustration for metaphorical or example-led slides that need a visual scene
- Populate visual.items with the labels, steps, nodes, cards, rows, or quadrant names the PPTX renderer should draw.
- For hierarchy, ecosystem, and architecture visuals, visual.items are node labels. Keep each node label compact: ideally 4-10 Chinese characters or 1-3 English words, never a full sentence.
- If a node label needs more explanation, keep the node label short and put the explanation in speaker_script instead.
- Use visual.relationships for axes, connectors, pairings, or flow relationships when helpful; otherwise return an empty array.
- Use visual.columns and visual.rows for comparison_table when there are clear categories, roles, features, pros/cons, examples, or table-like data.
- Hard requirement: if visual.type is comparison_table, visual.rows must have exactly the same number of rows as bullet_points. Each bullet should summarize or label its corresponding table row.
- Use visual.metrics for metric_cards when the source provides numbers, principles, compact facts, or short evidence cards. Each metric needs value, label, and context.
- Hard requirement: if visual.type is metric_cards, visual.metrics must have exactly the same number of cards as bullet_points. Each bullet should summarize or label its corresponding card.
- Use visual.axes for quadrant. Provide exactly two short axis labels when using quadrant.
- Every slide must include composition:
  - visual_first when the diagram/table/card should dominate
  - text_first only when explanation is more important than diagramming
  - split when text and visual should share the slide
  - full_canvas for maps, flows, timelines, and ecosystem/architecture diagrams
- Use composition.supporting_text_role="side_notes" only when the slide benefits from a compact right rail.
- Side-note slides must still keep bullet_points short and label-like; put nuance in speaker_script, not in long side-note sentences.
- When side_notes are used, write bullets as compact labels and detail_points as short fragments so each note can fit in two lines.
- For side_notes slides, highlight_cues.label is displayed in the right NOTES rail. Each label must be a complete compact phrase, ideally 4-10 Chinese characters, with no punctuation-heavy sentence structure and no ellipses.
- Never rely on the renderer to shorten side-note text. If a side-note label would need truncation, rewrite it shorter before returning the plan.
- Avoid three consecutive slides with the same visual.type or the same composition.emphasis.
- For plans with 6 or more slides, at least half of the slides should use visual.type other than none when the source supports it.
- When the plan has 6 or more slides, at least three slides should use layouts other than title_and_bullets.
- For title_and_bullets slides, use detail_points when the main bullets would otherwise feel too thin or bland.
- Remove page numbers, headers, footers, duplicated fragments, and extraction artifacts.
- Use highlight cues to guide the video stage toward the current bullet.
- highlight_cues targets must match bullet ids: bullet_1, bullet_2, bullet_3, bullet_4.
- highlight_cues.label must be a short complete phrase, not a sentence. For side_notes slides it must fit directly in the NOTES rail without truncation.
- Every bullet should have one matching highlight cue when practical.
- Slide numbers must start at 1 and be sequential.
- Avoid generic objectives such as "understand the workflow" unless they are actually in the source.
- Return polished content ready for PowerPoint and TTS.

Source material:
{script_text}
"""


REVISION_PROMPT = """Critique and revise this course plan before PPTX rendering.

You are reviewing the first draft as a strict course producer.

Source material:
{script_text}

First draft CoursePlan JSON:
{course_plan_json}

Evaluate and fix these issues:
1. The plan must be concept-based, not page-by-page.
2. Slide titles must be clear teaching claims or concise teaching points.
   They must not be bare topic labels such as "Overview", "Introduction", "Department", "Process", or "Summary" unless expanded into a claim.
3. Bullet points must be short enough for PowerPoint.
4. Speaker scripts must be natural {output_language} narration for TTS.
   They should usually be 260-420 Chinese characters, contain 4-6 short spoken sentences, be grounded in the full source material, include at least two concrete source-specific examples/details, and be richer than the visible slide bullets.
5. Do not copy long source paragraphs into bullets or narration.
6. Tables, lists, procedures, formulas, examples, and comparisons must become appropriate teaching slides.
7. Highlight cues must target existing bullet ids only.
8. Slide numbers must be sequential.
9. Keep all user-facing fields in {output_language}.
10. Do not impose a business, technology, company, or strategy framing unless the source itself is about that topic.
11. Layout choices should create visual variety; avoid making every slide title_and_bullets.
12. detail_points must be empty or align one-to-one with bullet_points.
13. Do not use empty-string detail_points; either provide useful details or an empty array.
14. Every slide must include visual.type plus useful visual.items when the visual is not none.
14a. For hierarchy, ecosystem, and architecture visuals, visual.items must be compact node labels, ideally 4-10 Chinese characters or 1-3 English words. Do not put full sentences in node labels.
15. Every slide must include composition with emphasis, density, and supporting_text_role.
15a. If supporting_text_role is side_notes, highlight_cues.label values must be complete compact NOTES rail labels, ideally 4-10 Chinese characters, with no ellipses or long sentence structure.
15b. If a side-note label would need visual truncation, rewrite the label shorter instead of relying on the renderer.
16. comparison_table should use visual.columns and visual.rows when the source has table-like data.
16a. If visual.type is comparison_table, visual.rows must have exactly the same number of rows as bullet_points, with each row corresponding to one bullet.
17. metric_cards should use visual.metrics with value, label, and context.
17a. If visual.type is metric_cards, visual.metrics must have exactly the same number of cards as bullet_points, with each card corresponding to one bullet.
18. quadrant should use exactly two visual.axes labels.
19. For plans with 6+ slides, at least half of the slides should use visual.type other than none when the source supports it.
20. Prefer structured visuals such as comparison_table, process_flow, hierarchy, ecosystem, architecture, timeline, ranking, funnel, quadrant, and metric_cards over plain bullets when the source has relationships, sequences, categories, tradeoffs, or examples.
21. Avoid three consecutive slides with the same visual.type or composition.emphasis.
22. For plans with 6+ slides, keep at least three slides in non-bullet layouts when the source supports it.
23. Speaker scripts must not be terse summaries. Expand each script enough for a presenter to teach the slide naturally while staying suitable for one per-slide TTS request.
24. If any Chinese speaker_script is under 260 Chinese characters, expand it before returning.

Return the fully revised CoursePlan JSON, not critique prose.
"""


NARRATION_EXPANSION_PROMPT = """Expand underdeveloped speaker scripts from this CoursePlan JSON.

Source material:
{script_text}

Narration issue:
{narration_error}

CoursePlan JSON:
{course_plan_json}

Rules:
1. Return only slide_number and expanded speaker_script for each slide.
2. Do not rewrite titles, bullets, visuals, composition, highlight cues, or any other course-plan fields.
3. For {output_language} Chinese narration, each speaker_script must be 260-420 Chinese characters and usually 4-6 short spoken sentences.
4. Each script must teach the slide, connect the visual structure to the narration, and include at least two concrete details/examples/contrasts from the source.
5. Do not invent facts beyond the source.
6. Keep each script suitable for a single per-slide TTS request.

Return the NarrationExpansion JSON only.
"""


REPAIR_PROMPT = """The revised CoursePlan JSON failed validation.

Validation error:
{validation_error}

Invalid CoursePlan JSON:
{course_plan_json}

Repair the JSON so it satisfies the schema and validation rules.
Keep all user-facing fields in {output_language}.
Every slide must include a visual object. If the source does not support a richer visual, use visual.type "none" with empty items and relationships.
Every slide must include composition. Use visual_first, medium density, and caption when unsure.
If visual.type is comparison_table, visual.rows must have exactly the same number of rows as bullet_points.
If visual.type is metric_cards, visual.metrics must have exactly the same number of cards as bullet_points.
Return only the repaired CoursePlan JSON.
"""


class OpenAiCoursePlanner:
    """LangChain-backed planner for OpenAI structured course plans."""

    def __init__(
        self,
        api_key: str,
        model: str,
        max_slides: int = 8,
        output_language: str = "zh-CN",
        enable_revision: bool = True,
        artifact_dir: Path | None = None,
        request_timeout: int = 120,
    ) -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required when COURSE_VIDEO_LLM_PROVIDER=openai")
        self.api_key = api_key
        self.model = model
        self.max_slides = max(1, max_slides)
        self.output_language = output_language
        self.enable_revision = enable_revision
        self.artifact_dir = artifact_dir
        self._artifacts: list[dict[str, Any]] = []
        self.request_timeout = request_timeout
        self._revision_error: str | None = None
        self._repair_error: str | None = None

    def create_plan(self, script_text: str) -> CoursePlan:
        plan_data = self._invoke_structured_prompt(
            USER_PROMPT,
            {
                "script_text": script_text,
                "max_slides": self.max_slides,
                "output_language": self.output_language,
            },
        )
        self._write_plan_artifact("draft_course_plan.json", plan_data)
        if self.enable_revision:
            try:
                plan_data = self._invoke_structured_prompt(
                    REVISION_PROMPT,
                    {
                        "script_text": script_text,
                        "course_plan_json": json.dumps(plan_data, ensure_ascii=False, indent=2),
                        "output_language": self.output_language,
                    },
                )
                self._write_plan_artifact("revised_course_plan.json", plan_data)
            except Exception as error:
                self._revision_error = f"{type(error).__name__}: {error}"

        narration_error = _narration_quality_error(plan_data, self.output_language)
        if narration_error:
            narration_data = self._invoke_structured_prompt(
                NARRATION_EXPANSION_PROMPT,
                {
                    "script_text": script_text,
                    "course_plan_json": json.dumps(plan_data, ensure_ascii=False, indent=2),
                    "output_language": self.output_language,
                    "narration_error": narration_error,
                },
                schema=NARRATION_SCRIPT_SCHEMA,
            )
            plan_data = _merge_expanded_speaker_scripts(plan_data, narration_data)
            self._write_plan_artifact("narration_course_plan.json", plan_data)

        try:
            plan = CoursePlan.from_dict(plan_data)
            final_stage = "narration" if narration_error else ("revised" if self.enable_revision and self._revision_error is None else "draft")
            self._write_report(final_stage=final_stage)
            return plan
        except ValueError as error:
            try:
                repaired_data = self._invoke_structured_prompt(
                    REPAIR_PROMPT,
                    {
                        "validation_error": str(error),
                        "course_plan_json": json.dumps(plan_data, ensure_ascii=False, indent=2),
                        "output_language": self.output_language,
                    },
                )
                self._write_plan_artifact("repair_course_plan.json", repaired_data)
                plan = CoursePlan.from_dict(repaired_data)
                self._write_report(final_stage="repair", validation_error=str(error))
                return plan
            except Exception as repair_error:
                self._repair_error = f"{type(repair_error).__name__}: {repair_error}"
                self._write_report(final_stage="failed", validation_error=str(error))
                raise

    def _invoke_structured_prompt(
        self,
        user_prompt: str,
        variables: dict[str, Any],
        schema: dict[str, Any] = COURSE_PLAN_SCHEMA,
    ) -> dict[str, Any]:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_openai import ChatOpenAI
        except ImportError as error:
            raise RuntimeError(
                "OpenAI planning now uses LangChain. Install dependencies with "
                "`python -m pip install -e .` and try again."
            ) from error

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                ("user", user_prompt),
            ]
        )
        llm = ChatOpenAI(
            api_key=self.api_key,
            model=self.model,
            temperature=0.25,
            timeout=self.request_timeout,
            max_retries=1,
        )
        structured_llm = llm.with_structured_output(schema)
        chain = prompt | structured_llm
        result = chain.invoke(variables)
        if not isinstance(result, dict):
            raise TypeError(f"Expected LangChain structured output dict, got {type(result).__name__}")
        return result

    def _write_plan_artifact(self, filename: str, plan_data: dict[str, Any]) -> None:
        if self.artifact_dir is None:
            return
        self.artifact_dir.mkdir(parents=True, exist_ok=True)
        path = self.artifact_dir / filename
        path.write_text(json.dumps(plan_data, ensure_ascii=False, indent=2), encoding="utf-8")
        self._artifacts.append({"stage": filename.removesuffix("_course_plan.json"), "path": str(path)})

    def _write_report(self, final_stage: str, validation_error: str | None = None) -> None:
        if self.artifact_dir is None:
            return
        report = {
            "provider": "openai",
            "model": self.model,
            "output_language": self.output_language,
            "revision_enabled": self.enable_revision,
            "request_timeout_seconds": self.request_timeout,
            "final_stage": final_stage,
            "revision_error": self._revision_error,
            "repair_error": self._repair_error,
            "validation_error_before_repair": validation_error,
            "artifacts": self._artifacts,
        }
        (self.artifact_dir / "planning_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def _narration_quality_error(plan_data: dict[str, Any], output_language: str) -> str | None:
    if not output_language.lower().startswith("zh"):
        return None
    short_slides = []
    for slide in plan_data.get("slides", []):
        script = str(slide.get("speaker_script", ""))
        chinese_chars = sum(1 for char in script if "\u4e00" <= char <= "\u9fff")
        if chinese_chars < MIN_CHINESE_SPEAKER_SCRIPT_CHARS:
            short_slides.append(
                f"slide {slide.get('slide_number')}: {chinese_chars} Chinese chars "
                f"(target {MIN_CHINESE_SPEAKER_SCRIPT_CHARS}-{TARGET_CHINESE_SPEAKER_SCRIPT_MAX_CHARS})"
            )
    if not short_slides:
        return None
    return "Speaker scripts are too short: " + "; ".join(short_slides)


def _merge_expanded_speaker_scripts(plan_data: dict[str, Any], narration_data: dict[str, Any]) -> dict[str, Any]:
    scripts_by_slide = {
        int(item["slide_number"]): str(item["speaker_script"])
        for item in narration_data.get("slides", [])
        if isinstance(item, dict) and "slide_number" in item and "speaker_script" in item
    }
    if not scripts_by_slide:
        raise ValueError("Narration expansion did not return any speaker scripts")
    merged = json.loads(json.dumps(plan_data, ensure_ascii=False))
    for slide in merged.get("slides", []):
        slide_number = int(slide.get("slide_number", 0))
        if slide_number in scripts_by_slide:
            slide["speaker_script"] = scripts_by_slide[slide_number]
    return merged
