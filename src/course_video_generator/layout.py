from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Slide


SLIDE_WIDTH_IN = 16.0
SLIDE_HEIGHT_IN = 9.0
VIDEO_WIDTH_PX = 1280
VIDEO_HEIGHT_PX = 720
PX_PER_INCH = VIDEO_WIDTH_PX / SLIDE_WIDTH_IN

BG_RGB = (251, 250, 247)
PANEL_RGB = (239, 246, 244)
INK_RGB = (31, 41, 51)
MUTED_RGB = (92, 102, 112)
ACCENT_RGB = (31, 122, 104)
HIGHLIGHT_RGB = (249, 115, 22)
WHITE_RGB = (255, 255, 255)
GRID_LINE_RGB = (218, 226, 224)
CONNECTOR_RGB = (204, 217, 214)
SUBTITLE_BG_RGB = (20, 24, 32)

CONTENT_LEFT_IN = 0.95
CONTENT_FULL_WIDTH_IN = 12.8
CONTENT_WITH_NOTES_WIDTH_IN = 9.6
NOTES_LEFT_IN = 12.05
NOTES_WIDTH_IN = 2.55

ACCENT_BAR_WIDTH_IN = 0.18
HEADER_LEFT_IN = 0.9
HEADER_TOP_IN = 0.55
HEADER_WIDTH_IN = 11.8
HEADER_HEIGHT_IN = 0.35
SLIDE_TITLE_LEFT_IN = 0.9
SLIDE_TITLE_TOP_IN = 1.15
SLIDE_TITLE_WIDTH_IN = 13.1
SLIDE_TITLE_HEIGHT_IN = 0.85
TITLE_LABEL_LEFT_IN = 0.95
TITLE_LABEL_TOP_IN = 0.75
TITLE_LABEL_WIDTH_IN = 2.5
TITLE_LABEL_HEIGHT_IN = 0.3
TITLE_MAIN_LEFT_IN = 0.9
TITLE_MAIN_TOP_IN = 1.6
TITLE_MAIN_WIDTH_IN = 12.8
TITLE_MAIN_HEIGHT_IN = 1.3
TITLE_AUDIENCE_LEFT_IN = 0.95
TITLE_AUDIENCE_TOP_IN = 3.0
TITLE_AUDIENCE_WIDTH_IN = 10.5
TITLE_AUDIENCE_HEIGHT_IN = 0.45
TITLE_OBJECTIVES_LEFT_IN = 1.05
TITLE_OBJECTIVES_TOP_IN = 4.0
TITLE_OBJECTIVES_WIDTH_IN = 12.4
TITLE_OBJECTIVES_HEIGHT_IN = 2.2
TITLE_MAX_OBJECTIVES = 5

BULLET_TOP_IN = 2.45
BULLET_STEP_IN = 1.0
BULLET_DETAIL_STEP_IN = 1.12
BULLET_DOT_LEFT_IN = 1.0
BULLET_DOT_TOP_OFFSET_IN = 0.12
BULLET_DOT_SIZE_IN = 0.12
BULLET_TEXT_LEFT_IN = 1.3
BULLET_TEXT_HEIGHT_IN = 0.7
BULLET_TEXT_WIDTH_WITH_NOTES_OFFSET_IN = 0.55
BULLET_TEXT_WIDTH_FULL_IN = 12.3
BULLET_DETAIL_LEFT_IN = 1.42
BULLET_DETAIL_TOP_OFFSET_IN = 0.52
BULLET_DETAIL_WIDTH_IN = 11.5
BULLET_DETAIL_HEIGHT_IN = 0.36
BULLET_MAX_ITEMS = 4
BULLET_HIGHLIGHT_LEFT_IN = 0.85
BULLET_HIGHLIGHT_WIDTH_PX = 1040
BULLET_HIGHLIGHT_HEIGHT_IN = 0.8
BULLET_HIGHLIGHT_FIRST_CENTER_IN = 2.85
BULLET_HIGHLIGHT_ROW_STEP_IN = 1.1875
BULLET_HIGHLIGHT_DETAIL_ROW_STEP_IN = 1.25

