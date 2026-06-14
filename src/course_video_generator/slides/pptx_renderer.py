from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE
from pptx.util import Inches, Pt

from ..layout import (
    ACCENT_BAR_WIDTH_IN,
    ACCENT_RGB,
    BG_RGB,
    BULLET_DETAIL_HEIGHT_IN,
    BULLET_DETAIL_LEFT_IN,
    BULLET_DETAIL_STEP_IN,
    BULLET_DETAIL_TOP_OFFSET_IN,
    BULLET_DETAIL_WIDTH_IN,
    BULLET_DOT_LEFT_IN,
    BULLET_DOT_SIZE_IN,
    BULLET_DOT_TOP_OFFSET_IN,
    BULLET_MAX_ITEMS,
    BULLET_STEP_IN,
    BULLET_TEXT_HEIGHT_IN,
    BULLET_TEXT_LEFT_IN,
    BULLET_TEXT_WIDTH_FULL_IN,
    BULLET_TEXT_WIDTH_WITH_NOTES_OFFSET_IN,
    BULLET_TOP_IN,
    COMPARISON_BAND_HEIGHT_IN,
    COMPARISON_DETAIL_LEFT_OFFSET_IN,
    COMPARISON_HEADER_HEIGHT_IN,
    COMPARISON_HEADER_TOP_OFFSET_IN,
    COMPARISON_LABEL_WIDTH_IN,
    COMPARISON_ROW_HEIGHT_IN,
    COMPARISON_TEXT_HEIGHT_IN,
    COMPARISON_TEXT_TOP_OFFSET_IN,
    COMPARISON_TOP_IN,
    CONNECTOR_RGB,
    CONTENT_FULL_WIDTH_IN,
    CONTENT_LEFT_IN,
    CONTENT_WITH_NOTES_WIDTH_IN,
    FUNNEL_LAYER_HEIGHT_IN,
    FUNNEL_LEFT_IN,
    FUNNEL_MAX_WIDTH_IN,
    FUNNEL_ROW_STEP_IN,
    FUNNEL_TOP_IN,
    FUNNEL_WIDTH_STEP_IN,
    GRID_LINE_RGB,
    HEADER_HEIGHT_IN,
    HEADER_LEFT_IN,
    HEADER_TOP_IN,
    HEADER_WIDTH_IN,
    HIGHLIGHT_RGB,
    INK_RGB,
    METRIC_CARD_COLUMN_STEP_IN,
    METRIC_CARD_FEATURED_RGB,
    METRIC_CARD_HEIGHT_IN,
    METRIC_CARD_LEFT_IN,
    METRIC_CARD_ROW_STEP_IN,
    METRIC_CARD_TOP_IN,
    METRIC_CARD_WIDTH_IN,
    MUTED_RGB,
    NODE_CENTER_HEIGHT_IN,
    NODE_CENTER_WIDTH_IN,
    NODE_HEIGHT_IN,
    NODE_TEXT_HEIGHT_IN,
    NODE_TEXT_LEFT_OFFSET_IN,
    NODE_TEXT_TOP_OFFSET_IN,
    NODE_TEXT_WIDTH_OFFSET_IN,
    NODE_WIDTH_IN,
    NOTES_HEIGHT_IN,
    NOTES_INSET_IN,
    NOTES_ITEM_HEIGHT_IN,
    NOTES_ITEM_STEP_IN,
    NOTES_ITEM_TOP_IN,
    NOTES_LEFT_IN,
    NOTES_BULLET_MAX_CHARS,
    NOTES_DETAIL_MAX_CHARS,
    NOTES_MAX_ITEMS,
    NOTES_TITLE_TOP_IN,
    NOTES_TOP_IN,
    NOTES_WIDTH_IN,
    PAGE_MARKER_HEIGHT_IN,
    PAGE_MARKER_LEFT_IN,
    PAGE_MARKER_TOP_IN,
    PAGE_MARKER_WIDTH_IN,
    PANEL_RGB,
    PPT_FONT_SIZE_BODY,
    PPT_FONT_SIZE_BODY_LARGE,
    PPT_FONT_SIZE_BODY_SMALL,
    PPT_FONT_SIZE_BULLET,
    PPT_FONT_SIZE_CAPTION,
    PPT_FONT_SIZE_OBJECTIVES,
    PPT_FONT_SIZE_SMALL,
    PPT_FONT_SIZE_TABLE,
    PPT_FONT_SIZE_TABLE_COMPACT,
    PPT_FONT_SIZE_TAKEAWAY,
    PPT_FONT_SIZE_TINY,
    PPT_FONT_SIZE_TITLE,
    PPT_TABLE_COMPACT_TEXT_THRESHOLD,
    PROCESS_MARKER_SIZE_IN,
    PROCESS_TOP_IN,
    QUADRANT_HEIGHT_IN,
    QUADRANT_LEFT_IN,
    QUADRANT_TOP_IN,
    QUADRANT_WIDTH_IN,
    RANKING_MARKER_SIZE_IN,
    RANKING_ROW_STEP_IN,
    RANKING_TEXT_HEIGHT_IN,
    RANKING_TEXT_LEFT_OFFSET_IN,
    RANKING_TEXT_TOP_OFFSET_IN,
    RANKING_TEXT_WIDTH_OFFSET_IN,
    RANKING_TOP_IN,
    SLIDE_HEIGHT_IN,
    SLIDE_TITLE_HEIGHT_IN,
    SLIDE_TITLE_LEFT_IN,
    SLIDE_TITLE_TOP_IN,
    SLIDE_TITLE_WIDTH_IN,
    SLIDE_WIDTH_IN,
    TABLE_AVAILABLE_HEIGHT_FULL_IN,
    TABLE_AVAILABLE_HEIGHT_WITH_NOTES_IN,
    TABLE_CELL_HORIZONTAL_MARGIN_IN,
    TABLE_CELL_VERTICAL_MARGIN_IN,
    TABLE_FIRST_COLUMN_MAX_IN,
    TABLE_FIRST_COLUMN_WIDTH_RATIO,
    TABLE_MAX_COLUMNS,
    TABLE_MAX_ROW_HEIGHT_IN,
    TABLE_MAX_ROWS,
    TABLE_MIN_ROW_HEIGHT_IN,
    TABLE_TOP_IN,
    TAKEAWAY_PANEL_HEIGHT_IN,
    TAKEAWAY_PANEL_LEFT_IN,
    TAKEAWAY_PANEL_TOP_IN,
    TAKEAWAY_PANEL_WIDTH_IN,
    TAKEAWAY_SUPPORT_LEFT_IN,
    TAKEAWAY_SUPPORT_STEP_IN,
    TAKEAWAY_SUPPORT_TEXT_LEFT_IN,
    TAKEAWAY_SUPPORT_TOP_IN,
    TAKEAWAY_SUPPORT_WIDTH_FULL_IN,
    TAKEAWAY_SUPPORT_WIDTH_WITH_NOTES_IN,
    TEXTBOX_MARGIN_IN,
    TITLE_AUDIENCE_HEIGHT_IN,
    TITLE_AUDIENCE_LEFT_IN,
    TITLE_AUDIENCE_TOP_IN,
    TITLE_AUDIENCE_WIDTH_IN,
    TITLE_LABEL_HEIGHT_IN,
    TITLE_LABEL_LEFT_IN,
    TITLE_LABEL_TOP_IN,
    TITLE_LABEL_WIDTH_IN,
    TITLE_MAIN_HEIGHT_IN,
    TITLE_MAIN_LEFT_IN,
    TITLE_MAIN_TOP_IN,
    TITLE_MAIN_WIDTH_IN,
    TITLE_OBJECTIVES_HEIGHT_IN,
    TITLE_OBJECTIVES_LEFT_IN,
    TITLE_OBJECTIVES_TOP_IN,
    TITLE_OBJECTIVES_WIDTH_IN,
    TITLE_MAX_OBJECTIVES,
    WHITE_RGB,
    content_width_in,
    has_side_notes,
    node_center_in,
    node_positions_in,
)
from ..models import CoursePlan, Slide


