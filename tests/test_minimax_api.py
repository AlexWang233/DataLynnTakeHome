import json
import os


def main() -> None:
    import requests
    from dotenv import load_dotenv

    load_dotenv(override=True)

    api_key = os.getenv("MINIMAX_API_KEY")
    voice_id = os.getenv("COURSE_VIDEO_DEFAULT_VOICE", "")
    if not api_key:
        raise ValueError("MINIMAX_API_KEY not found in .env")
    if not voice_id:
        raise ValueError("COURSE_VIDEO_DEFAULT_VOICE not found in .env")

    print("VOICE_ID =", voice_id)

    payload = {
        "model": os.getenv("MINIMAX_MODEL", "speech-2.8-hd"),
        "text": "你好，这是一段 MiniMax 中文语音测试。",
        "stream": False,
        "voice_setting": {
            "voice_id": voice_id,
            "speed": 1.0,
            "vol": 1.0,
            "pitch": 0,
        },
        "audio_setting": {
            "sample_rate": int(os.getenv("MINIMAX_SAMPLE_RATE", "32000")),
            "bitrate": 128000,
            "format": os.getenv("MINIMAX_AUDIO_FORMAT", "mp3"),
            "channel": 1,
        },
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    api_base = os.getenv("MINIMAX_API_BASE", "https://api.minimax.io").rstrip("/")
    response = requests.post(f"{api_base}/v1/t2a_v2", headers=headers, json=payload, timeout=30)

    print("HTTP status:", response.status_code)
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except Exception:
        print(response.text)


if __name__ == "__main__":
    main()
