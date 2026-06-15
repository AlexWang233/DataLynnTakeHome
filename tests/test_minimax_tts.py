from pathlib import Path
import tempfile
import unittest

from course_video_generator.models import Slide
from course_video_generator.tts.minimax import MiniMaxTtsProvider


class MiniMaxTtsTests(unittest.TestCase):
    def test_rejects_overlong_single_slide_text_before_api_call(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            provider = MiniMaxTtsProvider(
                output_dir=Path(temp_dir),
                api_key="key",
                group_id="group",
                voice="voice",
                model="speech-2.8-hd",
                api_base="https://api.minimax.chat",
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


if __name__ == "__main__":
    unittest.main()