SLIDE_WIDTH = Inches(SLIDE_WIDTH_IN)
SLIDE_HEIGHT = Inches(SLIDE_HEIGHT_IN)
BG = RGBColor(*BG_RGB)
PANEL = RGBColor(*PANEL_RGB)
INK = RGBColor(*INK_RGB)
MUTED = RGBColor(*MUTED_RGB)
ACCENT = RGBColor(*ACCENT_RGB)
HIGHLIGHT = RGBColor(*HIGHLIGHT_RGB)
WHITE = RGBColor(*WHITE_RGB)
CONTENT_LEFT = CONTENT_LEFT_IN
CONTENT_FULL_WIDTH = CONTENT_FULL_WIDTH_IN
CONTENT_WITH_NOTES_WIDTH = CONTENT_WITH_NOTES_WIDTH_IN
NOTES_LEFT = NOTES_LEFT_IN
NOTES_WIDTH = NOTES_WIDTH_IN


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
        left=TITLE_LABEL_LEFT_IN,
        top=TITLE_LABEL_TOP_IN,
        width=TITLE_LABEL_WIDTH_IN,
        height=TITLE_LABEL_HEIGHT_IN,
        font_size=PPT_FONT_SIZE_SMALL,
        bold=True,
        color=ACCENT,
    )
    _add_textbox(
        slide,
        course_plan.course_title,
        left=TITLE_MAIN_LEFT_IN,
        top=TITLE_MAIN_TOP_IN,
        width=TITLE_MAIN_WIDTH_IN,
        height=TITLE_MAIN_HEIGHT_IN,
        font_size=PPT_FONT_SIZE_TITLE,
        bold=True,
        color=INK,
    )
    _add_textbox(
        slide,
        course_plan.audience or "Course learners",
        left=TITLE_AUDIENCE_LEFT_IN,
        top=TITLE_AUDIENCE_TOP_IN,
        width=TITLE_AUDIENCE_WIDTH_IN,
        height=TITLE_AUDIENCE_HEIGHT_IN,
        font_size=PPT_FONT_SIZE_BODY,
        color=MUTED,
    )
    objective_text = "\n".join(f"- {objective}" for objective in course_plan.learning_objectives[:TITLE_MAX_OBJECTIVES])
    _add_textbox(
        slide,
        objective_text,
        left=TITLE_OBJECTIVES_LEFT_IN,
        top=TITLE_OBJECTIVES_TOP_IN,
        width=TITLE_OBJECTIVES_WIDTH_IN,
        height=TITLE_OBJECTIVES_HEIGHT_IN,
        font_size=PPT_FONT_SIZE_OBJECTIVES,
        color=INK,
    )


