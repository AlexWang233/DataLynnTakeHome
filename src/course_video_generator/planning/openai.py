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
                        "description": "Natural narration script for this slide, suitable for TTS.",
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
You are optimizing for a reviewer who will inspect the PPTX and listen to Chinese narration.
"""


USER_PROMPT = """Create a course plan for a course explanation video.

Planning rules:
- Create 6-10 teaching slides unless the source is very short. Never exceed {max_slides} slides.
- Generate all user-facing outputs in this language: {output_language}.
- This language applies to course_title, audience, learning_objectives, slide titles, bullet points, speaker scripts, visual notes, and highlight labels.
- If the source material is in another language, translate and teach it naturally in {output_language}; do not preserve the source language by default.
- Keep company names, product names, and technical terms in their common industry form when translation would reduce clarity.
- Prefer concept grouping over page-by-page summarization. Never create slides named after page numbers.
- Each slide must teach exactly one clear idea or claim.
- Slide titles should be claims or teaching points, not vague labels.
- Each slide needs 2-4 concise bullet points. Each bullet should be under 32 Chinese characters or 14 English words.
- Do not copy full source sentences into bullets. Rewrite, compress, and structure.
- Speaker scripts should be 80-160 Chinese characters when {output_language} is Chinese, with natural pauses and a teaching tone.
- Speaker scripts must explain the bullets rather than simply reading them.
- If source tables appear, turn them into either a comparison slide or concise takeaways.
- Remove page numbers, headers, footers, duplicated fragments, and extraction artifacts.
- Use highlight cues to guide the video stage toward the current bullet.
- highlight_cues targets must match bullet ids: bullet_1, bullet_2, bullet_3, bullet_4.
- Every bullet should have one matching highlight cue when practical.
- Slide numbers must start at 1 and be sequential.
- Avoid generic objectives such as "understand the workflow" unless they are actually in the source.
- Return polished content ready for PowerPoint and TTS.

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
