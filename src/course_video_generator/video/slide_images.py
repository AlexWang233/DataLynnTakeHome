from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..layout import (
    ACCENT_RGB,
    BG_RGB,
    CONNECTOR_RGB,
    FALLBACK_ACCENT_BAR_WIDTH_PX,
    FALLBACK_BODY_BOLD_FONT_SIZE,
    FALLBACK_BODY_FONT_SIZE,
    FALLBACK_CAPTION_BOLD_FONT_SIZE,
    FALLBACK_CAPTION_FONT_SIZE,
    FALLBACK_CARD_HEIGHT_PX,
    FALLBACK_CARD_RADIUS_PX,
    FALLBACK_CARD_WIDTH_PX,
    FALLBACK_CONTENT_WIDTH_PX,
    FALLBACK_FUNNEL_LABEL_OFFSET_Y_PX,
    FALLBACK_LEFT_PX,
    FALLBACK_MAX_BULLETS,
    FALLBACK_MAX_METRICS,
    FALLBACK_MAX_NODES,
    FALLBACK_MAX_TABLE_COLUMNS,
    FALLBACK_MAX_TABLE_ROWS,
    FALLBACK_PROCESS_DETAIL_OFFSET_Y_PX,
    FALLBACK_PROCESS_MARKER_SIZE_PX,
    FALLBACK_QUADRANT_LABEL_PADDING_PX,
    FALLBACK_RANKING_MARKER_TEXT_OFFSET_X_PX,
    FALLBACK_RANKING_MARKER_TEXT_OFFSET_Y_PX,
    FALLBACK_RANKING_TEXT_MAX_LINES,
    FALLBACK_RANKING_TEXT_Y_OFFSET_PX,
    FALLBACK_SIDE_NOTES_HEIGHT_PX,
    FALLBACK_SIDE_NOTES_ITEM_START_Y_PX,
    FALLBACK_SIDE_NOTES_ITEM_STEP_PX,
    FALLBACK_SIDE_NOTES_LEFT_PX,
    FALLBACK_SIDE_NOTES_MAX_LINES,
    FALLBACK_SIDE_NOTES_PADDING_X_PX,
    FALLBACK_SIDE_NOTES_TEXT_WIDTH_PX,
    FALLBACK_SIDE_NOTES_TITLE_OFFSET_Y_PX,
    FALLBACK_SIDE_NOTES_TOP_PX,
    FALLBACK_SIDE_NOTES_WIDTH_PX,
    FALLBACK_NODE_TEXT_OFFSET_Y_PX,
    FALLBACK_SMALL_FONT_SIZE,
    FALLBACK_TABLE_AVAILABLE_HEIGHT_PX,
    FALLBACK_TABLE_BODY_MAX_LINES,
    FALLBACK_TABLE_CELL_PADDING_X_PX,
    FALLBACK_TABLE_CELL_PADDING_Y_PX,
    FALLBACK_TABLE_LEFT_PX,
    FALLBACK_TABLE_MAX_ROW_HEIGHT_PX,
    FALLBACK_TABLE_MIN_ROW_HEIGHT_PX,
    FALLBACK_TABLE_TOP_PX,
    FALLBACK_TITLE_FONT_SIZE,
    FALLBACK_TAKEAWAY_LABEL_OFFSET_Y_PX,
    FALLBACK_TAKEAWAY_PANEL_PADDING_PX,
    FALLBACK_TAKEAWAY_PRIMARY_MAX_LINES,
    FALLBACK_TAKEAWAY_PRIMARY_OFFSET_Y_PX,
    FALLBACK_TAKEAWAY_SCRIPT_MAX_LINES,
    FALLBACK_TAKEAWAY_SCRIPT_OFFSET_Y_PX,
    FALLBACK_TAKEAWAY_SUPPORT_MAX_LINES,
    FALLBACK_TAKEAWAY_SUPPORT_Y_OFFSET_PX,
    FALLBACK_TAKEAWAY_TEXT_GUTTER_PX,
    GRID_LINE_RGB,
    HIGHLIGHT_RGB,
    INK_RGB,
    MUTED_RGB,
    NODE_CENTER_HEIGHT_IN,
    NODE_CENTER_WIDTH_IN,
    NODE_HEIGHT_IN,
    NODE_WIDTH_IN,
    NOTES_BULLET_MAX_CHARS,
    NOTES_DETAIL_MAX_CHARS,
    NOTES_MAX_ITEMS,
    PANEL_RGB,
    POWERPOINT_EXPORT_FORMAT_PNG,
    POWERPOINT_EXPORT_TIMEOUT_SECONDS,
    RANKING_MARKER_SIZE_IN,
    RANKING_ROW_STEP_IN,
    RANKING_TEXT_HEIGHT_IN,
    RANKING_TEXT_LEFT_OFFSET_IN,
    RANKING_TEXT_TOP_OFFSET_IN,
    RANKING_TEXT_WIDTH_OFFSET_IN,
    RANKING_TOP_IN,
    TABLE_FIRST_COLUMN_MAX_IN,
    TABLE_FIRST_COLUMN_WIDTH_RATIO,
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
    VIDEO_HEIGHT_PX,
    VIDEO_WIDTH_PX,
    WHITE_RGB,
    CONTENT_LEFT_IN,
    content_width_in,
    funnel_layer_geometry_in,
    has_side_notes,
    inch_to_px,
    metric_card_geometry_in,
    node_center_in,
    node_positions_in,
    quadrant_geometry_in,
)
from ..models import CoursePlan, Slide