COMPARISON_TOP_IN = 2.35
COMPARISON_ROW_HEIGHT_IN = 0.95
COMPARISON_BAND_HEIGHT_IN = 0.72
COMPARISON_LABEL_WIDTH_IN = 2.5
COMPARISON_DETAIL_LEFT_OFFSET_IN = 3.1
COMPARISON_HEADER_TOP_OFFSET_IN = 0.42
COMPARISON_HEADER_HEIGHT_IN = 0.28
COMPARISON_TEXT_TOP_OFFSET_IN = 0.12
COMPARISON_TEXT_HEIGHT_IN = 0.36

TAKEAWAY_PANEL_LEFT_IN = 0.9
TAKEAWAY_PANEL_TOP_IN = 2.25
TAKEAWAY_PANEL_WIDTH_IN = 4.35
TAKEAWAY_PANEL_HEIGHT_IN = 4.8
TAKEAWAY_SUPPORT_LEFT_IN = 6.0
TAKEAWAY_SUPPORT_TEXT_LEFT_IN = 6.55
TAKEAWAY_SUPPORT_WIDTH_WITH_NOTES_IN = 4.85
TAKEAWAY_SUPPORT_WIDTH_FULL_IN = 7.2
TAKEAWAY_SUPPORT_TOP_IN = 2.55
TAKEAWAY_SUPPORT_STEP_IN = 1.25
TAKEAWAY_HIGHLIGHT_INSET_PX = 8
TAKEAWAY_PRIMARY_HIGHLIGHT_LEFT_IN = 1.1
TAKEAWAY_PRIMARY_HIGHLIGHT_TOP_IN = 3.0
TAKEAWAY_PRIMARY_HIGHLIGHT_WIDTH_IN = 3.85
TAKEAWAY_PRIMARY_HIGHLIGHT_HEIGHT_IN = 1.7
TAKEAWAY_SUPPORT_HIGHLIGHT_LEFT_IN = 5.9
TAKEAWAY_SUPPORT_HIGHLIGHT_HEIGHT_IN = 0.56

TABLE_TOP_IN = 2.3
TABLE_MAX_COLUMNS = 4
TABLE_MAX_ROWS = 5
TABLE_MIN_ROW_HEIGHT_IN = 0.72
TABLE_MAX_ROW_HEIGHT_IN = 1.22
TABLE_AVAILABLE_HEIGHT_WITH_NOTES_IN = 3.75
TABLE_AVAILABLE_HEIGHT_FULL_IN = 4.45
TABLE_HIGHLIGHT_INSET_PX = 8
TABLE_HIGHLIGHT_TOP_PAD_PX = 2
TABLE_HIGHLIGHT_BOTTOM_PAD_PX = 10
TABLE_FIRST_COLUMN_MAX_IN = 2.2
TABLE_FIRST_COLUMN_WIDTH_RATIO = 0.28
RANKING_TOP_IN = 2.35
RANKING_MARKER_SIZE_IN = 0.52
RANKING_ROW_STEP_IN = 0.98
RANKING_HIGHLIGHT_LEFT_IN = 0.85
RANKING_HIGHLIGHT_RIGHT_MARGIN_IN = 0.1
RANKING_HIGHLIGHT_HEIGHT_PX = 62
RANKING_HIGHLIGHT_TOP_OFFSET_PX = -5
RANKING_TEXT_LEFT_OFFSET_IN = 0.8
RANKING_TEXT_TOP_OFFSET_IN = -0.02
RANKING_TEXT_WIDTH_OFFSET_IN = 1.0
RANKING_TEXT_HEIGHT_IN = 0.72
PROCESS_TOP_IN = 2.5
PROCESS_MARKER_SIZE_IN = 0.54
PROCESS_HIGHLIGHT_LEFT_INSET_PX = 12
PROCESS_HIGHLIGHT_RIGHT_INSET_PX = 18
PROCESS_HIGHLIGHT_TOP_OFFSET_IN = 0.64
PROCESS_HIGHLIGHT_HEIGHT_IN = 1.0
METRIC_CARD_TOP_IN = 2.35
METRIC_CARD_LEFT_IN = 0.95
METRIC_CARD_WIDTH_IN = 6.1
METRIC_CARD_HEIGHT_IN = 1.45
METRIC_CARD_COLUMN_GAP_IN = 0.45
METRIC_CARD_ROW_STEP_IN = 1.75
METRIC_CARD_HIGHLIGHT_INSET_PX = 8

