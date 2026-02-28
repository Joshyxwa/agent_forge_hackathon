from __future__ import annotations

from clients import wavespeed_client


async def generate_voiceover(
    text: str,
    voice: str = "Dylan",
    style: str | None = None,
) -> str:
    """Generate voiceover audio for a scene.

    Returns URL to the generated audio file.
    """
    return await wavespeed_client.generate_tts(
        text=text,
        voice=voice,
        style=style or "Professional and clear, suitable for product demos",
    )
