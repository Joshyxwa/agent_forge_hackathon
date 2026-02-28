import logging
import time
import wavespeed
from config import WAVESPEED_API_KEY

log = logging.getLogger("wavespeed")

client = wavespeed.Client(api_key=WAVESPEED_API_KEY)


async def transcribe_video(video_url: str) -> dict:
    """Transcribe a video using WaveSpeed's Whisper model."""
    log.info("[Whisper] Starting transcription for: %s", video_url)
    start = time.time()
    try:
        output = client.run(
            "wavespeed-ai/openai-whisper-with-video",
            {
                "video": video_url,
                "language": "auto",
                "task": "transcribe",
                "enable_timestamps": True,
                "enable_sync_mode": True,
            },
            timeout=600.0,
            poll_interval=2.0,
        )
        elapsed = time.time() - start
        log.info("[Whisper] Transcription complete in %.1fs", elapsed)
        return output
    except Exception as e:
        elapsed = time.time() - start
        log.error("[Whisper] Failed after %.1fs: %s", elapsed, e)
        raise


async def generate_tts(
    text: str,
    voice: str = "Dylan",
    style: str = "Professional and clear, suitable for product demos",
) -> str:
    """Generate text-to-speech audio. Returns URL to the audio file."""
    log.info("[TTS] Generating voice=%s, text='%s...'", voice, text[:60])
    start = time.time()
    try:
        output = client.run(
            "wavespeed-ai/qwen3-tts/text-to-speech",
            {
                "text": text,
                "language": "auto",
                "voice": voice,
                "style_instruction": style,
            },
            timeout=300.0,
            poll_interval=2.0,
        )
        url = output["outputs"][0]
        elapsed = time.time() - start
        log.info("[TTS] Done in %.1fs -> %s", elapsed, url[:80])
        return url
    except Exception as e:
        elapsed = time.time() - start
        log.error("[TTS] Failed after %.1fs: %s", elapsed, e)
        raise


async def generate_video(
    prompt: str, duration: int = 5, aspect_ratio: str = "16:9"
) -> str:
    """Generate a B-roll video clip. Returns URL to the video file."""
    actual_duration = 5 if duration <= 7 else 10
    size = "1280*720" if aspect_ratio == "16:9" else "720*1280"
    log.info("[VideoGen] Generating %ds clip, prompt='%s...'", actual_duration, prompt[:60])
    start = time.time()
    try:
        output = client.run(
            "luma/ray-2-t2v",
            {
                "prompt": prompt,
                "duration": actual_duration,
                "size": size,
            },
            timeout=600.0,
            poll_interval=3.0,
        )
        url = output["outputs"][0]
        elapsed = time.time() - start
        log.info("[VideoGen] Done in %.1fs -> %s", elapsed, url[:80])
        return url
    except Exception as e:
        elapsed = time.time() - start
        log.error("[VideoGen] Failed after %.1fs: %s", elapsed, e)
        raise


async def upload_file(file_path: str) -> str:
    """Upload a local file to WaveSpeed and return the hosted URL."""
    log.info("[Upload] Uploading %s", file_path)
    return wavespeed.upload(file_path)