NODE_CENTER_X_IN = 7.35
NODE_CENTER_Y_IN = 4.55
NODE_CENTER_X_WITH_NOTES_IN = 5.75
NODE_CENTER_Y_WITH_NOTES_IN = 4.55
NODE_CENTER_WIDTH_IN = 2.1
NODE_CENTER_HEIGHT_IN = 1.0
NODE_WIDTH_IN = 2.45
NODE_HEIGHT_IN = 0.86
NODE_RADIUS_X_IN = 5.1
NODE_RADIUS_Y_IN = 2.0
NODE_RADIUS_X_WITH_NOTES_IN = 4.25
NODE_RADIUS_Y_WITH_NOTES_IN = 2.0
NODE_MIN_COUNT = 1
NODE_MAX_COUNT = 8
NODE_TEXT_LEFT_OFFSET_IN = 0.18
NODE_TEXT_TOP_OFFSET_IN = 0.14
NODE_TEXT_WIDTH_OFFSET_IN = 0.4
NODE_TEXT_HEIGHT_IN = 0.58

FUNNEL_LEFT_IN = 2.05
FUNNEL_TOP_IN = 2.35
FUNNEL_MAX_WIDTH_IN = 10.8
FUNNEL_HORIZONTAL_MARGIN_IN = 0.6
FUNNEL_WIDTH_STEP_IN = 1.35
FUNNEL_ROW_STEP_IN = 0.76
FUNNEL_LAYER_HEIGHT_IN = 0.58

QUADRANT_LEFT_IN = 1.4
QUADRANT_TOP_IN = 2.35
QUADRANT_WIDTH_IN = 11.9
QUADRANT_HEIGHT_IN = 4.35
QUADRANT_HORIZONTAL_MARGIN_IN = 0.9

NOTES_TOP_IN = 2.35
NOTES_HEIGHT_IN = 4.55
NOTES_TITLE_TOP_IN = 2.62
NOTES_ITEM_TOP_IN = 2.95
NOTES_ITEM_STEP_IN = 1.15
NOTES_ITEM_HEIGHT_IN = 0.82
NOTES_INSET_IN = 0.25
NOTES_MAX_ITEMS = 3
NOTES_BULLET_MAX_CHARS = 13
NOTES_DETAIL_MAX_CHARS = 18

PAGE_MARKER_LEFT_IN = 14.55
PAGE_MARKER_TOP_IN = 8.25
PAGE_MARKER_WIDTH_IN = 0.7
PAGE_MARKER_HEIGHT_IN = 0.25

TEXTBOX_MARGIN_IN = 0.02
TABLE_CELL_HORIZONTAL_MARGIN_IN = 0.08
TABLE_CELL_VERTICAL_MARGIN_IN = 0.04
FALLBACK_TABLE_CELL_PADDING_X_PX = 10
FALLBACK_TABLE_CELL_PADDING_Y_PX = 12
FALLBACK_TABLE_BODY_MAX_LINES = 2

PPT_FONT_SIZE_TINY = 10
PPT_FONT_SIZE_SMALL = 11
PPT_FONT_SIZE_CAPTION = 12
PPT_FONT_SIZE_BODY_SMALL = 13
PPT_FONT_SIZE_BODY = 15
PPT_FONT_SIZE_BODY_LARGE = 18
PPT_FONT_SIZE_BULLET = 21
PPT_FONT_SIZE_TITLE = 38
PPT_FONT_SIZE_OBJECTIVES = 20
PPT_FONT_SIZE_TAKEAWAY = 24
PPT_FONT_SIZE_TABLE_COMPACT = 11
PPT_FONT_SIZE_TABLE = 13
PPT_TABLE_COMPACT_TEXT_THRESHOLD = 12
METRIC_CARD_FEATURED_RGB = (232, 244, 240)

