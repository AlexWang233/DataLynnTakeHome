from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from course_video_generator.ingest.reader import SUPPORTED_SUFFIXES, read_course_script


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


def _import_without_pypdf(name, *args, **kwargs):
    if name == "pypdf":
        raise ImportError("No module named pypdf")
    return __import__(name, *args, **kwargs)


if __name__ == "__main__":
    unittest.main()
