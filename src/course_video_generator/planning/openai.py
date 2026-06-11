from __future__ import annotations

from typing import Any

from ..models import CoursePlan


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
                        "enum": ["title_and_bullets"],
                    },
                    "bullet_points": {
                        "type": "array",
                        "minItems": 2,
                        "maxItems": 4,
                        "items": {"type": "string"},
                    },
                    "speaker_script": {
                        "type": "string",
                        "description": "Natural narration script for this slide.",
                    },
                    "visual_notes": {
                        "type": "string",
                        "description": "How the slide should visually guide attention.",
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
                                "label": {"type": "string"},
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
                    "visual_notes",
                    "highlight_cues",
                ],
            },
        },
    },
    "required": ["course_title", "audience", "learning_objectives", "slides"],
}


SYSTEM_PROMPT = """You are a senior instructional designer and course video producer.

Your job is to transform source material into a high-quality PPT-style course video plan.
Do not dump source paragraphs into slides. Teach the material.
Create a coherent learning flow with concise slide titles, clean bullet points, natural narration, and highlight cues.
"""


USER_PROMPT = """Create a course plan for a course explanation video.

Planning rules:
- Use at most {max_slides} slides.
- Generate all user-facing outputs in this language: {output_language}.
- This language applies to course_title, audience, learning_objectives, slide titles, bullet points, speaker scripts, visual notes, and highlight labels.
- If the source material is in another language, translate and teach it naturally in {output_language}; do not preserve the source language by default.
- Keep company names, product names, and technical terms in their common industry form when translation would reduce clarity.
- Prefer concept grouping over page-by-page summarization.
- Each slide needs 2-4 concise bullet points.
- Bullet points should be short enough to fit on a PPT slide.
- Speaker scripts should sound like a teacher explaining the slide, not like copied source text.
- Use highlight cues to guide the video stage toward the current bullet.
- highlight_cues targets must match bullet ids: bullet_1, bullet_2, bullet_3, bullet_4.
- Slide numbers must start at 1 and be sequential.

Source material:
{script_text}
"""


class OpenAiCoursePlanner:
    """LangChain-backed planner for OpenAI structured course plans."""

    def __init__(self, api_key: str, model: str, max_slides: int = 8, output_language: str = "zh-CN") -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required when COURSE_VIDEO_LLM_PROVIDER=openai")
        self.api_key = api_key
        self.model = model
        self.max_slides = max(1, max_slides)
        self.output_language = output_language

    def create_plan(self, script_text: str) -> CoursePlan:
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
                ("user", USER_PROMPT),
            ]
        )
        llm = ChatOpenAI(
            api_key=self.api_key,
            model=self.model,
            temperature=0.25,
        )
        structured_llm = llm.with_structured_output(COURSE_PLAN_SCHEMA)
        chain = prompt | structured_llm
        result = chain.invoke(
            {
                "script_text": script_text,
                "max_slides": self.max_slides,
                "output_language": self.output_language,
            }
        )
        if not isinstance(result, dict):
            raise TypeError(f"Expected LangChain structured output dict, got {type(result).__name__}")
        return CoursePlan.from_dict(result)
