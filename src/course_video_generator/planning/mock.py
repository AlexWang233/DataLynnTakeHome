from __future__ import annotations

import re

from ..models import CoursePlan, HighlightCue, Slide


MOCK_MAX_SLIDES = 6
MOCK_BULLET_MAX_CHARS = 44
MOCK_TITLE_MAX_CHARS = 18


class MockCoursePlanner:
    """Deterministic planner for local smoke tests without LLM calls."""

    def __init__(self, max_slides: int = MOCK_MAX_SLIDES, output_language: str = "zh-CN") -> None:
        self.max_slides = max(1, max_slides)
        self.output_language = output_language

    def create_plan(self, script_text: str) -> CoursePlan:
        paragraphs = _split_paragraphs(script_text)
        title = _extract_title(paragraphs)
        content = [paragraph for paragraph in paragraphs if not paragraph.startswith("#")]
        chunks = _chunk_paragraphs(content, self.max_slides)

        slides = []
        for index, chunk in enumerate(chunks, start=1):
            bullets = _make_bullets(chunk)
            speaker_script = " ".join(chunk)
            slides.append(
                Slide(
                    slide_number=index,
                    title=_slide_title(index, bullets, self.output_language),
                    layout="title_and_bullets",
                    bullet_points=bullets,
                    speaker_script=speaker_script,
                    highlight_cues=_default_highlights(bullets),
                )
            )

        return CoursePlan(
            course_title=title,
            audience=_audience(self.output_language),
            learning_objectives=_learning_objectives(self.output_language),
            slides=slides,
        )


def _split_paragraphs(script_text: str) -> list[str]:
    return [part.strip() for part in re.split(r"\n\s*\n", script_text) if part.strip()]


def _extract_title(paragraphs: list[str]) -> str:
    if paragraphs and paragraphs[0].startswith("#"):
        return paragraphs[0].lstrip("#").strip()
    return "AI Course Video Generator"


def _chunk_paragraphs(paragraphs: list[str], max_slides: int) -> list[list[str]]:
    if not paragraphs:
        return [["This course introduces the automated course video generation workflow."]]

    chunk_count = min(max_slides, len(paragraphs))
    chunk_size = max(1, (len(paragraphs) + chunk_count - 1) // chunk_count)
    return [
        paragraphs[index : index + chunk_size]
        for index in range(0, len(paragraphs), chunk_size)
    ][:chunk_count]


def _make_bullets(paragraphs: list[str]) -> list[str]:
    bullets = []
    for paragraph in paragraphs:
        cleaned = re.sub(r"\s+", " ", paragraph).strip()
        sentences = re.split(r"[。！？；?!.]", cleaned)
        first_sentence = next((sentence.strip() for sentence in sentences if sentence.strip()), cleaned)
        bullets.append(first_sentence[:MOCK_BULLET_MAX_CHARS])
    return bullets[:4] or ["Course content summary"]


def _slide_title(index: int, bullets: list[str], output_language: str) -> str:
    if index == 1:
        return "课程导入" if _is_chinese_output(output_language) else "Course Introduction"
    first = bullets[0].replace("：", " ")
    return first[:MOCK_TITLE_MAX_CHARS] or ("课程页面" if _is_chinese_output(output_language) else f"Course Slide {index}")


def _audience(output_language: str) -> str:
    if _is_chinese_output(output_language):
        return "课程学习者和内部培训观众"
    return "Course learners and internal training viewers"


def _learning_objectives(output_language: str) -> list[str]:
    if _is_chinese_output(output_language):
        return [
            "理解课程材料中的核心结构",
            "识别适合幻灯片展示的关键知识点",
            "了解视觉高亮如何引导观众注意力",
        ]
    return [
        "Understand the automated script-to-video workflow",
        "Identify the core stages of slide, narration, and video generation",
        "Recognize how visual highlights guide viewer attention",
    ]


def _default_highlights(bullets: list[str]) -> list[HighlightCue]:
    cues = []
    cue_count = len(bullets)
    for index in range(cue_count):
        start = index / cue_count
        end = (index + 1) / cue_count
        cues.append(
            HighlightCue(
                start_ratio=round(start, 2),
                end_ratio=round(end, 2),
                target=f"bullet_{index + 1}",
                label=bullets[index],
            )
        )
    return cues


def _is_chinese_output(output_language: str) -> bool:
    normalized = output_language.lower()
    return normalized.startswith("zh") or "chinese" in normalized
