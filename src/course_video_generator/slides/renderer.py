from __future__ import annotations

from html import escape
from pathlib import Path

from ..models import CoursePlan, Slide


class HtmlSvgSlideRenderer:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir

    def render(self, course_plan: CoursePlan) -> list[Path]:
        paths: list[Path] = []
        for slide in course_plan.slides:
            html_path = self.output_dir / f"slide-{slide.slide_number:03d}.html"
            svg_path = self.output_dir / f"slide-{slide.slide_number:03d}.svg"
            html_path.write_text(_render_html(course_plan.course_title, slide), encoding="utf-8")
            svg_path.write_text(_render_svg(course_plan.course_title, slide), encoding="utf-8")
            paths.extend([html_path, svg_path])
        return paths


def _render_html(course_title: str, slide: Slide) -> str:
    bullets = "\n".join(
        f'<li id="bullet_{index}">{escape(point)}</li>'
        for index, point in enumerate(slide.bullet_points, start=1)
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(slide.title)}</title>
  <style>
    body {{
      margin: 0;
      background: #f4f1ec;
      color: #1f2933;
      font-family: "Microsoft YaHei", "Noto Sans CJK SC", Arial, sans-serif;
    }}
    .slide {{
      box-sizing: border-box;
      width: 1280px;
      height: 720px;
      padding: 54px 72px;
      background: #fbfaf7;
      border-left: 18px solid #1f7a68;
    }}
    .course {{
      color: #5c6670;
      font-size: 24px;
      margin-bottom: 30px;
    }}
    h1 {{
      font-size: 56px;
      line-height: 1.16;
      margin: 0 0 38px;
    }}
    ul {{
      display: grid;
      gap: 22px;
      margin: 0;
      padding-left: 34px;
      font-size: 32px;
      line-height: 1.36;
    }}
    li::marker {{
      color: #f97316;
    }}
    .note {{
      position: absolute;
      left: 72px;
      bottom: 42px;
      color: #64748b;
      font-size: 20px;
    }}
  </style>
</head>
<body>
  <main class="slide">
    <div class="course">{escape(course_title)}</div>
    <h1>{escape(slide.title)}</h1>
    <ul>
      {bullets}
    </ul>
    <div class="note">{escape(slide.visual_notes)}</div>
  </main>
</body>
</html>
"""


def _render_svg(course_title: str, slide: Slide) -> str:
    bullet_lines = []
    y = 280
    for index, point in enumerate(slide.bullet_points, start=1):
        bullet_lines.append(f'<circle cx="104" cy="{y - 10}" r="7" fill="#f97316" />')
        bullet_lines.append(
            f'<text id="bullet_{index}" x="126" y="{y}" font-size="34" fill="#1f2933">{escape(point)}</text>'
        )
        y += 62

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <rect width="1280" height="720" fill="#fbfaf7"/>
  <rect width="18" height="720" fill="#1f7a68"/>
  <text x="72" y="90" font-family="Microsoft YaHei, Arial, sans-serif" font-size="24" fill="#5c6670">{escape(course_title)}</text>
  <text x="72" y="178" font-family="Microsoft YaHei, Arial, sans-serif" font-size="56" font-weight="700" fill="#1f2933">{escape(slide.title)}</text>
  {"".join(bullet_lines)}
  <rect x="70" y="626" width="920" height="42" rx="6" fill="none" stroke="#f97316" stroke-width="4" opacity="0.75"/>
  <text x="72" y="660" font-family="Microsoft YaHei, Arial, sans-serif" font-size="20" fill="#64748b">{escape(slide.visual_notes)}</text>
</svg>
"""
