from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from course_video_generator.models import CoursePlan, HighlightCue, Slide
from course_video_generator.video.slide_images import (
    _compact_side_note,
    _combined_bullets,
    _exported_slide_sort_key,
    _side_note_labels,
    export_slide_images,
)


class SlideImageExportTests(unittest.TestCase):
    def test_compact_side_note_uses_two_short_lines(self):
        note = _compact_side_note(
            "Google侧重搜索、广告和AI",
            "Google核心是搜索和广告，AI为战略重点",
        )

        lines = note.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertLessEqual(len(lines[0]), 13)
        self.assertLessEqual(len(lines[1]), 18)

    def test_side_note_labels_prefer_highlight_cues(self):
        slide = Slide(
            slide_number=1,
            title="Notes",
            layout="comparison",
            bullet_points=["Google和Meta广告收入主导", "亚马逊广告与AWS双轮驱动"],
            speaker_script="This speaker script has enough detail for narration.",
            highlight_cues=[
                HighlightCue(0.0, 0.5, "bullet_1", "Google广告"),
                HighlightCue(0.5, 1.0, "bullet_2", "亚马逊双轮"),
            ],
        )

        self.assertEqual(_side_note_labels(slide), ["Google广告", "亚马逊双轮"])

    def test_side_note_labels_do_not_show_ellipsis(self):
        slide = Slide(
            slide_number=1,
            title="Notes",
            layout="comparison",
            bullet_points=["Google和Meta广告收入主导", "亚马逊广告与AWS双轮驱动"],
            speaker_script="This speaker script has enough detail for narration.",
            highlight_cues=[
                HighlightCue(0.0, 0.5, "bullet_1", "Google和Meta广告收入主导"),
                HighlightCue(0.5, 1.0, "bullet_2", "亚马逊广告与AWS双轮驱动"),
            ],
        )

        labels = _side_note_labels(slide)

        self.assertTrue(all("..." not in label and "…" not in label for label in labels))
        self.assertTrue(all(len(label) <= 13 for label in labels))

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

    def test_powerpoint_export_slide_sort_uses_numeric_order(self):
        paths = [Path("Slide1.PNG"), Path("Slide10.PNG"), Path("Slide11.PNG"), Path("Slide2.PNG")]

        ordered = sorted(paths, key=_exported_slide_sort_key)

        self.assertEqual([path.name for path in ordered], ["Slide1.PNG", "Slide2.PNG", "Slide10.PNG", "Slide11.PNG"])

    def test_combined_bullets_preserves_detail_points_for_visual_fallbacks(self):
        slide = Slide(
            slide_number=1,
            title="Ranking",
            layout="ranking",
            bullet_points=["Tier one", "Tier two"],
            detail_points=["Revenue drivers", "Business support"],
            speaker_script="This speaker script has enough detail for narration.",
        )

        self.assertEqual(_combined_bullets(slide), ["Tier one: Revenue drivers", "Tier two: Business support"])


if __name__ == "__main__":
    unittest.main()