def _add_content_slide(presentation: Presentation, course_title: str, slide_model: Slide) -> None:
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    _paint_background(slide)
    _add_accent_bar(slide)
    _add_textbox(
        slide,
        course_title,
        left=HEADER_LEFT_IN,
        top=HEADER_TOP_IN,
        width=HEADER_WIDTH_IN,
        height=HEADER_HEIGHT_IN,
        font_size=PPT_FONT_SIZE_BODY_SMALL,
        color=MUTED,
    )
    _add_textbox(
        slide,
        slide_model.title,
        left=SLIDE_TITLE_LEFT_IN,
        top=SLIDE_TITLE_TOP_IN,
        width=SLIDE_TITLE_WIDTH_IN,
        height=SLIDE_TITLE_HEIGHT_IN,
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
    if has_side_notes(slide_model):
        _add_side_notes(slide, slide_model)
    _add_speaker_notes(slide, slide_model.speaker_script)
    _add_page_marker(slide, slide_model.slide_number)


def _paint_background(slide) -> None:
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def _add_accent_bar(slide) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(ACCENT_BAR_WIDTH_IN), SLIDE_HEIGHT)
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()


def _add_bullets(slide, slide_model: Slide) -> None:
    text_width = (
        CONTENT_WITH_NOTES_WIDTH - BULLET_TEXT_WIDTH_WITH_NOTES_OFFSET_IN
        if has_side_notes(slide_model)
        else BULLET_TEXT_WIDTH_FULL_IN
    )
    for index, bullet in enumerate(slide_model.bullet_points[:BULLET_MAX_ITEMS], start=1):
        detail = _detail_for(slide_model, index)
        y = BULLET_TOP_IN + (index - 1) * (BULLET_DETAIL_STEP_IN if slide_model.detail_points else BULLET_STEP_IN)
        dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(BULLET_DOT_LEFT_IN),
            Inches(y + BULLET_DOT_TOP_OFFSET_IN),
            Inches(BULLET_DOT_SIZE_IN),
            Inches(BULLET_DOT_SIZE_IN),
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = HIGHLIGHT
        dot.line.fill.background()
        _add_textbox(
            slide,
            bullet,
            left=BULLET_TEXT_LEFT_IN,
            top=y,
            width=text_width,
            height=BULLET_TEXT_HEIGHT_IN,
            font_size=PPT_FONT_SIZE_BULLET,
            color=INK,
        )
        if detail:
            _add_textbox(
                slide,
                detail,
                left=BULLET_DETAIL_LEFT_IN,
                top=y + BULLET_DETAIL_TOP_OFFSET_IN,
                width=BULLET_DETAIL_WIDTH_IN,
                height=BULLET_DETAIL_HEIGHT_IN,
                font_size=PPT_FONT_SIZE_BODY_SMALL,
                color=MUTED,
            )


