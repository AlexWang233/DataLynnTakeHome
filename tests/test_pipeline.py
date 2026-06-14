from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from course_video_generator.config import Settings
from course_video_generator.pipeline import GenerateOptions, _build_planner, _build_tts_provider, generate_course_video_assets
from course_video_generator.planning.mock import MockCoursePlanner
from course_video_generator.tts.mock import MockTtsProvider


class PipelineTests(unittest.TestCase):
    def test_generate_course_video_assets_creates_core_artifacts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            input_path = tmp_path / "script.md"
            input_path.write_text("# Demo\n\nThis is a sample teaching script.", encoding="utf-8")

            slide_image = tmp_path / "out" / "slide_images" / "slide-001.png"
            video_path = tmp_path / "out" / "video" / "final.mp4"
            with (
                patch("course_video_generator.pipeline.ensure_ffmpeg_available"),
                patch("course_video_generator.pipeline.export_slide_images", return_value=[slide_image]),
                patch("course_video_generator.pipeline.compose_final_video", return_value=video_path) as compose,
            ):
                report = generate_course_video_assets(
                    GenerateOptions(input_path=input_path, output_dir=tmp_path / "out", provider="mock", max_slides=1)
                )

            self.assertTrue(report.course_plan_path.exists())
            self.assertTrue((tmp_path / "out" / "planning" / "final_course_plan.json").exists())
            self.assertTrue((tmp_path / "out" / "planning" / "plan_quality_report.json").exists())
            self.assertIsNotNone(report.presentation_path)
            self.assertTrue(report.presentation_path.exists())
            self.assertEqual(report.presentation_path.suffix, ".pptx")
            self.assertTrue(report.subtitle_path.exists())
            self.assertTrue((tmp_path / "out" / "run_report.json").exists())
            self.assertTrue(report.audio_paths[0].exists())
            self.assertEqual(report.slide_image_paths, [slide_image])
            self.assertEqual(report.video_path, video_path)
            self.assertEqual(compose.call_args.kwargs["subtitle_path"], report.subtitle_path)

    def test_generate_course_video_assets_can_skip_tts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            input_path = tmp_path / "script.md"
            input_path.write_text("# Demo\n\nThis is a sample teaching script.", encoding="utf-8")

            report = generate_course_video_assets(
                GenerateOptions(
                    input_path=input_path,
                    output_dir=tmp_path / "out",
                    provider="mock",
                    skip_tts=True,
                )
            )

            self.assertTrue(report.course_plan_path.exists())
            self.assertIsNotNone(report.presentation_path)
            self.assertTrue(report.presentation_path.exists())
            self.assertEqual(report.audio_paths, [])
            self.assertIsNone(report.subtitle_path)
            self.assertIsNone(report.video_path)

    def test_generate_course_video_assets_can_stop_after_plan(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            input_path = tmp_path / "script.md"
            input_path.write_text("# Demo\n\nThis is a sample teaching script.", encoding="utf-8")

            report = generate_course_video_assets(
                GenerateOptions(
                    input_path=input_path,
                    output_dir=tmp_path / "out",
                    provider="mock",
                    stage="plan",
                )
            )

            self.assertTrue(report.course_plan_path.exists())
            self.assertTrue((tmp_path / "out" / "planning" / "final_course_plan.json").exists())
            self.assertTrue((tmp_path / "out" / "planning" / "plan_quality_report.json").exists())
            self.assertIsNone(report.presentation_path)
            self.assertEqual(report.audio_paths, [])
            self.assertIsNone(report.subtitle_path)
            self.assertIsNone(report.video_path)

    def test_provider_builders_keep_mock_path_available(self):
        settings = Settings()

        planner = _build_planner("mock", settings, max_slides=3)
        self.assertIsInstance(planner, MockCoursePlanner)
        self.assertEqual(planner.output_language, "zh-CN")
        with tempfile.TemporaryDirectory() as temp_dir:
            self.assertIsInstance(_build_tts_provider("mock", settings, Path(temp_dir)), MockTtsProvider)

    def test_openai_provider_requires_api_key(self):
        with self.assertRaisesRegex(ValueError, "OPENAI_API_KEY"):
            _build_planner("openai", Settings(llm_provider="openai"), max_slides=3)

    def test_settings_reads_plan_revision_toggle(self):
        settings = Settings(enable_plan_revision=False)

        self.assertFalse(settings.enable_plan_revision)


if __name__ == "__main__":
    unittest.main()
