from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE
from pptx.util import Inches, Pt

from ..models import CoursePlan, Slide


SLIDE_WIDTH = Inches(16)
SLIDE_HEIGHT = Inches(9)
BG = RGBColor(251, 250, 247)
PANEL = RGBColor(239, 246, 244)
INK = RGBColor(31, 41, 51)
MUTED = RGBColor(92, 102, 112)
ACCENT = RGBColor(31, 122, 104)
HIGHLIGHT = RGBColor(249, 115, 22)


class PptxSlideRenderer:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def render(self, course_plan: CoursePlan) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        presentation = Presentation()
        presentation.slide_width = SLIDE_WIDTH
        presentation.slide_height = SLIDE_HEIGHT

        _remove_default_slide(presentation)
        _add_title_slide(presentation, course_plan)
        for slide_model in course_plan.slides:
            _add_content_slide(presentation, course_plan.course_title, slide_model)

        deck_path = self.output_dir / _deck_filename(course_plan.course_title)
        presentation.save(deck_path)
        return deck_path


def _remove_default_slide(presentation: Presentation) -> None:
    if presentation.slides:
        slide_id = presentation.slides._sldIdLst[0]
        presentation.slides._sldIdLst.remove(slide_id)


def _add_title_slide(presentation: Presentation, course_plan: CoursePlan) -> None:
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    _paint_background(slide)
    _add_accent_bar(slide)
    _add_textbox(
        slide,
        "COURSE VIDEO",
        left=0.95,
        top=0.75,
        width=2.5,
        height=0.3,
        font_size=11,
        bold=True,
        color=ACCENT,
    )
    _add_textbox(
        slide,
        course_plan.course_title,
        left=0.9,
        top=1.6,
        width=12.8,
        height=1.3,
        font_size=38,
        bold=True,
        color=INK,
    )
    _add_textbox(
        slide,
        course_plan.audience or "Course learners",
        left=0.95,
        top=3.0,
        width=10.5,
        height=0.45,
        font_size=15,
        color=MUTED,
    )
    _add_summary_panel(slide, course_plan)
    objective_text = "\n".join(f"- {objective}" for objective in course_plan.learning_objectives[:5])
    _add_textbox(
        slide,
        objective_text,
        left=1.05,
        top=4.1,
        width=11.2,
        height=2.2,
        font_size=20,
        color=INK,
    )


def _add_content_slide(presentation: Presentation, course_title: str, slide_model: Slide) -> None:
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    _paint_background(slide)
    _add_accent_bar(slide)
    _add_textbox(
        slide,
        course_title,
        left=0.9,
        top=0.55,
        width=11.8,
        height=0.35,
        font_size=13,
        color=MUTED,
    )
    _add_textbox(
        slide,
        slide_model.title,
        left=0.9,
        top=1.15,
        width=13.1,
        height=0.85,
        font_size=30,
        bold=True,
        color=INK,
    )
    layout = _choose_content_layout(slide_model)
    if layout == "comparison":
        _add_comparison_layout(slide, slide_model)
    elif layout == "ranking":
        _add_ranking_layout(slide, slide_model)
    elif layout == "takeaway":
        _add_takeaway_layout(slide, slide_model)
    else:
        _add_bullets(slide, slide_model)
    _add_speaker_notes(slide, slide_model.speaker_script)
    _add_page_marker(slide, slide_model.slide_number)


def _paint_background(slide) -> None:
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def _add_accent_bar(slide) -> None:
    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.18), SLIDE_HEIGHT)
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()


def _add_bullets(slide, slide_model: Slide) -> None:
    top = 2.45
    for index, bullet in enumerate(slide_model.bullet_points[:4], start=1):
        y = top + (index - 1) * 1.0
        dot = slide.shapes.add_shape(9, Inches(1.0), Inches(y + 0.12), Inches(0.12), Inches(0.12))
        dot.fill.solid()
        dot.fill.fore_color.rgb = HIGHLIGHT
        dot.line.fill.background()
        _add_textbox(
            slide,
            bullet,
            left=1.3,
            top=y,
            width=12.3,
            height=0.7,
            font_size=21,
            color=INK,
        )

    if slide_model.highlight_cues:
        cue = slide_model.highlight_cues[0]
        target_index = _target_index(cue.target)
        if target_index is not None:
            y = top + (target_index - 1) * 1.0 - 0.08
            highlight = slide.shapes.add_shape(1, Inches(1.2), Inches(y), Inches(12.8), Inches(0.82))
            highlight.fill.background()
            highlight.line.color.rgb = HIGHLIGHT
            highlight.line.width = Pt(2.5)


def _add_takeaway_layout(slide, slide_model: Slide) -> None:
    panel = slide.shapes.add_shape(1, Inches(0.9), Inches(2.25), Inches(4.35), Inches(4.8))
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = ACCENT
    panel.line.width = Pt(1)
    _add_textbox(
        slide,
        "核心结论",
        left=1.18,
        top=2.55,
        width=1.7,
        height=0.35,
        font_size=15,
        bold=True,
        color=ACCENT,
    )
    primary = slide_model.bullet_points[0] if slide_model.bullet_points else slide_model.title
    _add_textbox(
        slide,
        primary,
        left=1.18,
        top=3.1,
        width=3.65,
        height=1.45,
        font_size=24,
        bold=True,
        color=INK,
    )
    _add_textbox(
        slide,
        _shorten(slide_model.speaker_script, 120),
        left=1.18,
        top=4.85,
        width=3.65,
        height=1.25,
        font_size=13,
        color=MUTED,
    )

    for index, bullet in enumerate(slide_model.bullet_points[1:4], start=1):
        y = 2.55 + (index - 1) * 1.25
        _add_textbox(
            slide,
            f"{index:02d}",
            left=6.0,
            top=y,
            width=0.45,
            height=0.3,
            font_size=12,
            bold=True,
            color=HIGHLIGHT,
        )
        _add_textbox(
            slide,
            bullet,
            left=6.55,
            top=y - 0.04,
            width=7.2,
            height=0.55,
            font_size=20,
            color=INK,
        )