def _add_takeaway_layout(slide, slide_model: Slide) -> None:
    support_width = TAKEAWAY_SUPPORT_WIDTH_WITH_NOTES_IN if has_side_notes(slide_model) else TAKEAWAY_SUPPORT_WIDTH_FULL_IN
    panel = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(TAKEAWAY_PANEL_LEFT_IN),
        Inches(TAKEAWAY_PANEL_TOP_IN),
        Inches(TAKEAWAY_PANEL_WIDTH_IN),
        Inches(TAKEAWAY_PANEL_HEIGHT_IN),
    )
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
        font_size=PPT_FONT_SIZE_BODY,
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
        font_size=PPT_FONT_SIZE_TAKEAWAY,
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
        font_size=PPT_FONT_SIZE_BODY_SMALL,
        color=MUTED,
    )

    for index, bullet in enumerate(slide_model.bullet_points[1:4], start=1):
        y = TAKEAWAY_SUPPORT_TOP_IN + (index - 1) * TAKEAWAY_SUPPORT_STEP_IN
        _add_textbox(
            slide,
            f"{index:02d}",
            left=TAKEAWAY_SUPPORT_LEFT_IN,
            top=y,
            width=0.45,
            height=0.3,
            font_size=PPT_FONT_SIZE_CAPTION,
            bold=True,
            color=HIGHLIGHT,
        )
        _add_textbox(
            slide,
            _combine_bullet_and_detail(slide_model, index + 1, bullet),
            left=TAKEAWAY_SUPPORT_TEXT_LEFT_IN,
            top=y - 0.04,
            width=support_width,
            height=0.72,
            font_size=PPT_FONT_SIZE_BODY_LARGE,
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
    top = COMPARISON_TOP_IN
    content_width = _content_width(slide_model)
    row_height = COMPARISON_ROW_HEIGHT_IN
    _add_textbox(
        slide,
        _visual_title(slide_model, "Object"),
        left,
        top - COMPARISON_HEADER_TOP_OFFSET_IN,
        COMPARISON_LABEL_WIDTH_IN,
        COMPARISON_HEADER_HEIGHT_IN,
        12,
        ACCENT,
        bold=True,
    )
    _add_textbox(
        slide,
        "Key Point",
        left + COMPARISON_DETAIL_LEFT_OFFSET_IN,
        top - COMPARISON_HEADER_TOP_OFFSET_IN,
        content_width - COMPARISON_DETAIL_LEFT_OFFSET_IN,
        COMPARISON_HEADER_HEIGHT_IN,
        12,
        ACCENT,
        bold=True,
    )
    for index, (label, detail) in enumerate(items):
        y = top + index * row_height
        band = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(left),
            Inches(y),
            Inches(content_width),
            Inches(COMPARISON_BAND_HEIGHT_IN),
        )
        band.fill.solid()
        band.fill.fore_color.rgb = PANEL if index % 2 == 0 else BG
        band.line.color.rgb = RGBColor(*GRID_LINE_RGB)
        band.line.width = Pt(0.5)
        _add_textbox(
            slide,
            label,
            left + NOTES_INSET_IN,
            y + COMPARISON_TEXT_TOP_OFFSET_IN,
            COMPARISON_LABEL_WIDTH_IN,
            COMPARISON_TEXT_HEIGHT_IN,
            16,
            INK,
            bold=True,
        )
        _add_textbox(
            slide,
            detail,
            left + COMPARISON_DETAIL_LEFT_OFFSET_IN,
            y + COMPARISON_TEXT_TOP_OFFSET_IN,
            content_width - COMPARISON_DETAIL_LEFT_OFFSET_IN - NOTES_INSET_IN,
            COMPARISON_TEXT_HEIGHT_IN,
            16,
            INK,
        )


