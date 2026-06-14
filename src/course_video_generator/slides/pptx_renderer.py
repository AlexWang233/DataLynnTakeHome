from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR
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
CONTENT_LEFT = 0.95
CONTENT_FULL_WIDTH = 12.8
CONTENT_WITH_NOTES_WIDTH = 10.15
NOTES_LEFT = 11.65
NOTES_WIDTH = 2.95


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
    objective_text = "\n".join(f"- {objective}" for objective in course_plan.learning_objectives[:5])
    _add_textbox(
        slide,
        objective_text,
        left=1.05,
        top=4.0,
        width=12.4,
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
        font_size=_title_font_size(slide_model),
        bold=True,
        color=INK,
    )
    layout = _choose_content_layout(slide_model)
    if layout == "comparison":
        _add_comparison_layout(slide, slide_model)
    elif layout == "ranking":
        _add_ranking_layout(slide, slide_model)
    elif layout == "process":
        _add_process_layout(slide, slide_model)
    elif layout == "metric_cards":
        _add_metric_cards_layout(slide, slide_model)
    elif layout == "node_map":
        _add_node_map_layout(slide, slide_model)
    elif layout == "funnel":
        _add_funnel_layout(slide, slide_model)
    elif layout == "quadrant":
        _add_quadrant_layout(slide, slide_model)
    elif layout == "summary":
        _add_summary_layout(slide, slide_model)
    elif layout == "takeaway":
        _add_takeaway_layout(slide, slide_model)
    else:
        _add_bullets(slide, slide_model)
    if slide_model.visual.type != "none" and slide_model.composition.supporting_text_role == "side_notes":
        _add_side_notes(slide, slide_model)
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
    text_width = CONTENT_WITH_NOTES_WIDTH - 0.55 if _has_side_notes(slide_model) else 12.3
    for index, bullet in enumerate(slide_model.bullet_points[:4], start=1):
        detail = _detail_for(slide_model, index)
        y = top + (index - 1) * (1.12 if slide_model.detail_points else 1.0)
        dot = slide.shapes.add_shape(9, Inches(1.0), Inches(y + 0.12), Inches(0.12), Inches(0.12))
        dot.fill.solid()
        dot.fill.fore_color.rgb = HIGHLIGHT
        dot.line.fill.background()
        _add_textbox(
            slide,
            bullet,
            left=1.3,
            top=y,
            width=text_width,
            height=0.7,
            font_size=21,
            color=INK,
        )
        if detail:
            _add_textbox(
                slide,
                detail,
                left=1.42,
                top=y + 0.52,
                width=11.5,
                height=0.36,
                font_size=13,
                color=MUTED,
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
    support_width = 4.85 if _has_side_notes(slide_model) else 7.2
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
            _combine_bullet_and_detail(slide_model, index + 1, bullet),
            left=6.55,
            top=y - 0.04,
            width=support_width,
            height=0.72,
            font_size=18,
            color=INK,
        )


def _add_comparison_layout(slide, slide_model: Slide) -> None:
    if slide_model.visual.columns and slide_model.visual.rows:
        _add_table_layout(slide, slide_model)
        return
    items = [
        _split_comparison_item(item)
        for item in _visual_items(slide_model, max_items=4, combine_details=True)
    ]
    left = CONTENT_LEFT
    top = 2.35
    content_width = _content_width(slide_model)
    row_height = 0.95
    _add_textbox(slide, _visual_title(slide_model, "Object"), left, top - 0.42, 2.6, 0.28, 12, ACCENT, bold=True)
    _add_textbox(slide, "Key Point", left + 3.1, top - 0.42, content_width - 3.7, 0.28, 12, ACCENT, bold=True)
    for index, (label, detail) in enumerate(items):
        y = top + index * row_height
        band = slide.shapes.add_shape(1, Inches(left), Inches(y), Inches(content_width), Inches(0.72))
        band.fill.solid()
        band.fill.fore_color.rgb = PANEL if index % 2 == 0 else BG
        band.line.color.rgb = RGBColor(218, 226, 224)
        band.line.width = Pt(0.5)
        _add_textbox(slide, label, left + 0.25, y + 0.12, 2.5, 0.36, 16, INK, bold=True)
        _add_textbox(slide, detail, left + 3.1, y + 0.12, content_width - 3.65, 0.36, 16, INK)


