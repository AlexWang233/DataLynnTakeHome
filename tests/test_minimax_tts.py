from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from course_video_generator.models import Slide
from course_video_generator.tts.minimax import MiniMaxTtsProvider


class MiniMaxTtsTests(unittest.TestCase):
    def test_rejects_overlong_single_slide_text_before_api_call(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            provider = MiniMaxTtsProvider(
                output_dir=Path(temp_dir),
                api_key="key",
                voice="voice",
                model="speech-2.8-hd",
                api_base="https://api.minimax.io",
                max_text_chars=10,
            )
            slide = Slide(
                slide_number=3,
                title="Long",
                layout="title_and_bullets",
                bullet_points=["Point"],
                speaker_script="This text is longer than ten characters.",
            )

            with self.assertRaisesRegex(ValueError, "Slide 3 speaker_script"):
                provider.generate(slide)

    def test_posts_to_current_t2a_endpoint_without_group_id(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            provider = MiniMaxTtsProvider(
                output_dir=Path(temp_dir),
                api_key="key",
                voice="voice",
                model="speech-2.8-hd",
                api_base="https://api.minimax.io",
                uid="uid-123",
                group_id="legacy-group",
            )
            slide = Slide(
                slide_number=1,
                title="Demo",
                layout="title_and_bullets",
                bullet_points=["Point"],
                speaker_script="This speaker script has enough detail for narration.",
            )

            with patch(
                "course_video_generator.tts.minimax.post_json",
                return_value={"data": {"audio": "00ff"}, "trace_id": "trace", "base_resp": {"status_code": 0}},
            ) as post:
                asset = provider.generate(slide)

        self.assertEqual(asset.path.name, "slide-001.mp3")
        post.assert_called_once()
        self.assertEqual(post.call_args.args[0], "https://api.minimax.io/v1/t2a_v2")
        self.assertNotIn("GroupId", post.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
