import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch

from course_video_generator.config import _minimax_api_base, load_dotenv


class ConfigTests(unittest.TestCase):
    def test_minimax_api_base_normalizes_legacy_host(self):
        self.assertEqual(_minimax_api_base("https://api.minimax.chat"), "https://api.minimax.io")
        self.assertEqual(_minimax_api_base("https://api.minimax.io/"), "https://api.minimax.io")

    def test_load_dotenv_overrides_stale_process_value_by_default(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            env_path = Path(temp_dir) / ".env"
            env_path.write_text("COURSE_VIDEO_DEFAULT_VOICE=FreshVoice\n", encoding="utf-8")

            with patch.dict("os.environ", {"COURSE_VIDEO_DEFAULT_VOICE": "StaleVoice"}, clear=False):
                load_dotenv(env_path)

                import os

                self.assertEqual(os.environ["COURSE_VIDEO_DEFAULT_VOICE"], "FreshVoice")

    def test_load_dotenv_can_preserve_process_value_when_requested(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            env_path = Path(temp_dir) / ".env"
            env_path.write_text("COURSE_VIDEO_DEFAULT_VOICE=FreshVoice\n", encoding="utf-8")

            with patch.dict("os.environ", {"COURSE_VIDEO_DEFAULT_VOICE": "StaleVoice"}, clear=False):
                load_dotenv(env_path, override=False)

                import os

                self.assertEqual(os.environ["COURSE_VIDEO_DEFAULT_VOICE"], "StaleVoice")


if __name__ == "__main__":
    unittest.main()