TITLE_SLIDE_SECONDS = 3.0
FPS = 30
AUDIO_FPS = 44100
MIN_MEDIA_DURATION_SECONDS = 0.5
MIN_TIMED_CUE_SECONDS = 0.1
VIDEO_THREADS = 4
FFPROBE_DURATION_PRECISION = 3
FFMPEG_SEGMENT_DIR_NAME = "_segments"
FFMPEG_CONCAT_LIST_NAME = "segments.txt"
FFMPEG_SUBTITLE_ASS_NAME = "subtitles.ass"
FFMPEG_INTERMEDIATE_NAME = "combined-no-subs.mp4"
FFMPEG_FAST_PRESET = "veryfast"
FFMPEG_FINAL_PRESET = "veryfast"

SUBTITLE_BOX_WIDTH_PX = 1120
SUBTITLE_BOX_HEIGHT_PX = 82
SUBTITLE_TEXT_WIDTH_PX = 1080
SUBTITLE_TEXT_HEIGHT_PX = 72
SUBTITLE_BOX_BOTTOM_MARGIN_PX = 30
SUBTITLE_TEXT_BOTTOM_MARGIN_PX = 36
SUBTITLE_FONT_SIZE = 24
SUBTITLE_BG_OPACITY = 0.78
SUBTITLE_ASS_FONT = "Microsoft YaHei"
SUBTITLE_ASS_MARGIN_V = 58
HIGHLIGHT_FILL_ALPHA = 48
HIGHLIGHT_OUTLINE_ALPHA = 220
HIGHLIGHT_OUTLINE_WIDTH_PX = 5
HIGHLIGHT_OUTLINE_INSET_PX = 1

POWERPOINT_EXPORT_TIMEOUT_SECONDS = 120
POWERPOINT_EXPORT_FORMAT_PNG = 18

FALLBACK_ACCENT_BAR_WIDTH_PX = 14
FALLBACK_LEFT_PX = 72
FALLBACK_CONTENT_WIDTH_PX = 1030
FALLBACK_TABLE_LEFT_PX = 76
FALLBACK_TABLE_TOP_PX = 190
FALLBACK_TABLE_WIDTH_FULL_PX = 1024
FALLBACK_TABLE_WIDTH_WITH_NOTES_PX = 768
FALLBACK_TABLE_MIN_ROW_HEIGHT_PX = 58
FALLBACK_TABLE_MAX_ROW_HEIGHT_PX = 92
FALLBACK_TABLE_AVAILABLE_HEIGHT_PX = 310
FALLBACK_CARD_WIDTH_PX = 480
FALLBACK_CARD_HEIGHT_PX = 110
FALLBACK_CARD_RADIUS_PX = 8
FALLBACK_CARD_ROW_STEP_PX = 145
FALLBACK_PROCESS_MARKER_SIZE_PX = 42
FALLBACK_PROCESS_DETAIL_OFFSET_Y_PX = 128
FALLBACK_FUNNEL_LABEL_OFFSET_Y_PX = 13
FALLBACK_QUADRANT_LABEL_PADDING_PX = 14
FALLBACK_RANKING_MARKER_TEXT_OFFSET_X_PX = 10
FALLBACK_RANKING_MARKER_TEXT_OFFSET_Y_PX = 8
FALLBACK_RANKING_TEXT_Y_OFFSET_PX = -2
FALLBACK_RANKING_TEXT_MAX_LINES = 2
FALLBACK_SIDE_NOTES_LEFT_PX = 964
FALLBACK_SIDE_NOTES_TOP_PX = 190
FALLBACK_SIDE_NOTES_WIDTH_PX = 204
FALLBACK_SIDE_NOTES_HEIGHT_PX = 360
FALLBACK_SIDE_NOTES_PADDING_X_PX = 18
FALLBACK_SIDE_NOTES_TITLE_OFFSET_Y_PX = 18
FALLBACK_SIDE_NOTES_ITEM_START_Y_PX = 54
FALLBACK_SIDE_NOTES_ITEM_STEP_PX = 92
FALLBACK_SIDE_NOTES_TEXT_WIDTH_PX = 168
FALLBACK_SIDE_NOTES_MAX_LINES = 2
FALLBACK_NODE_RADIUS_PX = 8
FALLBACK_NODE_TEXT_OFFSET_Y_PX = 16
FALLBACK_MAX_BULLETS = 4
FALLBACK_MAX_TABLE_COLUMNS = 4
FALLBACK_MAX_TABLE_ROWS = 5
FALLBACK_MAX_METRICS = 4
FALLBACK_MAX_NODES = 8
FALLBACK_TITLE_FONT_SIZE = 35
FALLBACK_BODY_FONT_SIZE = 24
FALLBACK_BODY_BOLD_FONT_SIZE = 25
FALLBACK_CAPTION_FONT_SIZE = 17
FALLBACK_CAPTION_BOLD_FONT_SIZE = 18
FALLBACK_SMALL_FONT_SIZE = 15
FALLBACK_TAKEAWAY_PANEL_PADDING_PX = 22
FALLBACK_TAKEAWAY_LABEL_OFFSET_Y_PX = 24
FALLBACK_TAKEAWAY_PRIMARY_OFFSET_Y_PX = 76
FALLBACK_TAKEAWAY_SCRIPT_OFFSET_Y_PX = 214
FALLBACK_TAKEAWAY_TEXT_GUTTER_PX = 44
FALLBACK_TAKEAWAY_SUPPORT_Y_OFFSET_PX = -3
FALLBACK_TAKEAWAY_PRIMARY_MAX_LINES = 3
FALLBACK_TAKEAWAY_SCRIPT_MAX_LINES = 4
FALLBACK_TAKEAWAY_SUPPORT_MAX_LINES = 2