def export_slide_images(pptx_path: Path, course_plan: CoursePlan, output_dir: Path) -> list[Path]:
    """Create PNGs for the title slide plus each narrated content slide.

    The preferred path exports the actual PPTX through PowerPoint on Windows.
    If that is unavailable, we render simple static PNGs from the same course
    plan so MP4 composition remains runnable on developer machines.
    """

    output_dir.mkdir(parents=True, exist_ok=True)
    exported = _export_with_powerpoint(pptx_path, output_dir / "pptx-export")
    if exported and len(exported) >= len(course_plan.slides) + 1:
        return _copy_video_images(exported[: len(course_plan.slides) + 1], output_dir)

    return _render_video_images(course_plan, output_dir)


def _export_with_powerpoint(pptx_path: Path, output_dir: Path) -> list[Path]:
    if shutil.which("powershell") is None:
        return []
    output_dir.mkdir(parents=True, exist_ok=True)
    script = f"""
$ErrorActionPreference = "Stop"
$ppt = New-Object -ComObject PowerPoint.Application
$presentation = $ppt.Presentations.Open("{pptx_path.resolve()}", $true, $false, $false)
$presentation.SaveAs("{output_dir.resolve()}", {POWERPOINT_EXPORT_FORMAT_PNG})
$presentation.Close()
$ppt.Quit()
"""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            check=True,
            capture_output=True,
            text=True,
            timeout=POWERPOINT_EXPORT_TIMEOUT_SECONDS,
        )
    except (subprocess.SubprocessError, OSError):
        return []
    return sorted([*output_dir.glob("*.PNG"), *output_dir.glob("*.png")], key=_exported_slide_sort_key)


def _exported_slide_sort_key(path: Path) -> tuple[int, str]:
    match = re.search(r"(\d+)", path.stem)
    if match:
        return int(match.group(1)), path.name.lower()
    return 0, path.name.lower()


def _copy_video_images(images: list[Path], output_dir: Path) -> list[Path]:
    if not images:
        return []
    paths = []
    title_target = output_dir / "title-slide.png"
    shutil.copyfile(images[0], title_target)
    paths.append(title_target)
    for index, image in enumerate(images[1:], start=1):
        target = output_dir / f"slide-{index:03d}.png"
        shutil.copyfile(image, target)
        paths.append(target)
    return paths