def _add_table_layout(slide, slide_model: Slide) -> None:
    columns = slide_model.visual.columns[:TABLE_MAX_COLUMNS]
    rows = [row[: len(columns)] for row in slide_model.visual.rows[:TABLE_MAX_ROWS]]
    if not columns or not rows:
        return
    content_width = _content_width(slide_model)
    left = Inches(CONTENT_LEFT)
    top = Inches(TABLE_TOP_IN)
    width = Inches(content_width)
    row_count = len(rows) + 1
    available_height = TABLE_AVAILABLE_HEIGHT_WITH_NOTES_IN if has_side_notes(slide_model) else TABLE_AVAILABLE_HEIGHT_FULL_IN
    row_height = min(TABLE_MAX_ROW_HEIGHT_IN, max(TABLE_MIN_ROW_HEIGHT_IN, available_height / row_count))
    height = Inches(row_height * row_count)
    table_shape = slide.shapes.add_table(len(rows) + 1, len(columns), left, top, width, height)
    table = table_shape.table
    _set_table_column_widths(table, content_width, len(columns))
    for table_row in table.rows:
        table_row.height = Inches(row_height)
    for column_index, column in enumerate(columns):
        cell = table.cell(0, column_index)
        _style_table_cell(cell, column, fill=ACCENT, color=WHITE, bold=True)
    for row_index, row in enumerate(rows, start=1):
        for column_index, column in enumerate(columns):
            text = row[column_index] if column_index < len(row) else ""
            fill = PANEL if row_index % 2 else BG
            _style_table_cell(table.cell(row_index, column_index), text, fill=fill, color=INK, bold=column_index == 0)
    if slide_model.visual.note:
        _add_textbox(slide, slide_model.visual.note, 1.0, 7.05, content_width - 0.4, 0.32, 12, MUTED)