def _add_table_layout(slide, slide_model: Slide) -> None:
    columns = slide_model.visual.columns[:4]
    rows = [row[: len(columns)] for row in slide_model.visual.rows[:5]]
    if not columns or not rows:
        return
    content_width = _content_width(slide_model)
    left = Inches(CONTENT_LEFT)
    top = Inches(2.3)
    width = Inches(content_width)
    row_count = len(rows) + 1
    available_height = 3.75 if _has_side_notes(slide_model) else 4.45
    row_height = min(1.22, max(0.72, available_height / row_count))
    height = Inches(row_height * row_count)
    table_shape = slide.shapes.add_table(len(rows) + 1, len(columns), left, top, width, height)
    table = table_shape.table
    for table_row in table.rows:
        table_row.height = Inches(row_height)
    for column_index, column in enumerate(columns):
        cell = table.cell(0, column_index)
        _style_table_cell(cell, column, fill=ACCENT, color=RGBColor(255, 255, 255), bold=True)
    for row_index, row in enumerate(rows, start=1):
        for column_index, column in enumerate(columns):
            text = row[column_index] if column_index < len(row) else ""
            fill = PANEL if row_index % 2 else BG
            _style_table_cell(table.cell(row_index, column_index), text, fill=fill, color=INK, bold=column_index == 0)
    if slide_model.visual.note:
        _add_textbox(slide, slide_model.visual.note, 1.0, 7.05, content_width - 0.4, 0.32, 12, MUTED)


def _add_ranking_layout(slide, slide_model: Slide) -> None:
    left = CONTENT_LEFT
    top = 2.35
    text_width = _content_width(slide_model) - 1.0
    for index, bullet in enumerate(_visual_items(slide_model, max_items=4, combine_details=True), start=1):
        y = top + (index - 1) * 0.98
        marker = slide.shapes.add_shape(9, Inches(left), Inches(y), Inches(0.52), Inches(0.52))
        marker.fill.solid()
        marker.fill.fore_color.rgb = HIGHLIGHT if index == 1 else ACCENT
        marker.line.fill.background()
        _add_textbox(slide, str(index), left + 0.13, y + 0.11, 0.25, 0.2, 12, RGBColor(255, 255, 255), bold=True)
        _add_textbox(
            slide,
            bullet,
            left + 0.8,
            y - 0.02,
            text_width,
            0.72,
            19,
            INK,
            bold=index == 1,
        )


def _add_process_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=4)
    count = min(4, len(items))
    left = CONTENT_LEFT
    top = 2.5
    content_width = _content_width(slide_model) - 0.1
    width = content_width / max(1, count)
    for index, bullet in enumerate(items[:count], start=1):
        x = left + (index - 1) * width
        marker = slide.shapes.add_shape(9, Inches(x), Inches(top), Inches(0.54), Inches(0.54))
        marker.fill.solid()
        marker.fill.fore_color.rgb = HIGHLIGHT if index == 1 else ACCENT
        marker.line.fill.background()
        _add_textbox(slide, str(index), x + 0.15, top + 0.11, 0.25, 0.2, 12, RGBColor(255, 255, 255), bold=True)
        if index < count:
            line = slide.shapes.add_shape(1, Inches(x + 0.62), Inches(top + 0.25), Inches(width - 0.75), Inches(0.03))
            line.fill.solid()
            line.fill.fore_color.rgb = ACCENT
            line.line.fill.background()
        _add_textbox(slide, bullet, x, top + 0.85, width - 0.25, 0.65, 18, INK, bold=True)
        detail = _detail_for(slide_model, index)
        if detail:
            _add_textbox(slide, detail, x, top + 1.62, width - 0.25, 0.9, 12, MUTED)


def _add_summary_layout(slide, slide_model: Slide) -> None:
    _add_takeaway_layout(slide, slide_model)


def _add_metric_cards_layout(slide, slide_model: Slide) -> None:
    metrics = slide_model.visual.metrics[:4]
    items = _visual_items(slide_model, max_items=4, combine_details=True)
    left = 0.95
    top = 2.35
    card_width = 6.1
    card_height = 1.45
    card_count = len(metrics) if metrics else len(items)
    for index in range(1, card_count + 1):
        row = (index - 1) // 2
        col = (index - 1) % 2
        x = left + col * 6.55
        y = top + row * 1.75
        card = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(card_width), Inches(card_height))
        card.fill.solid()
        card.fill.fore_color.rgb = PANEL if index != 1 else RGBColor(232, 244, 240)
        card.line.color.rgb = ACCENT if index == 1 else RGBColor(218, 226, 224)
        card.line.width = Pt(1.0 if index == 1 else 0.5)
        if metrics:
            metric = metrics[index - 1]
            _add_textbox(slide, metric.get("value", f"{index:02d}"), x + 0.28, y + 0.2, 1.35, 0.42, 18, HIGHLIGHT, bold=True)
            _add_textbox(slide, metric.get("label", ""), x + 1.75, y + 0.2, card_width - 2.05, 0.36, 15, INK, bold=True)
            _add_textbox(slide, metric.get("context", ""), x + 1.75, y + 0.68, card_width - 2.05, 0.44, 12, MUTED)
        else:
            item = items[index - 1]
            _add_textbox(slide, f"{index:02d}", x + 0.28, y + 0.22, 0.5, 0.28, 12, HIGHLIGHT, bold=True)
            _add_textbox(slide, item, x + 0.9, y + 0.22, card_width - 1.2, 0.86, 17, INK, bold=index == 1)


