from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass, field

from ..models import CoursePlan, Slide


BARE_TITLE_WORDS = {
    "overview",
    "introduction",
    "summary",
    "process",
    "workflow",
    "department",
    "departments",
    "role",
    "roles",
    "concept",
    "concepts",
    "definition",
    "definitions",
    "导入",
    "介绍",
    "概览",
    "总结",
    "流程",
    "部门",
    "角色",
    "概念",
    "定义",
}


@dataclass(frozen=True)
class PlanQualityReport:
    passed: bool
    score: int
    warnings: list[str] = field(default_factory=list)
    blocking_issues: list[str] = field(default_factory=list)
    visual_type_counts: dict[str, int] = field(default_factory=dict)
    composition_counts: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def evaluate_course_plan(course_plan: CoursePlan) -> PlanQualityReport:
    warnings: list[str] = []
    blocking_issues: list[str] = []
    slides = course_plan.slides
    visual_types = [slide.visual.type for slide in slides]
    compositions = [slide.composition.emphasis for slide in slides]

    if len(slides) >= 6:
        non_plain = sum(1 for visual_type in visual_types if visual_type != "none")
        if non_plain < len(slides) // 2:
            warnings.append(
                f"Only {non_plain}/{len(slides)} slides use structured visuals; the deck may still feel bullet-heavy."
            )

    if _longest_run(visual_types) >= 3:
        warnings.append("Three or more consecutive slides use the same visual.type.")
    if _longest_run(compositions) >= 3:
        warnings.append("Three or more consecutive slides use the same composition emphasis.")

    for slide in slides:
        warnings.extend(_slide_warnings(slide))

    score = max(0, 100 - len(warnings) * 8 - len(blocking_issues) * 20)
    return PlanQualityReport(
        passed=not blocking_issues and score >= 70,
        score=score,
        warnings=warnings,
        blocking_issues=blocking_issues,
        visual_type_counts=dict(Counter(visual_types)),
        composition_counts=dict(Counter(compositions)),
    )


def _slide_warnings(slide: Slide) -> list[str]:
    warnings: list[str] = []
    title = slide.title.strip()
    normalized_title = title.strip("：: -").lower()
    if normalized_title in BARE_TITLE_WORDS:
        warnings.append(f"Slide {slide.slide_number} title looks like a topic label: {title!r}.")
    if len(title.split()) <= 2 and all(ord(char) < 128 for char in title):
        warnings.append(f"Slide {slide.slide_number} title may be too label-like: {title!r}.")

    visual = slide.visual
    if visual.type != "none" and not _has_visual_payload(slide):
        warnings.append(f"Slide {slide.slide_number} uses {visual.type} but has no structured visual payload.")
    if visual.type == "comparison_table" and not (visual.columns and visual.rows):
        warnings.append(f"Slide {slide.slide_number} comparison_table should include columns and rows.")
    if visual.type == "metric_cards" and not visual.metrics:
        warnings.append(f"Slide {slide.slide_number} metric_cards should include metrics.")
    if visual.type == "quadrant" and len(visual.axes) != 2:
        warnings.append(f"Slide {slide.slide_number} quadrant should include exactly two axes.")
    if visual.type == "none" and len(slide.bullet_points) >= 4 and not slide.detail_points:
        warnings.append(f"Slide {slide.slide_number} is a dense plain-text slide without detail structure.")
    return warnings


def _has_visual_payload(slide: Slide) -> bool:
    visual = slide.visual
    return bool(
        visual.items
        or visual.relationships
        or visual.columns
        or visual.rows
        or visual.metrics
        or visual.axes
        or visual.note.strip()
    )


def _longest_run(values: list[str]) -> int:
    longest = 0
    current = 0
    previous = None
    for value in values:
        if value == previous:
            current += 1
        else:
            current = 1
            previous = value
        longest = max(longest, current)
    return longest