def _render_video_images(course_plan: CoursePlan, output_dir: Path) -> list[Path]:
    fonts = _load_fonts()
    paths = [_render_title_image(course_plan, output_dir, fonts)]
    for slide in course_plan.slides:
        image = Image.new("RGB", (VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX), BG_RGB)
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, FALLBACK_ACCENT_BAR_WIDTH_PX, VIDEO_HEIGHT_PX), fill=ACCENT_RGB)
        draw.text((FALLBACK_LEFT_PX, 44), course_plan.course_title, fill=MUTED_RGB, font=fonts["small"])
        _draw_wrapped_text(draw, slide.title, (FALLBACK_LEFT_PX, 90), FALLBACK_CONTENT_WIDTH_PX, fonts["title"], INK_RGB, max_lines=2)
        _draw_visual(draw, slide, fonts)
        path = output_dir / f"slide-{slide.slide_number:03d}.png"
        image.save(path)
        paths.append(path)
    return paths


def _render_title_image(course_plan: CoursePlan, output_dir: Path, fonts: dict[str, ImageFont.FreeTypeFont]) -> Path:
    image = Image.new("RGB", (VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX), BG_RGB)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, FALLBACK_ACCENT_BAR_WIDTH_PX, VIDEO_HEIGHT_PX), fill=ACCENT_RGB)
    draw.text((FALLBACK_LEFT_PX, 58), "COURSE VIDEO", fill=ACCENT_RGB, font=fonts["small_bold"])
    _draw_wrapped_text(draw, course_plan.course_title, (FALLBACK_LEFT_PX, 130), FALLBACK_CONTENT_WIDTH_PX, fonts["title"], INK_RGB, max_lines=2)
    if course_plan.audience:
        _draw_wrapped_text(draw, course_plan.audience, (76, 250), 900, fonts["caption"], MUTED_RGB, max_lines=2)
    y = 340
    for objective in course_plan.learning_objectives[:FALLBACK_MAX_BULLETS]:
        draw.ellipse((78, y + 10, 92, y + 24), fill=HIGHLIGHT_RGB)
        _draw_wrapped_text(draw, objective, (112, y), 1000, fonts["body"], INK_RGB, max_lines=1)
        y += 62
    path = output_dir / "title-slide.png"
    image.save(path)
    return path


