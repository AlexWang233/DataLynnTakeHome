from pathlib import Path
import tempfile
import unittest

from course_video_generator.models import AudioAsset, HighlightCue, Slide
from course_video_generator.layout import effective_highlight_cues, node_positions_in
from course_video_generator.video.subtitles import SUBTITLE_MAX_CHARS, _split_subtitle_text, _subtitle_windows, write_srt


class SubtitleTests(unittest.TestCase):
    def test_write_srt_applies_start_offset(self):
        slide = Slide(
            slide_number=1,
            title="First lesson",
            layout="title_and_bullets",
            bullet_points=["Point one", "Point two"],
            speaker_script="This speaker script has enough detail for narration.",
        )
        audio = AudioAsset(
            slide_number=1,
            path=Path("slide-001.mp3"),
            duration_seconds=4.2,
            provider="mock",
            voice="voice",
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "final.srt"
            write_srt(
                [slide],
                [audio],
                path,
                start_offset_seconds=3.0,
                intro_text="Demo Course",
                intro_duration_seconds=3.0,
            )
            content = path.read_text(encoding="utf-8")

        self.assertIn("00:00:00,000 --> 00:00:03,000\nDemo Course", content)
        self.assertIn("00:00:03,000 -->", content)
        self.assertIn("--> 00:00:07,200", content)

    def test_split_subtitle_text_keeps_chunks_readable(self):
        chunks = _split_subtitle_text(
            "第一句需要先说明核心观点。第二句继续解释关键步骤，并且需要在合适的位置拆开。", max_chars=18
        )

        self.assertGreaterEqual(len(chunks), 3)
        self.assertTrue(all(len(chunk) <= 18 for chunk in chunks))

    def test_split_subtitle_text_prefers_phrase_sized_cues(self):
        chunks = _split_subtitle_text(
            "今天我们要学习如何把一份完整的课程讲稿，自动转化成可以观看的课程讲解视频。"
        )

        self.assertEqual(chunks[0], "今天我们要学习如何把一份完整的课程讲稿，")
        self.assertTrue(all("\n" not in chunk for chunk in chunks))
        self.assertTrue(all(len(chunk) <= SUBTITLE_MAX_CHARS for chunk in chunks))

    def test_subtitle_windows_follow_highlight_cues(self):
        slide = Slide(
            slide_number=1,
            title="First lesson",
            layout="title_and_bullets",
            bullet_points=["Point one", "Point two"],
            speaker_script="This speaker script has enough detail for narration.",
            highlight_cues=[
                HighlightCue(0.0, 0.4, "bullet_1", "Point one"),
                HighlightCue(0.4, 1.0, "bullet_2", "Point two"),
            ],
        )

        windows = _subtitle_windows(slide, 10.0, ["a", "b", "c", "d"])

        self.assertEqual(windows[0], (0.0, 4.0, ["a", "b"]))
        self.assertEqual(windows[1], (4.0, 10.0, ["c", "d"]))

    def test_effective_highlight_cues_fill_missing_fourth_bullet(self):
        slide = Slide(
            slide_number=1,
            title="First lesson",
            layout="title_and_bullets",
            bullet_points=["One", "Two", "Three", "Four"],
            speaker_script="This speaker script has enough detail for narration.",
            highlight_cues=[
                HighlightCue(0.0, 0.33, "bullet_1", "One"),
                HighlightCue(0.33, 0.66, "bullet_2", "Two"),
                HighlightCue(0.66, 1.0, "bullet_3", "Three"),
            ],
        )

        cues = effective_highlight_cues(slide)

        self.assertEqual([cue[0] for cue in cues], [1, 2, 3, 4])
        self.assertEqual(cues[-1], (4, 0.75, 1.0))

    def test_node_positions_are_generated_for_requested_count(self):
        self.assertEqual(len(node_positions_in(3)), 3)
        self.assertEqual(len(node_positions_in(8)), 8)
        self.assertNotEqual(node_positions_in(3), node_positions_in(4)[:3])


if __name__ == "__main__":
    unittest.main()
