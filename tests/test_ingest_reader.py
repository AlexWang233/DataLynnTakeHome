from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from course_video_generator.ingest.reader import (
    SUPPORTED_SUFFIXES,
    _normalize_extracted_text,
    _normalize_lines,
    _table_to_markdown,
    read_course_script,
)


ORIGINAL_IMPORT = __import__


class IngestReaderTests(unittest.TestCase):
    def test_supported_suffixes_include_pdf(self):
        self.assertIn(".pdf", SUPPORTED_SUFFIXES)

    def test_read_course_script_rejects_unknown_suffix(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "script.docx"
            path.write_text("content", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, ".md, .txt, or .pdf"):
                read_course_script(path)

    def test_read_pdf_reports_missing_pypdf_dependency(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "script.pdf"
            path.write_bytes(b"%PDF-1.4\n")

            with patch("builtins.__import__", side_effect=_import_without_pypdf):
                with self.assertRaisesRegex(RuntimeError, "pypdf"):
                    read_course_script(path)

    def test_table_to_markdown_preserves_tabular_structure(self):
        table = [
            ["Company Type", "Most Core Departments"],
            ["Google / Meta", "Ads, Ranking, Growth"],
            ["Amazon", "AWS, Marketplace, Logistics"],
        ]

        self.assertEqual(
            _table_to_markdown(table),
            "\n".join(
                [
                    "| Company Type | Most Core Departments |",
                    "| --- | --- |",
                    "| Google / Meta | Ads, Ranking, Growth |",
                    "| Amazon | AWS, Marketplace, Logistics |",
                ]
            ),
        )

    def test_normalize_lines_merges_wrapped_paragraphs_and_keeps_lists(self):
        text = "\n".join(
            [
                "Growth inside major tech companies is not traditional",
                "marketing. It is product and experimentation.",
                "1. User acquisition",
                "2. Retention",
            ]
        )

        self.assertEqual(
            _normalize_lines(text),
            "\n\n".join(
                [
                    "Growth inside major tech companies is not traditional marketing. It is product and experimentation.",
                    "1. User acquisition",
                    "2. Retention",
                ]
            ),
        )

    def test_normalize_extracted_text_repairs_common_mojibake(self):
        self.assertIn("Google's", _normalize_extracted_text("Google鈥檚 core business"))


def _import_without_pypdf(name, *args, **kwargs):
    if name in {"pdfplumber", "pypdf"}:
        raise ImportError("No module named pypdf")
    return ORIGINAL_IMPORT(name, *args, **kwargs)


if __name__ == "__main__":
    unittest.main()