def _add_ranking_layout(slide, slide_model: Slide) -> None:
    left = CONTENT_LEFT
    top = RANKING_TOP_IN
    text_width = _content_width(slide_model) - 1.0
    for index, bullet in enumerate(_visual_items(slide_model, max_items=4, combine_details=True), start=1):
        y = top + (index - 1) * RANKING_ROW_STEP_IN
        marker = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(left),
            Inches(y),
            Inches(RANKING_MARKER_SIZE_IN),
            Inches(RANKING_MARKER_SIZE_IN),
        )
        marker.fill.solid()
        marker.fill.fore_color.rgb = HIGHLIGHT if index == 1 else ACCENT
        marker.line.fill.background()
        _add_textbox(slide, str(index), left + 0.13, y + 0.11, 0.25, 0.2, 12, WHITE, bold=True)
        _add_textbox(
            slide,
            bullet,
            left + RANKING_TEXT_LEFT_OFFSET_IN,
            y + RANKING_TEXT_TOP_OFFSET_IN,
            text_width,
            RANKING_TEXT_HEIGHT_IN,
            19,
            INK,
            bold=index == 1,
        )


def _add_process_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=4)
    count = min(4, len(items))
    left = CONTENT_LEFT
    top = PROCESS_TOP_IN
    content_width = _content_width(slide_model) - 0.1
    width = content_width / max(1, count)
    for index, bullet in enumerate(items[:count], start=1):
        x = left + (index - 1) * width
        marker = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(x),
            Inches(top),
            Inches(PROCESS_MARKER_SIZE_IN),
            Inches(PROCESS_MARKER_SIZE_IN),
        )
        marker.fill.solid()
        marker.fill.fore_color.rgb = HIGHLIGHT if index == 1 else ACCENT
        marker.line.fill.background()
        _add_textbox(slide, str(index), x + 0.15, top + 0.11, 0.25, 0.2, 12, WHITE, bold=True)
        if index < count:
            line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.62), Inches(top + 0.25), Inches(width - 0.75), Inches(0.03))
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
    left = METRIC_CARD_LEFT_IN
    top = METRIC_CARD_TOP_IN
    card_width = METRIC_CARD_WIDTH_IN
    card_height = METRIC_CARD_HEIGHT_IN
    card_count = len(metrics) if metrics else len(items)
    for index in range(1, card_count + 1):
        row = (index - 1) // 2
        col = (index - 1) % 2
        x = left + col * METRIC_CARD_COLUMN_STEP_IN
        y = top + row * METRIC_CARD_ROW_STEP_IN
        card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(card_width), Inches(card_height))
        card.fill.solid()
        card.fill.fore_color.rgb = PANEL if index != 1 else RGBColor(*METRIC_CARD_FEATURED_RGB)
        card.line.color.rgb = ACCENT if index == 1 else RGBColor(*GRID_LINE_RGB)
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
    items = _visual_items(slide_model, max_items=8)
    center_label = _visual_title(slide_model, slide_model.title)
    center_x, center_y = node_center_in(has_side_notes(slide_model))
    positions = node_positions_in(len(items), has_side_notes(slide_model))
    for x, y in positions:
        _add_connector(
            slide,
            x + NODE_WIDTH_IN / 2,
            y + NODE_HEIGHT_IN / 2,
            center_x,
            center_y,
        )

    center = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(center_x - NODE_CENTER_WIDTH_IN / 2),
        Inches(center_y - NODE_CENTER_HEIGHT_IN / 2),
        Inches(NODE_CENTER_WIDTH_IN),
        Inches(NODE_CENTER_HEIGHT_IN),
    )
    center.fill.solid()
    center.fill.fore_color.rgb = ACCENT
    center.line.fill.background()
    _add_textbox(
        slide,
        _shorten(center_label, 28),
        center_x - 0.78,
        center_y - 0.23,
        1.55,
        0.34,
        13,
        WHITE,
        bold=True,
    )

    for index, item in enumerate(items):
        x, y = positions[index]
        node = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(NODE_WIDTH_IN), Inches(NODE_HEIGHT_IN))
        node.fill.solid()
        node.fill.fore_color.rgb = PANEL
        node.line.color.rgb = RGBColor(*CONNECTOR_RGB)
        node.line.width = Pt(0.7)
        _add_textbox(
            slide,
            item,
            x + NODE_TEXT_LEFT_OFFSET_IN,
            y + NODE_TEXT_TOP_OFFSET_IN,
            NODE_WIDTH_IN - NODE_TEXT_WIDTH_OFFSET_IN,
            NODE_TEXT_HEIGHT_IN,
            13,
            INK,
            bold=index == 0,
        )

    if slide_model.visual.note:
        _add_textbox(slide, slide_model.visual.note, 1.0, 6.75, 12.6, 0.38, 12, MUTED)


