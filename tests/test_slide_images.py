from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from course_video_generator.models import CoursePlan, Slide
from course_video_generator.video.slide_images import export_slide_images


class SlideImageExportTests(unittest.TestCase):
    def test_fallback_export_includes_title_slide(self):
        plan = CoursePlan(
            course_title="Demo Course",
            audience="Demo learners",
            learning_objectives=["Learn one thing"],
            slides=[
                Slide(
                    slide_number=1,
                    title="First lesson",
                    layout="title_and_bullets",
                    bullet_points=["Point one", "Point two"],
                    speaker_script="This speaker script has enough detail for narration.",
                )
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / "images"
            with patch("course_video_generator.video.slide_images._export_with_powerpoint", return_value=[]):
                paths = export_slide_images(Path(temp_dir) / "deck.pptx", plan, output_dir)

            self.assertEqual([path.name for path in paths], ["title-slide.png", "slide-001.png"])
            self.assertTrue(paths[0].exists())
            self.assertTrue(paths[1].exists())

    def test_powerpoint_export_copies_title_and_content_images(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            exported = []
            for index in range(2):
                image_path = tmp_path / f"Slide{index + 1}.PNG"
                Image.new("RGB", (32, 18), (index * 30, 0, 0)).save(image_path)
                exported.append(image_path)

            plan = CoursePlan(
                course_title="Demo Course",
                audience="Demo learners",
                learning_objectives=["Learn one thing"],
                slides=[
                    Slide(
                        slide_number=1,
                        title="First lesson",
                        layout="title_and_bullets",
                        bullet_points=["Point one", "Point two"],
                        speaker_script="This speaker script has enough detail for narration.",
                    )
                ],
            )

            with patch("course_video_generator.video.slide_images._export_with_powerpoint", return_value=exported):
                paths = export_slide_images(tmp_path / "deck.pptx", plan, tmp_path / "images")

            self.assertEqual([path.name for path in paths], ["title-slide.png", "slide-001.png"])


if __name__ == "__main__":
    unittest.main()