def _draw_visual(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    visual_type = slide.visual.type
    if visual_type == "comparison_table" and slide.visual.columns and slide.visual.rows:
        _draw_table(draw, slide, fonts)
    elif visual_type == "metric_cards":
        _draw_metric_cards(draw, slide, fonts)
    elif visual_type in {"process_flow", "timeline"}:
        _draw_process(draw, slide, fonts)
    elif visual_type == "funnel":
        _draw_funnel(draw, slide, fonts)
    elif visual_type == "quadrant":
        _draw_quadrant(draw, slide, fonts)
    elif visual_type == "ranking":
        _draw_ranking(draw, slide, fonts)
    elif visual_type in {"hierarchy", "ecosystem", "architecture"}:
        _draw_node_map(draw, slide, fonts)
    elif visual_type == "illustration":
        _draw_takeaway(draw, slide, fonts)
    else:
        _draw_bullets(draw, slide, fonts)


def _draw_bullets(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    y = 210
    for index, bullet in enumerate(slide.bullet_points[:FALLBACK_MAX_BULLETS], start=1):
        draw.ellipse((76, y + 10, 92, y + 26), fill=HIGHLIGHT_RGB)
        _draw_wrapped_text(draw, bullet, (110, y), 1010, fonts["body"], INK_RGB, max_lines=2)
        detail = slide.detail_points[index - 1] if index - 1 < len(slide.detail_points) else ""
        if detail:
            _draw_wrapped_text(draw, detail, (130, y + 42), 950, fonts["caption"], MUTED_RGB, max_lines=1)
        y += 95


def _draw_table(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    columns = slide.visual.columns[:FALLBACK_MAX_TABLE_COLUMNS]
    rows = [row[: len(columns)] for row in slide.visual.rows[:FALLBACK_MAX_TABLE_ROWS]]
    x0, y0 = FALLBACK_TABLE_LEFT_PX, FALLBACK_TABLE_TOP_PX
    table_w = inch_to_px(content_width_in(slide))
    row_h = max(FALLBACK_TABLE_MIN_ROW_HEIGHT_PX, min(FALLBACK_TABLE_MAX_ROW_HEIGHT_PX, FALLBACK_TABLE_AVAILABLE_HEIGHT_PX // max(1, len(rows) + 1)))
    column_widths = _table_column_widths(table_w, len(columns))
    column_lefts = _column_lefts(x0, column_widths)
    for col, text in enumerate(columns):
        box = (column_lefts[col], y0, column_lefts[col] + column_widths[col], y0 + row_h)
        draw.rectangle(box, fill=ACCENT_RGB)
        _draw_wrapped_text(
            draw,
            text,
            (box[0] + FALLBACK_TABLE_CELL_PADDING_X_PX, box[1] + FALLBACK_TABLE_CELL_PADDING_Y_PX),
            column_widths[col] - FALLBACK_TABLE_CELL_PADDING_X_PX * 2,
            fonts["caption_bold"],
            WHITE_RGB,
            1,
        )
    for row_index, row in enumerate(rows, start=1):
        for col, _ in enumerate(columns):
            text = row[col] if col < len(row) else ""
            box = (
                column_lefts[col],
                y0 + row_index * row_h,
                column_lefts[col] + column_widths[col],
                y0 + (row_index + 1) * row_h,
            )
            draw.rectangle(box, fill=PANEL_RGB if row_index % 2 else BG_RGB, outline=GRID_LINE_RGB)
            _draw_wrapped_text(
                draw,
                text,
                (box[0] + FALLBACK_TABLE_CELL_PADDING_X_PX, box[1] + FALLBACK_TABLE_CELL_PADDING_Y_PX),
                column_widths[col] - FALLBACK_TABLE_CELL_PADDING_X_PX * 2,
                fonts["caption"],
                INK_RGB,
                FALLBACK_TABLE_BODY_MAX_LINES,
            )
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_takeaway(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    support_width = TAKEAWAY_SUPPORT_WIDTH_WITH_NOTES_IN if has_side_notes(slide) else TAKEAWAY_SUPPORT_WIDTH_FULL_IN
    panel_box = (
        inch_to_px(TAKEAWAY_PANEL_LEFT_IN),
        inch_to_px(TAKEAWAY_PANEL_TOP_IN),
        inch_to_px(TAKEAWAY_PANEL_LEFT_IN + TAKEAWAY_PANEL_WIDTH_IN),
        inch_to_px(TAKEAWAY_PANEL_TOP_IN + TAKEAWAY_PANEL_HEIGHT_IN),
    )
    draw.rounded_rectangle(panel_box, radius=FALLBACK_CARD_RADIUS_PX, fill=PANEL_RGB, outline=ACCENT_RGB)
    draw.text(
        (panel_box[0] + FALLBACK_TAKEAWAY_PANEL_PADDING_PX, panel_box[1] + FALLBACK_TAKEAWAY_LABEL_OFFSET_Y_PX),
        "核心结论",
        fill=ACCENT_RGB,
        font=fonts["caption_bold"],
    )
    primary = slide.bullet_points[0] if slide.bullet_points else slide.title
    panel_text_x = panel_box[0] + FALLBACK_TAKEAWAY_PANEL_PADDING_PX
    panel_text_width = panel_box[2] - panel_box[0] - FALLBACK_TAKEAWAY_TEXT_GUTTER_PX
    _draw_wrapped_text(
        draw,
        primary,
        (panel_text_x, panel_box[1] + FALLBACK_TAKEAWAY_PRIMARY_OFFSET_Y_PX),
        panel_text_width,
        fonts["body_bold"],
        INK_RGB,
        FALLBACK_TAKEAWAY_PRIMARY_MAX_LINES,
    )
    _draw_wrapped_text(
        draw,
        slide.speaker_script,
        (panel_text_x, panel_box[1] + FALLBACK_TAKEAWAY_SCRIPT_OFFSET_Y_PX),
        panel_text_width,
        fonts["caption"],
        MUTED_RGB,
        FALLBACK_TAKEAWAY_SCRIPT_MAX_LINES,
    )

    for index, bullet in enumerate(slide.bullet_points[1:4], start=1):
        y = inch_to_px(TAKEAWAY_SUPPORT_TOP_IN + (index - 1) * TAKEAWAY_SUPPORT_STEP_IN)
        draw.text((inch_to_px(TAKEAWAY_SUPPORT_LEFT_IN), y), f"{index:02d}", fill=HIGHLIGHT_RGB, font=fonts["caption_bold"])
        detail = slide.detail_points[index] if index < len(slide.detail_points) else ""
        text = f"{bullet}: {detail}" if detail else bullet
        _draw_wrapped_text(
            draw,
            text,
            (inch_to_px(TAKEAWAY_SUPPORT_TEXT_LEFT_IN), y + FALLBACK_TAKEAWAY_SUPPORT_Y_OFFSET_PX),
            inch_to_px(support_width),
            fonts["body"],
            INK_RGB,
            FALLBACK_TAKEAWAY_SUPPORT_MAX_LINES,
        )
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _table_column_widths(table_width: int, column_count: int) -> list[int]:
    if column_count <= 0:
        return []
    if column_count == 1:
        return [table_width]
    first_width = min(inch_to_px(TABLE_FIRST_COLUMN_MAX_IN), round(table_width * TABLE_FIRST_COLUMN_WIDTH_RATIO))
    remaining_width = table_width - first_width
    other_width = remaining_width // (column_count - 1)
    widths = [first_width] + [other_width] * (column_count - 1)
    widths[-1] += table_width - sum(widths)
    return widths


def _column_lefts(start_x: int, widths: list[int]) -> list[int]:
    lefts = []
    current = start_x
    for width in widths:
        lefts.append(current)
        current += width
    return lefts


def _draw_metric_cards(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    metrics = slide.visual.metrics[:FALLBACK_MAX_METRICS]
    items = metrics or [{"value": f"{i:02d}", "label": item, "context": ""} for i, item in enumerate(slide.visual.items[:FALLBACK_MAX_METRICS], start=1)]
    for index, metric in enumerate(items, start=1):
        x_in, y_in, width_in, height_in = metric_card_geometry_in(slide, index)
        x, y = inch_to_px(x_in), inch_to_px(y_in)
        card_width = inch_to_px(width_in)
        card_height = inch_to_px(height_in)
        draw.rounded_rectangle(
            (x, y, x + card_width, y + card_height),
            radius=FALLBACK_CARD_RADIUS_PX,
            fill=PANEL_RGB,
            outline=GRID_LINE_RGB,
        )
        draw.text((x + 22, y + 22), metric.get("value", ""), fill=HIGHLIGHT_RGB, font=fonts["body_bold"])
        text_x = x + min(150, max(86, card_width // 3))
        text_width = max(120, card_width - (text_x - x) - 24)
        _draw_wrapped_text(draw, metric.get("label", ""), (text_x, y + 20), text_width, fonts["caption_bold"], INK_RGB, 1)
        _draw_wrapped_text(draw, metric.get("context", ""), (text_x, y + 56), text_width, fonts["caption"], MUTED_RGB, 1)
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_process(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    items = (slide.visual.items or slide.bullet_points)[:FALLBACK_MAX_BULLETS]
    width = inch_to_px(content_width_in(slide))
    step_w = width // max(1, len(items))
    for index, item in enumerate(items, start=1):
        x, y = FALLBACK_TABLE_LEFT_PX + (index - 1) * step_w, 220
        draw.ellipse(
            (x, y, x + FALLBACK_PROCESS_MARKER_SIZE_PX, y + FALLBACK_PROCESS_MARKER_SIZE_PX),
            fill=HIGHLIGHT_RGB if index == 1 else ACCENT_RGB,
        )
        draw.text((x + 14, y + 8), str(index), fill=WHITE_RGB, font=fonts["caption_bold"])
        if index < len(items):
            draw.rectangle((x + 52, y + 20, x + step_w - 18, y + 24), fill=ACCENT_RGB)
        _draw_wrapped_text(draw, item, (x, y + 70), step_w - 22, fonts["body"], INK_RGB, 2)
        detail = slide.detail_points[index - 1] if index - 1 < len(slide.detail_points) else ""
        if detail:
            _draw_wrapped_text(draw, detail, (x, y + FALLBACK_PROCESS_DETAIL_OFFSET_Y_PX), step_w - 22, fonts["caption"], MUTED_RGB, 2)
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_ranking(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    items = (slide.bullet_points or slide.visual.items)[:FALLBACK_MAX_BULLETS]
    left = FALLBACK_TABLE_LEFT_PX
    text_x = inch_to_px(CONTENT_LEFT_IN + RANKING_TEXT_LEFT_OFFSET_IN)
    text_width = inch_to_px(content_width_in(slide) - RANKING_TEXT_WIDTH_OFFSET_IN)
    marker_size = inch_to_px(RANKING_MARKER_SIZE_IN)
    for index, item in enumerate(items, start=1):
        y = inch_to_px(RANKING_TOP_IN + (index - 1) * RANKING_ROW_STEP_IN)
        draw.ellipse(
            (left, y, left + marker_size, y + marker_size),
            fill=HIGHLIGHT_RGB if index == 1 else ACCENT_RGB,
        )
        draw.text(
            (left + FALLBACK_RANKING_MARKER_TEXT_OFFSET_X_PX, y + FALLBACK_RANKING_MARKER_TEXT_OFFSET_Y_PX),
            str(index),
            fill=WHITE_RGB,
            font=fonts["caption_bold"],
        )
        _draw_wrapped_text(
            draw,
            item,
            (text_x, y + inch_to_px(RANKING_TEXT_TOP_OFFSET_IN) + FALLBACK_RANKING_TEXT_Y_OFFSET_PX),
            text_width,
            fonts["body_bold"] if index == 1 else fonts["body"],
            INK_RGB,
            FALLBACK_RANKING_TEXT_MAX_LINES,
        )
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_node_map(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    items = (slide.visual.items or slide.bullet_points)[:FALLBACK_MAX_NODES]
    with_notes = has_side_notes(slide)
    positions = node_positions_in(len(items), with_notes)
    center_x_in, center_y_in = node_center_in(with_notes)
    center_x = inch_to_px(center_x_in)
    center_y = inch_to_px(center_y_in)
    node_w = inch_to_px(NODE_WIDTH_IN)
    node_h = inch_to_px(NODE_HEIGHT_IN)
    for x_in, y_in in positions:
        x = inch_to_px(x_in)
        y = inch_to_px(y_in)
        draw.line((x + node_w // 2, y + node_h // 2, center_x, center_y), fill=CONNECTOR_RGB, width=3)

    center_box = (
        inch_to_px(center_x_in - NODE_CENTER_WIDTH_IN / 2),
        inch_to_px(center_y_in - NODE_CENTER_HEIGHT_IN / 2),
        inch_to_px(center_x_in + NODE_CENTER_WIDTH_IN / 2),
        inch_to_px(center_y_in + NODE_CENTER_HEIGHT_IN / 2),
    )
    draw.ellipse(center_box, fill=ACCENT_RGB)
    _draw_wrapped_text(draw, slide.visual.title or slide.title, (center_x - 65, center_y - 14), 130, fonts["caption_bold"], WHITE_RGB, 1)
    for item, (x_in, y_in) in zip(items, positions):
        x = inch_to_px(x_in)
        y = inch_to_px(y_in)
        draw.rounded_rectangle((x, y, x + node_w, y + node_h), radius=FALLBACK_CARD_RADIUS_PX, fill=PANEL_RGB, outline=CONNECTOR_RGB)
        _draw_wrapped_text(draw, item, (x + 12, y + FALLBACK_NODE_TEXT_OFFSET_Y_PX), node_w - 24, fonts["caption_bold"], INK_RGB, 2)
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_funnel(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    items = (slide.visual.items or slide.bullet_points)[:FALLBACK_MAX_BULLETS + 1]
    for index, item in enumerate(items, start=1):
        x_in, y_in, width_in, height_in = funnel_layer_geometry_in(slide, index, len(items))
        x, y = inch_to_px(x_in), inch_to_px(y_in)
        width, height = inch_to_px(width_in), inch_to_px(height_in)
        fill = HIGHLIGHT_RGB if index == 1 else (ACCENT_RGB if index % 2 else PANEL_RGB)
        text_fill = WHITE_RGB if index in {1, 3, 5} else INK_RGB
        draw.rounded_rectangle((x, y, x + width, y + height), radius=FALLBACK_CARD_RADIUS_PX, fill=fill)
        _draw_wrapped_text(
            draw,
            item,
            (x + 20, y + FALLBACK_FUNNEL_LABEL_OFFSET_Y_PX),
            width - 40,
            fonts["caption_bold"],
            text_fill,
            1,
        )
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_quadrant(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    x_in, y_in, width_in, height_in = quadrant_geometry_in(slide)
    x0, y0 = inch_to_px(x_in), inch_to_px(y_in)
    width, height = inch_to_px(width_in), inch_to_px(height_in)
    draw.rectangle((x0, y0, x0 + width, y0 + height), outline=CONNECTOR_RGB, width=2)
    draw.line((x0 + width // 2, y0 + 12, x0 + width // 2, y0 + height - 12), fill=CONNECTOR_RGB, width=2)
    draw.line((x0 + 12, y0 + height // 2, x0 + width - 12, y0 + height // 2), fill=CONNECTOR_RGB, width=2)
    labels = slide.visual.axes[:2] or slide.visual.relationships[:2]
    if labels:
        _draw_wrapped_text(draw, labels[0], (x0 + width - 190, y0 + height + 10), 180, fonts["small"], MUTED_RGB, 1)
    if len(labels) > 1:
        _draw_wrapped_text(draw, labels[1], (x0 + 8, y0 - 28), 180, fonts["small"], MUTED_RGB, 1)

    items = (slide.visual.items or _combined_bullets(slide))[:4]
    positions = [
        (x0 + FALLBACK_QUADRANT_LABEL_PADDING_PX, y0 + FALLBACK_QUADRANT_LABEL_PADDING_PX),
        (x0 + width // 2 + FALLBACK_QUADRANT_LABEL_PADDING_PX, y0 + FALLBACK_QUADRANT_LABEL_PADDING_PX),
        (x0 + FALLBACK_QUADRANT_LABEL_PADDING_PX, y0 + height // 2 + FALLBACK_QUADRANT_LABEL_PADDING_PX),
        (x0 + width // 2 + FALLBACK_QUADRANT_LABEL_PADDING_PX, y0 + height // 2 + FALLBACK_QUADRANT_LABEL_PADDING_PX),
    ]
    item_width = width // 2 - FALLBACK_QUADRANT_LABEL_PADDING_PX * 2
    for item, position in zip(items, positions):
        _draw_wrapped_text(draw, item, position, item_width, fonts["caption_bold"], INK_RGB, 2)
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_side_notes(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    x, y = FALLBACK_SIDE_NOTES_LEFT_PX, FALLBACK_SIDE_NOTES_TOP_PX
    draw.rounded_rectangle(
        (x, y, x + FALLBACK_SIDE_NOTES_WIDTH_PX, y + FALLBACK_SIDE_NOTES_HEIGHT_PX),
        radius=FALLBACK_CARD_RADIUS_PX,
        fill=WHITE_RGB,
        outline=GRID_LINE_RGB,
    )
    draw.text(
        (x + FALLBACK_SIDE_NOTES_PADDING_X_PX, y + FALLBACK_SIDE_NOTES_TITLE_OFFSET_Y_PX),
        "NOTES",
        fill=ACCENT_RGB,
        font=fonts["small_bold"],
    )
    note_y = y + FALLBACK_SIDE_NOTES_ITEM_START_Y_PX
    for note in _side_note_labels(slide):
        _draw_wrapped_text(
            draw,
            note,
            (x + FALLBACK_SIDE_NOTES_PADDING_X_PX, note_y),
            FALLBACK_SIDE_NOTES_TEXT_WIDTH_PX,
            fonts["caption"],
            INK_RGB,
            FALLBACK_SIDE_NOTES_MAX_LINES,
        )
        note_y += FALLBACK_SIDE_NOTES_ITEM_STEP_PX


def _combined_bullets(slide: Slide) -> list[str]:
    items = []
    for index, bullet in enumerate(slide.bullet_points, start=1):
        detail = slide.detail_points[index - 1] if index - 1 < len(slide.detail_points) else ""
        items.append(f"{bullet}: {detail}" if detail else bullet)
    return items


def _compact_side_note(bullet: str, detail: str = "") -> str:
    label = _shorten(bullet, NOTES_BULLET_MAX_CHARS)
    if not detail:
        return label
    return f"{label}\n{_shorten(detail, NOTES_DETAIL_MAX_CHARS)}"


def _side_note_labels(slide: Slide) -> list[str]:
    labels_by_target = {cue.target: cue.label for cue in slide.highlight_cues if cue.label.strip()}
    notes = []
    for index, bullet in enumerate(slide.bullet_points[:NOTES_MAX_ITEMS], start=1):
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


def _draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    max_width: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    max_lines: int = 3,
) -> None:
    lines = _wrap_text(draw, text, max_width, font, max_lines)
    x, y = xy
    line_height = int(font.size * 1.25)
    for line in lines:
        draw.text((x, y), line, fill=fill, font=font)
        y += line_height


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, max_width: int, font: ImageFont.FreeTypeFont, max_lines: int) -> list[str]:
    lines: list[str] = []
    for raw_line in text.splitlines() or [""]:
        current = ""
        for char in raw_line:
            candidate = current + char
            if draw.textlength(candidate, font=font) <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = char
                if len(lines) >= max_lines:
                    return lines[:max_lines]
        if current and len(lines) < max_lines:
            lines.append(current)
        if len(lines) >= max_lines:
            break
    return lines[:max_lines]


def _shorten(text: str, max_chars: int) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return cleaned
    if max_chars <= 3:
        return cleaned[:max_chars]
    return cleaned[: max_chars - 3].rstrip() + "..."


def _load_fonts() -> dict[str, ImageFont.FreeTypeFont]:
    font_path = _font_path()
    return {
        "title": ImageFont.truetype(font_path, FALLBACK_TITLE_FONT_SIZE),
        "body": ImageFont.truetype(font_path, FALLBACK_BODY_FONT_SIZE),
        "body_bold": ImageFont.truetype(font_path, FALLBACK_BODY_BOLD_FONT_SIZE),
        "caption": ImageFont.truetype(font_path, FALLBACK_CAPTION_FONT_SIZE),
        "caption_bold": ImageFont.truetype(font_path, FALLBACK_CAPTION_BOLD_FONT_SIZE),
        "small": ImageFont.truetype(font_path, FALLBACK_SMALL_FONT_SIZE),
        "small_bold": ImageFont.truetype(font_path, FALLBACK_SMALL_FONT_SIZE),
    }


def _font_path() -> str:
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    raise RuntimeError("No usable font found for fallback slide image rendering")
