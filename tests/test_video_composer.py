from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from course_video_generator.models import AudioAsset, CompositionSpec, Slide, VisualSpec
from course_video_generator.layout import (
    BULLET_HIGHLIGHT_FIRST_CENTER_IN,
    BULLET_HIGHLIGHT_ROW_STEP_IN,
    CONTENT_LEFT_IN,
    NOTES_LEFT_IN,
    PX_PER_INCH,
    RANKING_HIGHLIGHT_TOP_OFFSET_PX,
    RANKING_ROW_STEP_IN,
    RANKING_TOP_IN,
    TABLE_HIGHLIGHT_BOTTOM_PAD_PX,
    TABLE_HIGHLIGHT_INSET_PX,
    TABLE_HIGHLIGHT_TOP_PAD_PX,
    TABLE_TOP_IN,
    TITLE_SLIDE_SECONDS,
    content_width_in,
    effective_highlight_cues,
    highlight_box_for_slide,
    inch_to_px,
)
from course_video_generator.video.composer import (
    _ass_text,
    _build_title_clip,
    _highlight_draw_filters,
    _highlight_clip,
    _ordered_slide_images,
    _read_srt_entries,
    _segment_command,
    _subtitle_font_path,
    _subtitle_clip,
    _subtitle_overlaps,
    _validate_slide_image,
    refresh_audio_durations,
)


