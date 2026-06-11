from __future__ import annotations

import json
from typing import Any

from ..http_client import post_json
from ..models import CoursePlan


class OpenAiCoursePlanner:
    def __init__(self, api_key: str, model: str, max_slides: int = 8) -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required when COURSE_VIDEO_LLM_PROVIDER=openai")
        self.api_key = api_key
        self.model = model
        self.max_slides = max(1, max_slides)

    def create_plan(self, script_text: str) -> CoursePlan:
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a senior Chinese instructional designer. Convert teaching scripts "
                        "into concise course slide plans. Return only valid JSON matching the requested schema."
                    ),
                },
                {
                    "role": "user",
                    "content": _build_prompt(script_text, self.max_slides),
                },
            ],
            "temperature": 0.4,
            "response_format": {"type": "json_object"},
        }
        response = post_json(
            "https://api.openai.com/v1/chat/completions",
            payload,
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
        content = response["choices"][0]["message"]["content"]
        return CoursePlan.from_dict(_load_json_object(content))


def _build_prompt(script_text: str, max_slides: int) -> str:
    return f"""Create a course plan for a Chinese course explanation video.

Requirements:
- Use at most {max_slides} slides.
- Keep slide titles short and presentation-friendly.
- Use Chinese for slide titles, bullet points, and speaker scripts.
- Each slide must include 2-4 bullet points.
- Speaker scripts should sound natural for Chinese TTS narration.
- Add highlight cues for important bullet points using targets like bullet_1, bullet_2.
- highlight_cues start_ratio/end_ratio values must be between 0 and 1.

Return JSON with this exact shape:
{{
  "course_title": "string",
  "audience": "string",
  "learning_objectives": ["string"],
  "slides": [
    {{
      "slide_number": 1,
      "title": "string",
      "layout": "title_and_bullets",
      "bullet_points": ["string"],
      "speaker_script": "string",
      "visual_notes": "string",
      "highlight_cues": [
        {{"start_ratio": 0.0, "end_ratio": 0.35, "target": "bullet_1", "label": "string"}}
      ]
    }}
  ]
}}

Course script:
{script_text}
"""


def _load_json_object(content: str) -> dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        return json.loads(content[start : end + 1])