def _add_funnel_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=5)
    left = FUNNEL_LEFT_IN
    top = FUNNEL_TOP_IN
    for index, item in enumerate(items, start=1):
        width = FUNNEL_MAX_WIDTH_IN - (index - 1) * FUNNEL_WIDTH_STEP_IN
        x = left + (FUNNEL_MAX_WIDTH_IN - width) / 2
        y = top + (index - 1) * FUNNEL_ROW_STEP_IN
        layer = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(FUNNEL_LAYER_HEIGHT_IN))
        layer.fill.solid()
        layer.fill.fore_color.rgb = HIGHLIGHT if index == 1 else (ACCENT if index % 2 else PANEL)
        layer.line.fill.background()
        text_color = WHITE if index in {1, 3, 5} else INK
        _add_textbox(slide, item, x + 0.25, y + 0.13, width - 0.5, 0.28, 13, text_color, bold=index == 1)


def _add_quadrant_layout(slide, slide_model: Slide) -> None:
    items = _visual_items(slide_model, max_items=4, combine_details=True)
    x0 = QUADRANT_LEFT_IN
    y0 = QUADRANT_TOP_IN
    width = QUADRANT_WIDTH_IN
    height = QUADRANT_HEIGHT_IN
    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x0), Inches(y0), Inches(width), Inches(height))
    frame.fill.background()
    frame.line.color.rgb = RGBColor(*CONNECTOR_RGB)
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


def _content_width(slide_model: Slide) -> float:
    return content_width_in(slide_model)


def _add_side_notes(slide, slide_model: Slide) -> None:
    notes = _side_note_labels(slide_model)
    if not notes:
        return
    panel = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(NOTES_LEFT),
        Inches(NOTES_TOP_IN),
        Inches(NOTES_WIDTH),
        Inches(NOTES_HEIGHT_IN),
    )
    panel.fill.solid()
    panel.fill.fore_color.rgb = WHITE
    panel.line.color.rgb = RGBColor(*GRID_LINE_RGB)
    panel.line.width = Pt(0.5)
    _add_textbox(slide, "NOTES", NOTES_LEFT + NOTES_INSET_IN, NOTES_TITLE_TOP_IN, 1.2, 0.25, 11, ACCENT, bold=True)
    for index, note in enumerate(notes, start=1):
        _add_textbox(
            slide,
            note,
            NOTES_LEFT + NOTES_INSET_IN,
            NOTES_ITEM_TOP_IN + (index - 1) * NOTES_ITEM_STEP_IN,
            NOTES_WIDTH - NOTES_INSET_IN * 2,
            NOTES_ITEM_HEIGHT_IN,
            11,
            INK,
            bold=index == 1,
        )


def _style_table_cell(cell, text: str, fill: RGBColor, color: RGBColor, bold: bool = False) -> None:
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    cell.margin_left = Inches(TABLE_CELL_HORIZONTAL_MARGIN_IN)
    cell.margin_right = Inches(TABLE_CELL_HORIZONTAL_MARGIN_IN)
    cell.margin_top = Inches(TABLE_CELL_VERTICAL_MARGIN_IN)
    cell.margin_bottom = Inches(TABLE_CELL_VERTICAL_MARGIN_IN)
    frame = cell.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    for run in paragraph.runs:
        run.font.name = "Microsoft YaHei"
        run.font.size = Pt(
            PPT_FONT_SIZE_TABLE_COMPACT if len(text) > PPT_TABLE_COMPACT_TEXT_THRESHOLD else PPT_FONT_SIZE_TABLE
        )
        run.font.bold = bold
        run.font.color.rgb = color