def _add_node_map_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=6)
    center_label = _visual_title(slide_model, slide_model.title)
    positions = [
        (1.0, 2.45),
        (4.0, 5.35),
        (7.05, 5.55),
        (10.1, 5.35),
        (12.3, 2.45),
        (4.25, 2.0),
    ]
    for x, y in positions[: len(items[:6])]:
        _add_connector(slide, x + 1.22, y + 0.43, 7.3, 3.75)

    center = slide.shapes.add_shape(9, Inches(6.25), Inches(3.25), Inches(2.1), Inches(1.0))
    center.fill.solid()
    center.fill.fore_color.rgb = ACCENT
    center.line.fill.background()
    _add_textbox(slide, _shorten(center_label, 28), 6.52, 3.52, 1.55, 0.34, 13, RGBColor(255, 255, 255), bold=True)

    for index, item in enumerate(items[:6]):
        x, y = positions[index]
        node = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.45), Inches(0.86))
        node.fill.solid()
        node.fill.fore_color.rgb = PANEL
        node.line.color.rgb = RGBColor(204, 217, 214)
        node.line.width = Pt(0.7)
        _add_textbox(slide, item, x + 0.18, y + 0.18, 2.05, 0.38, 13, INK, bold=index == 0)

    if slide_model.visual.note:
        _add_textbox(slide, slide_model.visual.note, 1.0, 6.75, 12.6, 0.38, 12, MUTED)


def _add_funnel_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=5)
    left = 2.05
    top = 2.35
    for index, item in enumerate(items, start=1):
        width = 10.8 - (index - 1) * 1.35
        x = left + (10.8 - width) / 2
        y = top + (index - 1) * 0.76
        layer = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(width), Inches(0.58))
        layer.fill.solid()
        layer.fill.fore_color.rgb = HIGHLIGHT if index == 1 else (ACCENT if index % 2 else PANEL)
        layer.line.fill.background()
        text_color = RGBColor(255, 255, 255) if index in {1, 3, 5} else INK
        _add_textbox(slide, item, x + 0.25, y + 0.13, width - 0.5, 0.28, 13, text_color, bold=index == 1)


def _add_quadrant_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=4, combine_details=True)
    x0 = 1.4
    y0 = 2.35
    width = 11.9
    height = 4.35
    frame = slide.shapes.add_shape(1, Inches(x0), Inches(y0), Inches(width), Inches(height))
    frame.fill.background()
    frame.line.color.rgb = RGBColor(204, 217, 214)
    frame.line.width = Pt(1)
    _add_connector(slide, x0 + width / 2, y0 + 0.15, x0 + width / 2, y0 + height - 0.15)
    _add_connector(slide, x0 + 0.15, y0 + height / 2, x0 + width - 0.15, y0 + height / 2)

    labels = slide_model.visual.axes[:2] or slide_model.visual.relationships[:2]
    if labels:
        _add_textbox(slide, labels[0], x0 + width - 2.4, y0 + height + 0.15, 2.3, 0.28, 11, MUTED)
    if len(labels) > 1:
        _add_textbox(slide, labels[1], x0 - 0.05, y0 - 0.35, 2.3, 0.28, 11, MUTED)

    positions = [
        (x0 + 0.55, y0 + 0.45),
        (x0 + width / 2 + 0.55, y0 + 0.45),
        (x0 + 0.55, y0 + height / 2 + 0.4),
        (x0 + width / 2 + 0.55, y0 + height / 2 + 0.4),
    ]
    for index, item in enumerate(items[:4]):
        x, y = positions[index]
        _add_textbox(slide, item, x, y, width / 2 - 1.0, 0.75, 15, INK, bold=True)