class VideoComposerTests(unittest.TestCase):
    def test_highlight_box_uses_process_geometry(self):
        slide = Slide(
            slide_number=1,
            title="Process",
            layout="process_steps",
            bullet_points=["One", "Two", "Three", "Four"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="process_flow", items=["One", "Two", "Three", "Four"]),
        )

        x, y, width, height = highlight_box_for_slide(slide, 2)

        self.assertGreater(x, 250)
        self.assertGreater(y, 220)
        self.assertGreater(width, 200)
        self.assertLess(height, 90)
        self.assertGreaterEqual(height, 75)

    def test_process_highlight_respects_side_notes_content_lane(self):
        slide = Slide(
            slide_number=1,
            title="Process",
            layout="process_steps",
            bullet_points=["One", "Two", "Three", "Four"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="process_flow", items=["One", "Two", "Three", "Four"]),
            composition=CompositionSpec(supporting_text_role="side_notes"),
        )

        x, _y, width, _height = highlight_box_for_slide(slide, 3)

        content_right = inch_to_px(CONTENT_LEFT_IN + content_width_in(slide))
        step_left = inch_to_px(CONTENT_LEFT_IN + (content_width_in(slide) / 4) * 2)
        self.assertLess(x, step_left)
        self.assertLessEqual(x + width, content_right)
        self.assertLess(x + width, inch_to_px(NOTES_LEFT_IN))
        self.assertLess(_height, 92)

    def test_metric_card_highlight_respects_side_notes_content_lane(self):
        slide = Slide(
            slide_number=1,
            title="Metrics",
            layout="metric_cards",
            bullet_points=["One", "Two"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="metric_cards",
                metrics=[
                    {"value": "01", "label": "One", "context": "First card"},
                    {"value": "02", "label": "Two", "context": "Second card"},
                ],
            ),
            composition=CompositionSpec(supporting_text_role="side_notes"),
        )

        x, _y, width, _height = highlight_box_for_slide(slide, 2)

        self.assertLess(x + width, inch_to_px(NOTES_LEFT_IN))

    def test_legacy_table_mismatch_does_not_create_phantom_highlight(self):
        slide = Slide(
            slide_number=1,
            title="Table",
            layout="comparison",
            bullet_points=["One", "Two", "Three", "Four"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="comparison_table",
                columns=["Name", "Value"],
                rows=[["A", "One"], ["B", "Two"], ["C", "Three"]],
            ),
        )

        cues = effective_highlight_cues(slide)

        self.assertEqual([cue[0] for cue in cues], [1, 2, 3])

    def test_legacy_metric_mismatch_does_not_create_phantom_highlight(self):
        slide = Slide(
            slide_number=1,
            title="Metrics",
            layout="metric_cards",
            bullet_points=["One", "Two", "Three", "Four"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="metric_cards",
                metrics=[
                    {"value": "1", "label": "One", "context": "First"},
                    {"value": "2", "label": "Two", "context": "Second"},
                    {"value": "3", "label": "Three", "context": "Third"},
                ],
            ),
        )

        cues = effective_highlight_cues(slide)

        self.assertEqual([cue[0] for cue in cues], [1, 2, 3])

    def test_funnel_slide_does_not_draw_highlight_filters(self):
        slide = Slide(
            slide_number=1,
            title="Funnel",
            layout="funnel",
            bullet_points=["One", "Two"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="funnel", items=["One", "Two"]),
        )

        self.assertEqual(_highlight_draw_filters(slide, 5.0), [])

    def test_bullet_highlight_rows_stay_centered_for_later_bullets(self):
        slide = Slide(
            slide_number=1,
            title="Bullets",
            layout="title_and_bullets",
            bullet_points=["One", "Two", "Three"],
            speaker_script="This speaker script has enough detail for narration.",
        )

        _x, y, _width, height = highlight_box_for_slide(slide, 3)

        center_y = y + height / 2
        expected_center = (BULLET_HIGHLIGHT_FIRST_CENTER_IN + BULLET_HIGHLIGHT_ROW_STEP_IN * 2) * PX_PER_INCH
        self.assertAlmostEqual(center_y, expected_center, delta=1)

    def test_table_highlight_respects_side_notes_width(self):
        slide = Slide(
            slide_number=1,
            title="Table",
            layout="comparison",
            bullet_points=["One", "Two", "Three"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="comparison_table",
                columns=["Company", "Revenue", "Function"],
                rows=[["A", "Ads", "Targeting"], ["B", "Ads", "Search"]],
            ),
            composition=CompositionSpec(supporting_text_role="side_notes"),
        )

        x, _y, width, _height = highlight_box_for_slide(slide, 1)

        self.assertLess(x, inch_to_px(CONTENT_LEFT_IN))
        self.assertLess(x + width, 920)

    def test_table_highlight_sits_outside_wrapped_row_text(self):
        slide = Slide(
            slide_number=1,
            title="Table",
            layout="comparison",
            bullet_points=["One", "Two", "Three"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="comparison_table",
                columns=["Company", "Revenue", "Function"],
                rows=[["A", "Ads", "Targeting"], ["B", "Ads", "Search"], ["C", "Cloud", "Infra"]],
            ),
            composition=CompositionSpec(supporting_text_role="side_notes"),
        )

        x, y, _width, height = highlight_box_for_slide(slide, 1)
        row_height = height - TABLE_HIGHLIGHT_TOP_PAD_PX - TABLE_HIGHLIGHT_BOTTOM_PAD_PX

        self.assertEqual(x, inch_to_px(CONTENT_LEFT_IN) - TABLE_HIGHLIGHT_INSET_PX)
        self.assertEqual(y, inch_to_px(TABLE_TOP_IN) + row_height - TABLE_HIGHLIGHT_TOP_PAD_PX)
        self.assertGreater(height, row_height)

    def test_node_map_highlight_uses_center_when_items_do_not_match_bullets(self):
        slide = Slide(
            slide_number=1,
            title="Ecosystem",
            layout="summary",
            bullet_points=["Overview", "Revenue", "Infrastructure"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="ecosystem",
                title="Center",
                items=["A", "B", "C", "D", "E", "F"],
            ),
        )

        x, y, width, height = highlight_box_for_slide(slide, 1)

        self.assertLess(x, 600)
        self.assertGreater(x + width, 670)
        self.assertLess(y, 330)
        self.assertGreater(y + height, 400)

    def test_node_map_side_notes_highlight_stays_left_of_notes_rail(self):
        slide = Slide(
            slide_number=1,
            title="Ecosystem",
            layout="summary",
            bullet_points=["Overview", "Revenue", "Infrastructure"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(
                type="ecosystem",
                title="Center",
                items=["A", "B", "C", "D", "E"],
            ),
            composition=CompositionSpec(supporting_text_role="side_notes"),
        )

        x, _y, width, _height = highlight_box_for_slide(slide, 2)

        self.assertLess(x + width, 940)

    def test_ranking_highlight_tracks_ranking_rows(self):
        slide = Slide(
            slide_number=1,
            title="Ranking",
            layout="ranking",
            bullet_points=["One", "Two", "Three"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="ranking", items=["One", "Two", "Three"]),
        )

        _x, y, _width, _height = highlight_box_for_slide(slide, 3)

        expected_y = (RANKING_TOP_IN + RANKING_ROW_STEP_IN * 2) * PX_PER_INCH + RANKING_HIGHLIGHT_TOP_OFFSET_PX
        self.assertAlmostEqual(y, expected_y, delta=1)

    def test_ranking_highlight_respects_side_notes_width(self):
        slide = Slide(
            slide_number=1,
            title="Ranking",
            layout="ranking",
            bullet_points=["One", "Two", "Three", "Four"],
            speaker_script="This speaker script has enough detail for narration.",
            visual=VisualSpec(type="ranking", items=["One", "Two", "Three", "Four"]),
            composition=CompositionSpec(supporting_text_role="side_notes"),
        )

        x, _y, width, _height = highlight_box_for_slide(slide, 2)

        self.assertGreater(x + width, inch_to_px(NOTES_LEFT_IN) - 130)
        self.assertLess(x + width, inch_to_px(NOTES_LEFT_IN))

    def test_highlight_clip_uses_expected_timing(self):
        clip = _highlight_clip((10, 20, 120, 60), 1.5, 3.0)

        self.assertEqual(clip.start, 1.5)
        self.assertEqual(clip.duration, 1.5)
        self.assertEqual(clip.pos(0), (10, 20))

    def test_segment_command_forces_stereo_audio_for_concat_compatibility(self):
        asset = AudioAsset(
            slide_number=1,
            path=Path("slide-001.mp3"),
            duration_seconds=4.0,
            provider="minimax",
            voice="voice",
        )

        command = _segment_command(
            ffmpeg="ffmpeg",
            image_path=Path("slide-001.png"),
            output_path=Path("segment-001.mp4"),
            duration=4.0,
            audio_asset=asset,
            draw_filters=[],
        )

        self.assertIn("-ac", command)
        self.assertEqual(command[command.index("-ac") + 1], "2")

    def test_ordered_slide_images_places_title_before_content_slides(self):
        slides = [
            Slide(
                slide_number=1,
                title="One",
                layout="title_and_bullets",
                bullet_points=["Point"],
                speaker_script="This speaker script has enough detail for narration.",
            ),
            Slide(
                slide_number=2,
                title="Two",
                layout="title_and_bullets",
                bullet_points=["Point"],
                speaker_script="This speaker script has enough detail for narration.",
            ),
        ]
        course_plan = type("CoursePlanStub", (), {"slides": slides})()
        paths = [Path("slide-001.png"), Path("slide-002.png"), Path("title-slide.png")]

        ordered = _ordered_slide_images(course_plan, sorted(paths))

        self.assertEqual(ordered, [Path("title-slide.png"), Path("slide-001.png"), Path("slide-002.png")])

    def test_title_clip_uses_fixed_silent_intro_duration(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            image_path = Path(temp_dir) / "title.png"
            from PIL import Image

            Image.new("RGB", (32, 18), (255, 255, 255)).save(image_path)

            clip = _build_title_clip(image_path, fallback_text="Demo Course")

        self.assertEqual(clip.duration, TITLE_SLIDE_SECONDS)
        self.assertIsNotNone(clip.audio)

    def test_subtitle_font_path_resolves_to_string(self):
        self.assertIsInstance(_subtitle_font_path(), str)
        self.assertTrue(_subtitle_font_path())

    def test_subtitle_clip_start_is_not_double_applied_to_children(self):
        clip = _subtitle_clip("大家好", 2.0, 4.0)

        self.assertEqual(clip.start, 2.0)
        self.assertEqual(clip.duration, 2.0)
        self.assertTrue(all(child.start == 0 for child in clip.clips))

    def test_read_srt_entries_and_slide_overlaps(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            subtitle_path = Path(temp_dir) / "final.srt"
            subtitle_path.write_text(
                "1\n00:00:00,000 --> 00:00:02,500\n当前短语\n下一短语\n\n"
                "2\n00:00:02,500 --> 00:00:06,000\n后续短语\n结尾短语\n",
                encoding="utf-8",
            )

            entries = _read_srt_entries(subtitle_path)
            overlaps = _subtitle_overlaps(entries, slide_offset=2.0, slide_duration=3.0)

        self.assertEqual(entries[0], (0.0, 2.5, "当前短语\n下一短语"))
        self.assertEqual(overlaps, [(0.0, 0.5, "当前短语\n下一短语"), (0.5, 3.0, "后续短语\n结尾短语")])

    def test_ass_text_preserves_subtitle_line_breaks(self):
        self.assertEqual(_ass_text("当前短语\n下一短语"), r"当前短语\N下一短语")

    def test_validate_slide_image_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            image_path = Path(temp_dir) / "slide.png"
            image_path.write_bytes(b"")

            with self.assertRaisesRegex(RuntimeError, "empty"):
                _validate_slide_image(image_path)

    def test_refresh_audio_durations_writes_probe_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path = Path(temp_dir) / "slide-001.mp3"
            audio_path.write_bytes(b"not empty")
            asset = AudioAsset(
                slide_number=1,
                path=audio_path,
                duration_seconds=4.0,
                provider="minimax",
                voice="voice",
            )

            with patch("course_video_generator.video.composer.probe_media_duration", return_value=6.5):
                refreshed = refresh_audio_durations([asset])

            self.assertEqual(refreshed[0].duration_seconds, 6.5)
            metadata = json.loads((Path(str(audio_path) + ".duration.json")).read_text(encoding="utf-8"))
            self.assertEqual(metadata["estimated_duration_seconds"], 4.0)
            self.assertEqual(metadata["probed_duration_seconds"], 6.5)
            self.assertEqual(metadata["final_duration_seconds"], 6.5)


if __name__ == "__main__":
    unittest.main()