def _compact_side_note(bullet: str, detail: str = "") -> str:
    label = _shorten(bullet, NOTES_BULLET_MAX_CHARS)
    if not detail:
        return label
    return f"{label}\n{_shorten(detail, NOTES_DETAIL_MAX_CHARS)}"


def _side_note_labels(slide_model: Slide) -> list[str]:
    labels_by_target = {cue.target: cue.label for cue in slide_model.highlight_cues if cue.label.strip()}
    notes = []
    for index, bullet in enumerate(slide_model.bullet_points[:NOTES_MAX_ITEMS], start=1):
        label = labels_by_target.get(f"bullet_{index}", bullet)
        notes.append(_fit_side_note_label(label))
    return notes


def _fit_side_note_label(text: str) -> str:
    cleaned = " ".join(text.replace("...", "").replace("…", "").split())
    if len(cleaned) <= NOTES_BULLET_MAX_CHARS:
        return cleaned
    for separator in ("：", ":", "，", ",", "、", "；", ";", "和", "与"):
        if separator in cleaned:
            candidate = cleaned.split(separator, 1)[0].strip()
            if candidate:
                return candidate[:NOTES_BULLET_MAX_CHARS]
    return cleaned[:NOTES_BULLET_MAX_CHARS]


def _set_table_column_widths(table, content_width: float, column_count: int) -> None:
    if column_count <= 1:
        return
    first_width = min(TABLE_FIRST_COLUMN_MAX_IN, content_width * TABLE_FIRST_COLUMN_WIDTH_RATIO)
    remaining_width = max(0.1, content_width - first_width)
    other_width = remaining_width / (column_count - 1)
    for index, column in enumerate(table.columns):
        column.width = Inches(first_width if index == 0 else other_width)


def _add_connector(slide, x1: float, y1: float, x2: float, y2: float) -> None:
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(x1),
        Inches(y1),
        Inches(x2),
        Inches(y2),
    )
    line.line.color.rgb = RGBColor(*CONNECTOR_RGB)
    line.line.width = Pt(1)


def _add_speaker_notes(slide, speaker_script: str) -> None:
    notes = slide.notes_slide.notes_text_frame
    notes.clear()
    notes.text = speaker_script


def _add_page_marker(slide, slide_number: int) -> None:
    box = slide.shapes.add_textbox(
        Inches(PAGE_MARKER_LEFT_IN),
        Inches(PAGE_MARKER_TOP_IN),
        Inches(PAGE_MARKER_WIDTH_IN),
        Inches(PAGE_MARKER_HEIGHT_IN),
    )
    frame = box.text_frame
    frame.margin_left = 0
    frame.margin_right = 0
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.RIGHT
    run = paragraph.add_run()
    run.text = f"{slide_number:02d}"
    run.font.size = Pt(PPT_FONT_SIZE_TINY)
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
    frame.margin_left = Inches(TEXTBOX_MARGIN_IN)
    frame.margin_right = Inches(TEXTBOX_MARGIN_IN)
    frame.margin_top = Inches(TEXTBOX_MARGIN_IN)
    frame.margin_bottom = Inches(TEXTBOX_MARGIN_IN)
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
    if max_chars <= 3:
        return cleaned[:max_chars]
    return cleaned[: max_chars - 3].rstrip() + "..."


def _deck_filename(course_title: str) -> str:
    safe = "".join(char if char.isalnum() else "-" for char in course_title.lower()).strip("-")
    safe = "-".join(part for part in safe.split("-") if part)
    return f"{safe[:48] or 'course-video-deck'}.pptx"
