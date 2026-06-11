from pathlib import Path
import tempfile
import unittest

from course_video_generator.pipeline import GenerateOptions, generate_course_video_assets


class PipelineTests(unittest.TestCase):
    def test_generate_course_video_assets_creates_core_artifacts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            input_path = tmp_path / "script.md"
            input_path.write_text("# Demo\n\nThis is a sample teaching script.", encoding="utf-8")

            report = generate_course_video_assets(
                GenerateOptions(input_path=input_path, output_dir=tmp_path / "out", provider="mock")
            )

            self.assertTrue(report.course_plan_path.exists())
            self.assertTrue(report.subtitle_path.exists())
            self.assertTrue((tmp_path / "out" / "run_report.json").exists())
            self.assertTrue(any(path.suffix == ".html" for path in report.slide_paths))
            self.assertTrue(any(path.suffix == ".svg" for path in report.slide_paths))
            self.assertTrue(report.audio_paths[0].exists())


if __name__ == "__main__":
    unittest.main()
