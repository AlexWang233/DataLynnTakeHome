from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..layout import (
    ACCENT_RGB,
    BG_RGB,
    HIGHLIGHT_RGB,
    INK_RGB,
    MUTED_RGB,
    NODE_CENTER_HEIGHT_IN,
    NODE_CENTER_WIDTH_IN,
    NODE_CENTER_X_IN,
    NODE_CENTER_Y_IN,
    NODE_HEIGHT_IN,
    NODE_WIDTH_IN,
    PANEL_RGB,
    VIDEO_HEIGHT_PX,
    VIDEO_WIDTH_PX,
    WHITE_RGB,
    has_side_notes,
    inch_to_px,
    node_positions_in,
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
$presentation.SaveAs("{output_dir.resolve()}", 18)
$presentation.Close()
$ppt.Quit()
"""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except (subprocess.SubprocessError, OSError):
        return []
    return sorted(output_dir.glob("*.PNG")) + sorted(output_dir.glob("*.png"))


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
        draw.rectangle((0, 0, 14, VIDEO_HEIGHT_PX), fill=ACCENT_RGB)
        draw.text((72, 44), course_plan.course_title, fill=MUTED_RGB, font=fonts["small"])
        _draw_wrapped_text(draw, slide.title, (72, 90), 1030, fonts["title"], INK_RGB, max_lines=2)
        _draw_visual(draw, slide, fonts)
        path = output_dir / f"slide-{slide.slide_number:03d}.png"
        image.save(path)
        paths.append(path)
    return paths


def _render_title_image(course_plan: CoursePlan, output_dir: Path, fonts: dict[str, ImageFont.FreeTypeFont]) -> Path:
    image = Image.new("RGB", (VIDEO_WIDTH_PX, VIDEO_HEIGHT_PX), BG_RGB)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 14, VIDEO_HEIGHT_PX), fill=ACCENT_RGB)
    draw.text((72, 58), "COURSE VIDEO", fill=ACCENT_RGB, font=fonts["small_bold"])
    _draw_wrapped_text(draw, course_plan.course_title, (72, 130), 1030, fonts["title"], INK_RGB, max_lines=2)
    if course_plan.audience:
        _draw_wrapped_text(draw, course_plan.audience, (76, 250), 900, fonts["caption"], MUTED_RGB, max_lines=2)
    y = 340
    for objective in course_plan.learning_objectives[:4]:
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
    elif visual_type in {"hierarchy", "ecosystem", "architecture"}:
        _draw_node_map(draw, slide, fonts)
    else:
        _draw_bullets(draw, slide, fonts)


def _draw_bullets(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    y = 210
    for index, bullet in enumerate(slide.bullet_points[:4], start=1):
        draw.ellipse((76, y + 10, 92, y + 26), fill=HIGHLIGHT_RGB)
        _draw_wrapped_text(draw, bullet, (110, y), 1010, fonts["body"], INK_RGB, max_lines=2)
        detail = slide.detail_points[index - 1] if index - 1 < len(slide.detail_points) else ""
        if detail:
            _draw_wrapped_text(draw, detail, (130, y + 42), 950, fonts["caption"], MUTED_RGB, max_lines=1)
        y += 95


def _draw_table(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    columns = slide.visual.columns[:4]
    rows = [row[: len(columns)] for row in slide.visual.rows[:5]]
    x0, y0 = 76, 190
    table_w = 1060 if has_side_notes(slide) else 1120
    row_h = max(58, min(92, 310 // max(1, len(rows) + 1)))
    col_w = table_w // max(1, len(columns))
    for col, text in enumerate(columns):
        box = (x0 + col * col_w, y0, x0 + (col + 1) * col_w, y0 + row_h)
        draw.rectangle(box, fill=ACCENT_RGB)
        _draw_wrapped_text(draw, text, (box[0] + 10, box[1] + 12), col_w - 20, fonts["caption_bold"], WHITE_RGB, 1)
    for row_index, row in enumerate(rows, start=1):
        for col, _ in enumerate(columns):
            text = row[col] if col < len(row) else ""
            box = (x0 + col * col_w, y0 + row_index * row_h, x0 + (col + 1) * col_w, y0 + (row_index + 1) * row_h)
            draw.rectangle(box, fill=PANEL_RGB if row_index % 2 else BG_RGB, outline=(218, 226, 224))
            _draw_wrapped_text(draw, text, (box[0] + 10, box[1] + 12), col_w - 20, fonts["caption"], INK_RGB, 2)
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_metric_cards(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    metrics = slide.visual.metrics[:4]
    items = metrics or [{"value": f"{i:02d}", "label": item, "context": ""} for i, item in enumerate(slide.visual.items[:4], start=1)]
    for index, metric in enumerate(items):
        row, col = divmod(index, 2)
        x, y = 76 + col * 520, 200 + row * 145
        draw.rounded_rectangle((x, y, x + 480, y + 110), radius=8, fill=PANEL_RGB, outline=(218, 226, 224))
        draw.text((x + 22, y + 22), metric.get("value", ""), fill=HIGHLIGHT_RGB, font=fonts["body_bold"])
        _draw_wrapped_text(draw, metric.get("label", ""), (x + 150, y + 20), 300, fonts["caption_bold"], INK_RGB, 1)
        _draw_wrapped_text(draw, metric.get("context", ""), (x + 150, y + 56), 300, fonts["caption"], MUTED_RGB, 1)


def _draw_process(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    items = (slide.visual.items or slide.bullet_points)[:4]
    width = 1000 if has_side_notes(slide) else 1120
    step_w = width // max(1, len(items))
    for index, item in enumerate(items, start=1):
        x, y = 76 + (index - 1) * step_w, 220
        draw.ellipse((x, y, x + 42, y + 42), fill=HIGHLIGHT_RGB if index == 1 else ACCENT_RGB)
        draw.text((x + 14, y + 8), str(index), fill=WHITE_RGB, font=fonts["caption_bold"])
        if index < len(items):
            draw.rectangle((x + 52, y + 20, x + step_w - 18, y + 24), fill=ACCENT_RGB)
        _draw_wrapped_text(draw, item, (x, y + 70), step_w - 22, fonts["body"], INK_RGB, 2)
    if has_side_notes(slide):
        _draw_side_notes(draw, slide, fonts)


def _draw_node_map(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    items = (slide.visual.items or slide.bullet_points)[:8]
    positions = node_positions_in(len(items))
    center_x = inch_to_px(NODE_CENTER_X_IN)
    center_y = inch_to_px(NODE_CENTER_Y_IN)
    node_w = inch_to_px(NODE_WIDTH_IN)
    node_h = inch_to_px(NODE_HEIGHT_IN)
    for x_in, y_in in positions:
        x = inch_to_px(x_in)
        y = inch_to_px(y_in)
        draw.line((x + node_w // 2, y + node_h // 2, center_x, center_y), fill=(204, 217, 214), width=3)

    center_box = (
        inch_to_px(NODE_CENTER_X_IN - NODE_CENTER_WIDTH_IN / 2),
        inch_to_px(NODE_CENTER_Y_IN - NODE_CENTER_HEIGHT_IN / 2),
        inch_to_px(NODE_CENTER_X_IN + NODE_CENTER_WIDTH_IN / 2),
        inch_to_px(NODE_CENTER_Y_IN + NODE_CENTER_HEIGHT_IN / 2),
    )
    draw.ellipse(center_box, fill=ACCENT_RGB)
    _draw_wrapped_text(draw, slide.visual.title or slide.title, (center_x - 65, center_y - 14), 130, fonts["caption_bold"], WHITE_RGB, 1)
    for item, (x_in, y_in) in zip(items, positions):
        x = inch_to_px(x_in)
        y = inch_to_px(y_in)
        draw.rounded_rectangle((x, y, x + node_w, y + node_h), radius=8, fill=PANEL_RGB, outline=(204, 217, 214))
        _draw_wrapped_text(draw, item, (x + 12, y + 20), node_w - 24, fonts["caption_bold"], INK_RGB, 1)


def _draw_side_notes(draw: ImageDraw.ImageDraw, slide: Slide, fonts: dict[str, ImageFont.FreeTypeFont]) -> None:
    x, y = 970, 190
    draw.rounded_rectangle((x, y, x + 235, y + 360), radius=8, fill=(255, 255, 255), outline=(218, 226, 224))
    draw.text((x + 18, y + 18), "NOTES", fill=ACCENT_RGB, font=fonts["small_bold"])
    note_y = y + 54
    for index, bullet in enumerate(slide.bullet_points[:3], start=1):
        detail = slide.detail_points[index - 1] if index - 1 < len(slide.detail_points) else ""
        note = f"{bullet}: {detail}" if detail else bullet
        _draw_wrapped_text(draw, note, (x + 18, note_y), 195, fonts["caption"], INK_RGB, 3)
        note_y += 92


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
    chars = list(text)
    lines: list[str] = []
    current = ""
    for char in chars:
        candidate = current + char
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = char
            if len(lines) >= max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    return lines[:max_lines]


def _load_fonts() -> dict[str, ImageFont.FreeTypeFont]:
    font_path = _font_path()
    return {
        "title": ImageFont.truetype(font_path, 35),
        "body": ImageFont.truetype(font_path, 24),
        "body_bold": ImageFont.truetype(font_path, 25),
        "caption": ImageFont.truetype(font_path, 17),
        "caption_bold": ImageFont.truetype(font_path, 18),
        "small": ImageFont.truetype(font_path, 15),
        "small_bold": ImageFont.truetype(font_path, 15),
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