def inch_to_px(value: float) -> int:
    return round(value * PX_PER_INCH)


def has_side_notes(slide: "Slide") -> bool:
    return slide.visual.type != "none" and slide.composition.supporting_text_role == "side_notes"


def content_width_in(slide: "Slide") -> float:
    return CONTENT_WITH_NOTES_WIDTH_IN if has_side_notes(slide) else CONTENT_FULL_WIDTH_IN


def process_step_geometry_in(slide: "Slide", index: int, count: int) -> tuple[float, float, float, float]:
    count = max(1, count)
    width = max(0.1, content_width_in(slide) - 0.1)
    step_width = width / count
    return (
        CONTENT_LEFT_IN + (index - 1) * step_width,
        PROCESS_TOP_IN,
        step_width,
        1.7,
    )


def metric_card_geometry_in(slide: "Slide", index: int) -> tuple[float, float, float, float]:
    content_width = content_width_in(slide)
    card_width = min(METRIC_CARD_WIDTH_IN, (content_width - METRIC_CARD_COLUMN_GAP_IN) / 2)
    row, col = divmod(index - 1, 2)
    return (
        METRIC_CARD_LEFT_IN + col * (card_width + METRIC_CARD_COLUMN_GAP_IN),
        METRIC_CARD_TOP_IN + row * METRIC_CARD_ROW_STEP_IN,
        card_width,
        METRIC_CARD_HEIGHT_IN,
    )


def funnel_layer_geometry_in(slide: "Slide", index: int, count: int) -> tuple[float, float, float, float]:
    available_width = max(1.0, content_width_in(slide) - FUNNEL_HORIZONTAL_MARGIN_IN)
    max_width = min(FUNNEL_MAX_WIDTH_IN, available_width)
    width_step = min(FUNNEL_WIDTH_STEP_IN, max_width / max(1, count) * 0.5)
    width = max(1.0, max_width - (index - 1) * width_step)
    left = CONTENT_LEFT_IN + (content_width_in(slide) - max_width) / 2 + (max_width - width) / 2
    top = FUNNEL_TOP_IN + (index - 1) * FUNNEL_ROW_STEP_IN
    return left, top, width, FUNNEL_LAYER_HEIGHT_IN


def quadrant_geometry_in(slide: "Slide") -> tuple[float, float, float, float]:
    width = max(1.0, content_width_in(slide) - QUADRANT_HORIZONTAL_MARGIN_IN)
    return CONTENT_LEFT_IN + QUADRANT_HORIZONTAL_MARGIN_IN / 2, QUADRANT_TOP_IN, width, QUADRANT_HEIGHT_IN


def ranking_highlight_geometry_in(slide: "Slide", index: int) -> tuple[float, float, float, float]:
    left = RANKING_HIGHLIGHT_LEFT_IN
    width = max(1.0, content_width_in(slide) - (left - CONTENT_LEFT_IN) - RANKING_HIGHLIGHT_RIGHT_MARGIN_IN)
    top = RANKING_TOP_IN + (index - 1) * RANKING_ROW_STEP_IN
    return left, top, width, RANKING_HIGHLIGHT_HEIGHT_PX / PX_PER_INCH