def _add_summary_panel(slide, course_plan: CoursePlan) -> None:
    count = len(course_plan.slides)
    panel = slide.shapes.add_shape(1, Inches(12.1), Inches(1.55), Inches(2.5), Inches(4.8))
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.fill.background()
    _add_textbox(slide, "SLIDES", 12.45, 2.1, 1.3, 0.25, 10, MUTED, bold=True)
    _add_textbox(slide, str(count), 12.45, 2.45, 1.2, 0.7, 34, ACCENT, bold=True)
    _add_textbox(slide, "OUTPUT", 12.45, 3.55, 1.3, 0.25, 10, MUTED, bold=True)
    _add_textbox(slide, "PPTX\nTTS\nMP4", 12.45, 3.9, 1.6, 1.3, 18, INK)


def _add_comparison_layout(slide, slide_model: Slide) -> None:
    items = [_split_comparison_item(item) for item in slide_model.bullet_points[:4]]
    left = 0.95
    top = 2.35
    row_height = 0.95
    _add_textbox(slide, "对象", left, top - 0.42, 2.6, 0.28, 12, ACCENT, bold=True)
    _add_textbox(slide, "关键要点", left + 3.1, top - 0.42, 9.0, 0.28, 12, ACCENT, bold=True)
    for index, (label, detail) in enumerate(items):
        y = top + index * row_height
        band = slide.shapes.add_shape(1, Inches(left), Inches(y), Inches(12.8), Inches(0.72))
        band.fill.solid()
        band.fill.fore_color.rgb = PANEL if index % 2 == 0 else BG
        band.line.color.rgb = RGBColor(218, 226, 224)
        band.line.width = Pt(0.5)
        _add_textbox(slide, label, left + 0.25, y + 0.12, 2.5, 0.36, 16, INK, bold=True)
        _add_textbox(slide, detail, left + 3.1, y + 0.12, 8.9, 0.36, 16, INK)


def _add_ranking_layout(slide, slide_model: Slide) -> None:
    left = 0.95
    top = 2.35
    for index, bullet in enumerate(slide_model.bullet_points[:4], start=1):
        y = top + (index - 1) * 0.98
        marker = slide.shapes.add_shape(9, Inches(left), Inches(y), Inches(0.52), Inches(0.52))
        marker.fill.solid()
        marker.fill.fore_color.rgb = HIGHLIGHT if index == 1 else ACCENT
        marker.line.fill.background()
        _add_textbox(slide, str(index), left + 0.13, y + 0.11, 0.25, 0.2, 12, RGBColor(255, 255, 255), bold=True)
        _add_textbox(slide, bullet, left + 0.8, y - 0.02, 11.8, 0.55, 21, INK, bold=index == 1)


def _choose_content_layout(slide_model: Slide) -> str:
    joined = " ".join(slide_model.bullet_points).lower()
    comparison_like = sum(1 for item in slide_model.bullet_points if ":" in item or "：" in item)
    if comparison_like >= 2:
        return "comparison"
    if any(token in joined for token in ["tier", "排名", "第一", "第二", "第三", "top "]):
        return "ranking"
    if slide_model.slide_number % 3 == 0:
        return "takeaway"
    return "bullets"


def _split_comparison_item(item: str) -> tuple[str, str]:
    for separator in ("：", ":"):
        if separator in item:
            label, detail = item.split(separator, 1)
            return label.strip() or "要点", detail.strip() or item.strip()
    words = item.split(maxsplit=1)
    if len(words) == 2 and len(words[0]) <= 18:
        return words[0], words[1]
    return "要点", item


def _add_speaker_notes(slide, speaker_script: str) -> None:
    notes = slide.notes_slide.notes_text_frame
    notes.clear()
    notes.text = speaker_script


def _add_page_marker(slide, slide_number: int) -> None:
    box = slide.shapes.add_textbox(Inches(14.55), Inches(8.25), Inches(0.7), Inches(0.25))
    frame = box.text_frame
    frame.margin_left = 0
    frame.margin_right = 0
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.RIGHT
    run = paragraph.add_run()
    run.text = f"{slide_number:02d}"
    run.font.size = Pt(10)
    run.font.color.rgb = MUTED


def _add_textbox(
    slide,
    text: str,
    left: float,
    top: float,
    width: float,
    height: float,
    font_size: int,
    color: RGBColor,
    bold: bool = False,
) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(0.02)
    frame.margin_right = Inches(0.02)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    for run in paragraph.runs:
        run.font.name = "Microsoft YaHei"
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color


def _shorten(text: str, max_chars: int) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 1].rstrip() + "..."


def _target_index(target: str) -> int | None:
    if not target.startswith("bullet_"):
        return None
    try:
        return int(target.split("_", 1)[1])
    except ValueError:
        return None


def _deck_filename(course_title: str) -> str:
    safe = "".join(char if char.isalnum() else "-" for char in course_title.lower()).strip("-")
    safe = "-".join(part for part in safe.split("-") if part)
    return f"{safe[:48] or 'course-video-deck'}.pptx"
