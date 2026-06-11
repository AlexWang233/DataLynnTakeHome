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