def _choose_content_layout(slide_model: Slide) -> str:
    visual_type = slide_model.visual.type
    visual_map = {
        "comparison_table": "comparison",
        "process_flow": "process",
        "timeline": "process",
        "ranking": "ranking",
        "metric_cards": "metric_cards",
        "hierarchy": "node_map",
        "ecosystem": "node_map",
        "architecture": "node_map",
        "funnel": "funnel",
        "quadrant": "quadrant",
        "illustration": "takeaway",
    }
    if visual_type in visual_map:
        return visual_map[visual_type]

    explicit = slide_model.layout
    if explicit in {"comparison", "ranking", "key_takeaway", "process_steps", "summary", "title_and_bullets"}:
        if explicit == "key_takeaway":
            return "takeaway"
        if explicit == "process_steps":
            return "process"
        if explicit == "summary":
            return "summary"
        if explicit == "title_and_bullets":
            return "bullets"
        return explicit

    joined = " ".join(slide_model.bullet_points).lower()
    comparison_like = sum(1 for item in slide_model.bullet_points if ":" in item or "：" in item)
    if comparison_like >= 2:
        return "comparison"
    if any(token in joined for token in ["tier", "排名", "第一", "第二", "第三", "top "]):
        return "ranking"
    if slide_model.slide_number % 3 == 0:
        return "takeaway"
    return "bullets"


def _detail_for(slide_model: Slide, index: int) -> str:
    if 0 <= index - 1 < len(slide_model.detail_points):
        return slide_model.detail_points[index - 1]
    return ""


def _combine_bullet_and_detail(slide_model: Slide, index: int, bullet: str) -> str:
    detail = _detail_for(slide_model, index)
    if not detail:
        return bullet
    return f"{bullet}: {detail}"


def _split_comparison_item(item: str) -> tuple[str, str]:
    for separator in ("：", ":"):
        if separator in item:
            label, detail = item.split(separator, 1)
            return label.strip() or "要点", detail.strip() or item.strip()
    words = item.split(maxsplit=1)
    if len(words) == 2 and len(words[0]) <= 18:
        return words[0], words[1]
    return "要点", item


def _visual_items(slide_model: Slide, max_items: int, combine_details: bool = False) -> list[str]:
    if slide_model.visual.items:
        return slide_model.visual.items[:max_items]
    if combine_details:
        return [
            _combine_bullet_and_detail(slide_model, index, bullet)
            for index, bullet in enumerate(slide_model.bullet_points[:max_items], start=1)
        ]
    return slide_model.bullet_points[:max_items]


def _visual_title(slide_model: Slide, fallback: str) -> str:
    return slide_model.visual.title.strip() or fallback


def _title_font_size(slide_model: Slide) -> int:
    if slide_model.composition.emphasis == "full_canvas":
        return 26
    if slide_model.composition.density == "high":
        return 27
    return 30


def _has_side_notes(slide_model: Slide) -> bool:
    return slide_model.visual.type != "none" and slide_model.composition.supporting_text_role == "side_notes"


def _content_width(slide_model: Slide) -> float:
    return CONTENT_WITH_NOTES_WIDTH if _has_side_notes(slide_model) else CONTENT_FULL_WIDTH


def _add_side_notes(slide, slide_model: Slide) -> None:
    notes = [
        _combine_bullet_and_detail(slide_model, index, bullet)
        for index, bullet in enumerate(slide_model.bullet_points[:3], start=1)
    ]
    if not notes:
        return
    panel = slide.shapes.add_shape(1, Inches(NOTES_LEFT), Inches(2.35), Inches(NOTES_WIDTH), Inches(4.55))
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(255, 255, 255)
    panel.line.color.rgb = RGBColor(218, 226, 224)
    panel.line.width = Pt(0.5)
    _add_textbox(slide, "NOTES", NOTES_LEFT + 0.25, 2.62, 1.2, 0.25, 11, ACCENT, bold=True)
    for index, note in enumerate(notes, start=1):
        _add_textbox(slide, note, NOTES_LEFT + 0.25, 2.95 + (index - 1) * 1.15, NOTES_WIDTH - 0.5, 0.82, 11, INK, bold=index == 1)


def _style_table_cell(cell, text: str, fill: RGBColor, color: RGBColor, bold: bool = False) -> None:
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    frame = cell.text_frame
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    for run in paragraph.runs:
        run.font.name = "Microsoft YaHei"
        run.font.size = Pt(11 if len(text) > 28 else 13)
        run.font.bold = bold
        run.font.color.rgb = color


def _add_connector(slide, x1: float, y1: float, x2: float, y2: float) -> None:
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(x1),
        Inches(y1),
        Inches(x2),
        Inches(y2),
    )
    line.line.color.rgb = RGBColor(204, 217, 214)
    line.line.width = Pt(1)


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
