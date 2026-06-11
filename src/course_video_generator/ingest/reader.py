from __future__ import annotations

import re
from pathlib import Path
from typing import Any


SUPPORTED_SUFFIXES = {".md", ".txt", ".pdf"}


def read_course_script(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Input script does not exist: {path}")
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError(f"Unsupported script type {path.suffix!r}. Use .md, .txt, or .pdf.")

    if path.suffix.lower() == ".pdf":
        text = _read_pdf_text(path)
    else:
        text = path.read_text(encoding="utf-8-sig").strip()

    if not text:
        raise ValueError(f"Input script is empty: {path}")
    return text


def _read_pdf_text(path: Path) -> str:
    try:
        text = _read_pdf_with_pdfplumber(path)
    except ImportError:
        text = _read_pdf_with_pypdf(path)

    cleaned = _normalize_extracted_text(text)
    if not cleaned:
        raise ValueError(
            f"No extractable text found in PDF: {path}. If this is a scanned PDF, OCR support is needed."
        )
    return cleaned


def _read_pdf_with_pdfplumber(path: Path) -> str:
    try:
        import pdfplumber
    except ImportError as error:
        raise error

    page_sections = []
    with pdfplumber.open(str(path)) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            section_parts = [f"## Page {page_number}"]

            tables = page.extract_tables() or []
            table_bboxes = _table_bboxes(page)
            text = page.extract_text(
                x_tolerance=1.5,
                y_tolerance=4,
                layout=False,
            ) or ""
            text = _remove_table_text_from_page_text(text, tables)
            text = _normalize_lines(text)
            if text:
                section_parts.append(text)

            for table_index, table in enumerate(tables, start=1):
                markdown_table = _table_to_markdown(table)
                if markdown_table:
                    section_parts.append(f"### Table {page_number}.{table_index}\n{markdown_table}")

            # Coordinates are not emitted yet, but detecting them keeps the extraction path
            # ready for future layout-aware highlight metadata.
            _ = table_bboxes
            page_text = "\n\n".join(part for part in section_parts if part.strip()).strip()
            if page_text != f"## Page {page_number}":
                page_sections.append(page_text)

    return "\n\n".join(page_sections)


def _read_pdf_with_pypdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as error:
        raise RuntimeError(
            "PDF input requires `pdfplumber` or `pypdf`. Install project dependencies with "
            "`python -m pip install -e .` and try again."
        ) from error

    reader = PdfReader(str(path))
    page_text = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            page_text.append(f"## Page {page_number}\n{text}")

    return "\n\n".join(page_text).strip()


def _table_bboxes(page: Any) -> list[tuple[float, float, float, float]]:
    try:
        return [table.bbox for table in page.find_tables()]
    except Exception:
        return []


def _remove_table_text_from_page_text(text: str, tables: list[list[list[Any]]]) -> str:
    if not text or not tables:
        return text

    lines = text.splitlines()
    table_values = {
        _clean_cell(cell)
        for table in tables
        for row in table
        for cell in row
        if _clean_cell(cell)
    }
    kept_lines = []
    for line in lines:
        normalized = _clean_cell(line)
        if normalized and normalized in table_values:
            continue
        kept_lines.append(line)
    return "\n".join(kept_lines)


def _table_to_markdown(table: list[list[Any]]) -> str:
    rows = [
        [_clean_cell(cell) for cell in row]
        for row in table
        if any(_clean_cell(cell) for cell in row)
    ]
    if not rows:
        return ""

    width = max(len(row) for row in rows)
    padded_rows = [row + [""] * (width - len(row)) for row in rows]
    header = padded_rows[0]
    body = padded_rows[1:]
    if not any(header):
        header = [f"Column {index}" for index in range(1, width + 1)]

    lines = [
        "| " + " | ".join(_escape_markdown_table_cell(cell) for cell in header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in body:
        lines.append("| " + " | ".join(_escape_markdown_table_cell(cell) for cell in row) + " |")
    return "\n".join(lines)


def _clean_cell(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def _escape_markdown_table_cell(value: str) -> str:
    return value.replace("|", "\\|")


def _normalize_extracted_text(text: str) -> str:
    text = _repair_common_mojibake(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _normalize_lines(text: str) -> str:
    lines = [line.strip() for line in text.splitlines()]
    blocks: list[str] = []
    paragraph: list[str] = []

    for line in lines:
        if not line:
            _flush_paragraph(paragraph, blocks)
            continue
        if _looks_like_list_item(line) or _looks_like_heading(line):
            _flush_paragraph(paragraph, blocks)
            blocks.append(_normalize_list_marker(line))
            continue
        if paragraph and _should_merge_with_previous(paragraph[-1], line):
            paragraph.append(line)
        else:
            _flush_paragraph(paragraph, blocks)
            paragraph.append(line)

    _flush_paragraph(paragraph, blocks)
    return "\n\n".join(blocks).strip()


def _flush_paragraph(paragraph: list[str], blocks: list[str]) -> None:
    if paragraph:
        blocks.append(" ".join(paragraph))
        paragraph.clear()


def _looks_like_list_item(line: str) -> bool:
    return bool(re.match(r"^(\d+[.)]|[A-Za-z][.)]|[-*•])\s+", line))


def _looks_like_heading(line: str) -> bool:
    if len(line) > 90:
        return False
    if re.match(r"^\d+(\.\d+)*\s+\S+", line):
        return True
    words = re.findall(r"[A-Za-z]+", line)
    return bool(words) and len(words) <= 12 and sum(word[:1].isupper() for word in words) >= max(2, len(words) // 2)


def _normalize_list_marker(line: str) -> str:
    return re.sub(r"^[-*•]\s+", "- ", line)


def _should_merge_with_previous(previous: str, current: str) -> bool:
    if _looks_like_list_item(current) or _looks_like_heading(current):
        return False
    if previous.endswith((".", "?", "!", "。", "？", "！", ":")):
        return False
    return True


def _repair_common_mojibake(text: str) -> str:
    replacements = {
        "鈥檚": "'s",
        "鈥渟": '"s',
        "鈥?": '"',
        "鈥淐": '"C',
        "鈥淧": '"P',
        "鈥淩": '"R',
        "鈥淢": '"M',
        "鈥渄": '"d',
        "鈥渕": '"m',
        "鈥渞": '"r',
        "鈥済": '"g',
        "鈥": '"',
        "檚": "'s",
        "漒n": "\n",
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return text
