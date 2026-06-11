from __future__ import annotations

from pathlib import Path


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
        from pypdf import PdfReader
    except ImportError as error:
        raise RuntimeError(
            "PDF input requires the `pypdf` package. Install project dependencies with "
            "`python -m pip install -e .` and try again."
        ) from error

    reader = PdfReader(str(path))
    page_text = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            page_text.append(f"[Page {page_number}]\n{text}")

    combined = "\n\n".join(page_text).strip()
    if not combined:
        raise ValueError(
            f"No extractable text found in PDF: {path}. If this is a scanned PDF, OCR support is needed."
        )
    return combined
