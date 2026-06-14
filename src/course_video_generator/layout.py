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

CONTENT_LEFT_IN = 0.95
CONTENT_FULL_WIDTH_IN = 12.8
CONTENT_WITH_NOTES_WIDTH_IN = 10.15
NOTES_LEFT_IN = 11.65
NOTES_WIDTH_IN = 2.95

BULLET_TOP_IN = 2.45
BULLET_STEP_IN = 1.0
BULLET_DETAIL_STEP_IN = 1.12
BULLET_DOT_LEFT_IN = 1.0
BULLET_DOT_TOP_OFFSET_IN = 0.12
BULLET_TEXT_LEFT_IN = 1.3
BULLET_TEXT_HEIGHT_IN = 0.7

TABLE_TOP_IN = 2.3
RANKING_TOP_IN = 2.35
PROCESS_TOP_IN = 2.5
METRIC_CARD_TOP_IN = 2.35

NODE_CENTER_X_IN = 7.3
NODE_CENTER_Y_IN = 3.75
NODE_CENTER_WIDTH_IN = 2.1
NODE_CENTER_HEIGHT_IN = 1.0
NODE_WIDTH_IN = 2.45
NODE_HEIGHT_IN = 0.86
NODE_RADIUS_X_IN = 5.35
NODE_RADIUS_Y_IN = 2.15
NODE_MIN_COUNT = 1
NODE_MAX_COUNT = 8

TITLE_SLIDE_SECONDS = 3.0
FPS = 30
AUDIO_FPS = 44100

SUBTITLE_BOX_WIDTH_PX = 1120
SUBTITLE_BOX_HEIGHT_PX = 82
SUBTITLE_TEXT_WIDTH_PX = 1080
SUBTITLE_TEXT_HEIGHT_PX = 72
SUBTITLE_BOX_BOTTOM_MARGIN_PX = 30
SUBTITLE_TEXT_BOTTOM_MARGIN_PX = 36


def inch_to_px(value: float) -> int:
    return round(value * PX_PER_INCH)


def has_side_notes(slide: "Slide") -> bool:
    return slide.visual.type != "none" and slide.composition.supporting_text_role == "side_notes"


def content_width_in(slide: "Slide") -> float:
    return CONTENT_WITH_NOTES_WIDTH_IN if has_side_notes(slide) else CONTENT_FULL_WIDTH_IN


def effective_highlight_cues(slide: "Slide") -> list[tuple[int, float, float]]:
    bullet_count = len(slide.bullet_points)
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


def node_positions_in(count: int) -> list[tuple[float, float]]:
    count = max(NODE_MIN_COUNT, min(NODE_MAX_COUNT, count))
    if count == 1:
        return [(NODE_CENTER_X_IN - NODE_WIDTH_IN / 2, NODE_CENTER_Y_IN - NODE_RADIUS_Y_IN)]
    positions = []
    for index in range(count):
        angle = -math.pi / 2 + (2 * math.pi * index / count)
        center_x = NODE_CENTER_X_IN + NODE_RADIUS_X_IN * math.cos(angle)
        center_y = NODE_CENTER_Y_IN + NODE_RADIUS_Y_IN * math.sin(angle)
        positions.append((center_x - NODE_WIDTH_IN / 2, center_y - NODE_HEIGHT_IN / 2))
    return positions


def highlight_box_for_slide(slide: "Slide", index: int) -> tuple[int, int, int, int]:
    visual_type = slide.visual.type
    if visual_type in {"process_flow", "timeline"}:
        count = max(1, min(4, len(slide.visual.items or slide.bullet_points)))
        total_width = 1000 if has_side_notes(slide) else inch_to_px(CONTENT_FULL_WIDTH_IN)
        step_width = total_width // count
        return (
            inch_to_px(0.82) + (index - 1) * step_width,
            inch_to_px(PROCESS_TOP_IN + 0.55),
            max(120, step_width - 18),
            inch_to_px(1.15),
        )
    if visual_type == "comparison_table" and slide.visual.rows:
        width = 1010 if has_side_notes(slide) else inch_to_px(CONTENT_FULL_WIDTH_IN)
        row_count = min(5, len(slide.visual.rows))
        row_height = max(58, min(92, 310 // max(1, row_count + 1)))
        return inch_to_px(0.85), inch_to_px(TABLE_TOP_IN) + index * row_height + 8, width, row_height
    if visual_type == "metric_cards":
        row, col = divmod(index - 1, 2)
        return inch_to_px(0.85) + col * 520, inch_to_px(METRIC_CARD_TOP_IN) + row * 145 + 4, 490, 116
    if visual_type == "ranking":
        return inch_to_px(0.85), inch_to_px(RANKING_TOP_IN) + (index - 1) * 78 + 8, 1040, 62
    if visual_type in {"hierarchy", "ecosystem", "architecture"}:
        positions = node_positions_in(len(slide.visual.items or slide.bullet_points))
        if 1 <= index <= len(positions):
            x, y = positions[index - 1]
            return inch_to_px(x) - 8, inch_to_px(y) - 8, inch_to_px(NODE_WIDTH_IN) + 16, inch_to_px(NODE_HEIGHT_IN) + 16

    step = BULLET_DETAIL_STEP_IN if slide.detail_points else BULLET_STEP_IN
    y = inch_to_px(BULLET_TOP_IN + (index - 1) * step) - 4
    return inch_to_px(0.85), y, 1040, inch_to_px(0.8)


def _target_index(target: str) -> int | None:
    if not target.startswith("bullet_"):
        return None
    try:
        return int(target.split("_", 1)[1])
    except ValueError:
        return None
