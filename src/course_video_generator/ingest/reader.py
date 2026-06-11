from __future__ import annotations

from pathlib import Path


SUPPORTED_SUFFIXES = {".md", ".txt"}


def read_course_script(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Input script does not exist: {path}")
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError(f"Unsupported script type {path.suffix!r}. Use .md or .txt.")

    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError(f"Input script is empty: {path}")
    return text
