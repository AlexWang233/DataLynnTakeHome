from pathlib import Path
import unittest


class EnvExampleTests(unittest.TestCase):
    def test_minimax_example_contains_required_settings(self):
        text = Path(".env.example").read_text(encoding="utf-8")

        for key in [
            "COURSE_VIDEO_DEFAULT_VOICE=Chinese (Mandarin)_Reliable_Executive",
            "MINIMAX_API_KEY=",
            "MINIMAX_UID=",
            "MINIMAX_MODEL=speech-2.8-hd",
            "MINIMAX_API_BASE=https://api.minimax.io",
            "MINIMAX_AUDIO_FORMAT=mp3",
            "MINIMAX_SAMPLE_RATE=32000",
            "MINIMAX_MAX_TEXT_CHARS=5000",
        ]:
            self.assertIn(key, text)
        self.assertNotIn("MINIMAX_GROUP_ID=", text)


if __name__ == "__main__":
    unittest.main()