def should_draw_highlight_overlay(slide: "Slide") -> bool:
    return slide.visual.type != "funnel" and slide.layout != "funnel"


def effective_highlight_cues(slide: "Slide") -> list[tuple[int, float, float]]:
    bullet_count = min(len(slide.bullet_points), drawable_highlight_count(slide))
    if bullet_count <= 0:
        return []
    expected = set(range(1, bullet_count + 1))
    parsed: list[tuple[int, float, float]] = []
    seen = set()
    for cue in sorted(slide.highlight_cues, key=lambda item: item.start_ratio):
        index = _target_index(cue.target)
        if index is None or index not in expected or index in seen:
            continue
        parsed.append((index, cue.start_ratio, cue.end_ratio))
        seen.add(index)
    if seen == expected:
        return parsed
    return [
        (index, (index - 1) / bullet_count, index / bullet_count)
        for index in range(1, bullet_count + 1)
    ]


def drawable_highlight_count(slide: "Slide") -> int:
    if slide.visual.type == "comparison_table" and slide.visual.rows:
        return len(slide.visual.rows)
    if slide.visual.type == "metric_cards":
        card_count = len(slide.visual.metrics or slide.visual.items)
        if card_count:
            return card_count
    return len(slide.bullet_points)


def node_positions_in(count: int, with_side_notes: bool = False) -> list[tuple[float, float]]:
    count = max(NODE_MIN_COUNT, min(NODE_MAX_COUNT, count))
    center_x = NODE_CENTER_X_WITH_NOTES_IN if with_side_notes else NODE_CENTER_X_IN
    center_y = NODE_CENTER_Y_WITH_NOTES_IN if with_side_notes else NODE_CENTER_Y_IN
    radius_x = NODE_RADIUS_X_WITH_NOTES_IN if with_side_notes else NODE_RADIUS_X_IN
    radius_y = NODE_RADIUS_Y_WITH_NOTES_IN if with_side_notes else NODE_RADIUS_Y_IN
    if count == 1:
        return [(center_x - NODE_WIDTH_IN / 2, center_y - radius_y)]
    positions = []
    for index in range(count):
        angle = -math.pi / 2 + (2 * math.pi * index / count)
        node_center_x = center_x + radius_x * math.cos(angle)
        node_center_y = center_y + radius_y * math.sin(angle)
        positions.append((node_center_x - NODE_WIDTH_IN / 2, node_center_y - NODE_HEIGHT_IN / 2))
    return positions


def node_center_in(with_side_notes: bool = False) -> tuple[float, float]:
    if with_side_notes:
        return NODE_CENTER_X_WITH_NOTES_IN, NODE_CENTER_Y_WITH_NOTES_IN
    return NODE_CENTER_X_IN, NODE_CENTER_Y_IN


def highlight_box_for_slide(slide: "Slide", index: int) -> tuple[int, int, int, int]:
    visual_type = slide.visual.type
    if visual_type in {"process_flow", "timeline"}:
        count = max(1, min(4, len(slide.visual.items or slide.bullet_points)))
        x, y, width, height = process_step_geometry_in(slide, index, count)
        return (
            inch_to_px(x) - PROCESS_HIGHLIGHT_LEFT_INSET_PX,
            inch_to_px(y + PROCESS_HIGHLIGHT_TOP_OFFSET_IN),
            max(120, inch_to_px(width) - PROCESS_HIGHLIGHT_RIGHT_INSET_PX + PROCESS_HIGHLIGHT_LEFT_INSET_PX),
            inch_to_px(PROCESS_HIGHLIGHT_HEIGHT_IN),
        )
    if visual_type == "comparison_table" and slide.visual.rows:
        width = inch_to_px(content_width_in(slide))
        row_count = min(TABLE_MAX_ROWS, len(slide.visual.rows))
        available_height = TABLE_AVAILABLE_HEIGHT_WITH_NOTES_IN if has_side_notes(slide) else TABLE_AVAILABLE_HEIGHT_FULL_IN
        row_height = inch_to_px(
            min(TABLE_MAX_ROW_HEIGHT_IN, max(TABLE_MIN_ROW_HEIGHT_IN, available_height / max(1, row_count + 1)))
        )
        row_top = inch_to_px(TABLE_TOP_IN) + index * row_height
        return (
            inch_to_px(CONTENT_LEFT_IN) - TABLE_HIGHLIGHT_INSET_PX,
            row_top - TABLE_HIGHLIGHT_TOP_PAD_PX,
            width + TABLE_HIGHLIGHT_INSET_PX * 2,
            row_height + TABLE_HIGHLIGHT_TOP_PAD_PX + TABLE_HIGHLIGHT_BOTTOM_PAD_PX,
        )
    if visual_type == "metric_cards":
        x, y, width, height = metric_card_geometry_in(slide, index)
        inset = METRIC_CARD_HIGHLIGHT_INSET_PX
        return (
            inch_to_px(x) - inset,
            inch_to_px(y) - inset,
            inch_to_px(width) + inset * 2,
            inch_to_px(height) + inset * 2,
        )
    if visual_type == "ranking":
        x, y, width, height = ranking_highlight_geometry_in(slide, index)
        return (
            inch_to_px(x),
            inch_to_px(y) + RANKING_HIGHLIGHT_TOP_OFFSET_PX,
            inch_to_px(width),
            inch_to_px(height),
        )
    if visual_type == "illustration":
        if index == 1:
            return (
                inch_to_px(TAKEAWAY_PRIMARY_HIGHLIGHT_LEFT_IN),
                inch_to_px(TAKEAWAY_PRIMARY_HIGHLIGHT_TOP_IN),
                inch_to_px(TAKEAWAY_PRIMARY_HIGHLIGHT_WIDTH_IN),
                inch_to_px(TAKEAWAY_PRIMARY_HIGHLIGHT_HEIGHT_IN),
            )
        support_width = TAKEAWAY_SUPPORT_WIDTH_WITH_NOTES_IN if has_side_notes(slide) else TAKEAWAY_SUPPORT_WIDTH_FULL_IN
        y = TAKEAWAY_SUPPORT_TOP_IN + (index - 2) * TAKEAWAY_SUPPORT_STEP_IN
        return (
            inch_to_px(TAKEAWAY_SUPPORT_HIGHLIGHT_LEFT_IN),
            inch_to_px(y) - TAKEAWAY_HIGHLIGHT_INSET_PX,
            inch_to_px(support_width + 0.85),
            inch_to_px(TAKEAWAY_SUPPORT_HIGHLIGHT_HEIGHT_IN),
        )
    if visual_type in {"hierarchy", "ecosystem", "architecture"}:
        items = slide.visual.items or slide.bullet_points
        if slide.visual.items and len(slide.visual.items) != len(slide.bullet_points) and not has_side_notes(slide):
            center_x, center_y = node_center_in(has_side_notes(slide))
            return (
                inch_to_px(center_x - NODE_CENTER_WIDTH_IN / 2) - 8,
                inch_to_px(center_y - NODE_CENTER_HEIGHT_IN / 2) - 8,
                inch_to_px(NODE_CENTER_WIDTH_IN) + 16,
                inch_to_px(NODE_CENTER_HEIGHT_IN) + 16,
            )
        positions = node_positions_in(len(items), has_side_notes(slide))
        if 1 <= index <= len(positions):
            x, y = positions[index - 1]
            return inch_to_px(x) - 8, inch_to_px(y) - 8, inch_to_px(NODE_WIDTH_IN) + 16, inch_to_px(NODE_HEIGHT_IN) + 16

    step = BULLET_HIGHLIGHT_DETAIL_ROW_STEP_IN if slide.detail_points else BULLET_HIGHLIGHT_ROW_STEP_IN
    height = inch_to_px(BULLET_HIGHLIGHT_HEIGHT_IN)
    center_y = inch_to_px(BULLET_HIGHLIGHT_FIRST_CENTER_IN + (index - 1) * step)
    return inch_to_px(BULLET_HIGHLIGHT_LEFT_IN), center_y - height // 2, BULLET_HIGHLIGHT_WIDTH_PX, height


def _target_index(target: str) -> int | None:
    if not target.startswith("bullet_"):
        return None
    try:
        return int(target.split("_", 1)[1])
    except ValueError:
        return None
